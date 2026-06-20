from __future__ import annotations

import os
import shutil
import tempfile
import uuid
from pathlib import Path

import streamlit as st

from src.config import (
    AgentModelConfig,
    AppConfig,
    LLMConfig,
    SAMPLE_DIR,
    VisionConfig,
)
from src.pipeline.orchestrator import PipelineOrchestrator
from src.utils.salary import format_salary

st.set_page_config(page_title="AI 招聘评估助手", page_icon="📊", layout="wide")
st.title("📊 AI 招聘评估助手")
st.caption("PDF/DOCX 简历解析 + 串行 Agent 匹配评分 + 报告导出")

with st.expander("🔒 隐私说明", expanded=False):
    st.markdown(
        """
        - 上传文件会在本地临时目录处理，分析结束后自动清理。
        - 调用 Kimi / DeepSeek API 时，简历文本或图片会发送到对应服务。
        - 生成报告会保存到本地 `data/outputs`。
        """
    )

st.caption("⚠️ 本系统仅用于招聘辅助参考，不应作为唯一录用依据。")


STAGE_LABELS = {
    "prepare_file": "保存文件",
    "parse_resume": "解析简历",
    "combined_analysis": "岗位分析",
    "ranking": "候选人排名",
    "question_generation": "面试题",
    "report_rendering": "报告生成",
    "done": "完成",
}


def render_bullets(items: list[str]) -> None:
    if not items:
        st.markdown("- 暂无")
        return
    for item in items:
        st.markdown(f"- {item}")

if "use_sample" not in st.session_state:
    st.session_state.use_sample = False
if "job_title" not in st.session_state:
    st.session_state.job_title = ""
if "job_description" not in st.session_state:
    st.session_state.job_description = ""
if "salary_min_k" not in st.session_state:
    st.session_state.salary_min_k = 0
if "salary_max_k" not in st.session_state:
    st.session_state.salary_max_k = 0

with st.sidebar:
    st.header("⚙️ 模型配置")
    st.caption("请通过环境变量或高级配置填写 API Key。不要把真实 Key 提交到 GitHub。")
    vm = "kimi-k2.6"
    vk = os.environ.get("KIMI_API_KEY", "")
    vu = "https://api.moonshot.cn/v1"
    tm = "deepseek-v4-pro"
    tk = os.environ.get("DEEPSEEK_API_KEY", "")
    tu = "https://api.deepseek.com"

    with st.expander("高级模型配置", expanded=False):
        st.subheader("🔍 PDF 解析：Kimi")
        vm = st.text_input("Kimi Model", vm)
        vk = st.text_input("Kimi API Key", value=vk, type="password")
        vu = st.text_input("Kimi Base URL", vu)

        st.subheader("📝 文本分析：DeepSeek")
        tm = st.text_input("DeepSeek Model", tm)
        tk = st.text_input("DeepSeek API Key", value=tk, type="password")
        tu = st.text_input("DeepSeek Base URL", tu)

    st.divider()
    st.header("岗位信息")
    job_title = st.text_input(
        "岗位名称",
        value=st.session_state.job_title,
        placeholder="AI 应用实践工程师",
    )
    job_description = st.text_area(
        "岗位描述 (JD)",
        value=st.session_state.job_description,
        height=220,
        placeholder="粘贴岗位职责、要求、加分项等。薪资范围请在下方单独填写。",
    )
    salary_col1, salary_col2 = st.columns(2)
    with salary_col1:
        salary_min_k = st.number_input(
            "薪资下限 (K/月)",
            min_value=0,
            max_value=500,
            value=int(st.session_state.salary_min_k),
            step=1,
        )
    with salary_col2:
        salary_max_k = st.number_input(
            "薪资上限 (K/月)",
            min_value=0,
            max_value=500,
            value=int(st.session_state.salary_max_k),
            step=1,
        )

    st.divider()
    st.header("性能")
    question_top_n = st.number_input(
        "仅为排名前 N 位生成面试题",
        min_value=0,
        max_value=20,
        value=3,
        help="面试题不影响排序。设为 0 可跳过面试题生成，大幅减少模型调用。",
    )

    st.divider()
    if st.button("📥 使用示例数据", width="stretch"):
        st.session_state.use_sample = True
        st.session_state.job_title = "AI 应用实践工程师"
        st.session_state.salary_min_k = 20
        st.session_state.salary_max_k = 30
        sample_jd = SAMPLE_DIR / "sample_jd.txt"
        st.session_state.job_description = (
            sample_jd.read_text(encoding="utf-8") if sample_jd.exists() else ""
        )
        st.rerun()

st.subheader("任务工作台")
config_col, upload_col = st.columns([1.15, 0.85])
with config_col:
    st.markdown("**岗位配置**")
    st.write(f"岗位名称：{job_title or '未填写'}")
    salary_text = (
        f"{int(salary_min_k)}K-{int(salary_max_k)}K/月"
        if int(salary_min_k) > 0 and int(salary_max_k) > 0
        else "未设置"
    )
    st.write(f"薪资范围：{salary_text}")
    st.caption("岗位名称、JD 和薪资范围在左侧栏编辑。")

with upload_col:
    st.markdown("**简历文件**")
    uploaded_files = st.file_uploader(
        "上传简历，支持 PDF / DOCX，可多选",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    if uploaded_files:
        st.caption(f"已选择 {len(uploaded_files)} 份简历")
    elif st.session_state.use_sample:
        st.info("将使用 data/sample 下的样例简历。")
    else:
        st.caption("上传文件或在左侧使用示例数据。")

action_col, hint_col = st.columns([0.25, 0.75])
with action_col:
    can_analyze = bool((uploaded_files or st.session_state.use_sample) and job_title and job_description)
    analyze_btn = st.button("▶️ 开始智能分析", type="primary", disabled=not can_analyze, width="stretch")
with hint_col:
    st.caption("分析过程会依次显示保存文件、解析简历、岗位分析、排名、面试题和报告生成。")

if analyze_btn:
    text_config = LLMConfig(model=tm, base_url=tu, api_key=tk)
    vision_config = VisionConfig(model=vm, base_url=vu, api_key=vk)
    model_config = AgentModelConfig(
        resume_parser_vision=vision_config,
        resume_parser_text=text_config,
        skill_extractor=text_config,
        job_matcher=text_config,
        question_generator=text_config,
        scorer=text_config,
        reporter=text_config,
    )
    orchestrator = PipelineOrchestrator(model_config, AppConfig(models=model_config))
    work_dir = Path(tempfile.mkdtemp())
    file_paths: list[str] = []
    progress_bar = st.progress(0.0, "正在准备文件...")
    status_placeholder = st.empty()
    stage_placeholder = st.empty()
    completed_stages: list[str] = []

    def render_stage_state(current_stage: str) -> None:
        chips = []
        for key, label in STAGE_LABELS.items():
            if key in completed_stages:
                chips.append(f"✅ {label}")
            elif key == current_stage:
                chips.append(f"🔄 {label}")
            else:
                chips.append(f"○ {label}")
        stage_placeholder.caption("　".join(chips))

    def on_progress(event: dict) -> None:
        stage = str(event.get("stage", ""))
        message = str(event.get("message", "正在处理..."))
        progress_value = float(event.get("progress", 0.0))
        for key in STAGE_LABELS:
            if key == stage:
                break
            if key not in completed_stages:
                completed_stages.append(key)
        status_placeholder.info(message)
        render_stage_state(stage)
        progress_bar.progress(progress_value, message)

    try:
        on_progress(
            {
                "stage": "prepare_file",
                "message": "正在保存上传文件...",
                "current": 0,
                "total": 1,
                "progress": 0.0,
            }
        )
        if uploaded_files:
            for i, uploaded in enumerate(uploaded_files, start=1):
                target = work_dir / f"{uuid.uuid4().hex}_{Path(uploaded.name).name}"
                target.write_bytes(uploaded.read())
                file_paths.append(str(target))
                progress_bar.progress(
                    min(0.08, i / max(len(uploaded_files), 1) * 0.08),
                    f"已保存 {i}/{len(uploaded_files)}：{uploaded.name}",
                )
        elif st.session_state.use_sample:
            sample_files = [
                sample_file
                for sample_file in sorted(SAMPLE_DIR.glob("sample_resume_*"))
                if sample_file.suffix.lower() in (".pdf", ".docx")
            ]
            for i, sample_file in enumerate(sample_files, start=1):
                if sample_file.suffix.lower() in (".pdf", ".docx"):
                    target = work_dir / f"{uuid.uuid4().hex}_{sample_file.name}"
                    target.write_bytes(sample_file.read_bytes())
                    file_paths.append(str(target))
                    progress_bar.progress(
                        min(0.08, i / max(len(sample_files), 1) * 0.08),
                        f"已加载示例简历 {i}/{len(sample_files)}：{sample_file.name}",
                    )

        report = orchestrator.process_batch(
            file_paths,
            job_description,
            job_title,
            salary_min_k=int(salary_min_k),
            salary_max_k=int(salary_max_k),
            question_top_n=int(question_top_n),
            progress_callback=on_progress,
        )
        rendered = orchestrator.reporter_agent.run(report)
        completed_stages.clear()
        completed_stages.extend([key for key in STAGE_LABELS if key != "done"])
        on_progress(
            {
                "stage": "done",
                "message": "分析完成",
                "current": 1,
                "total": 1,
                "progress": 1.0,
            }
        )
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

    st.subheader("候选人排名")
    st.dataframe(
        [
            {
                "排名": f"#{c.rank}",
                "姓名": c.resume_data.name,
                "状态": c.status,
                "综合评分": f"{c.score_result.weighted_total:.1f}",
                "匹配率": f"{c.match_result.skill_match_rate:.1f}%",
                "参考薪资": format_salary(c.score_result),
                "推荐": c.score_result.hire_recommendation,
            }
            for c in report.candidates
        ],
        width="stretch",
    )

    for candidate in report.candidates:
        label = {"success": "✅", "partial_failed": "⚠️", "failed": "❌"}.get(
            candidate.status, ""
        )
        with st.expander(
            f"{label} #{candidate.rank} {candidate.resume_data.name} - "
            f"{candidate.score_result.weighted_total:.1f} 分"
        ):
            if candidate.error_message:
                st.warning(candidate.error_message)
            tab_summary, tab_skills, tab_questions, tab_salary, tab_parsed = st.tabs(
                ["总览", "技能", "面试题", "参考薪资", "解析结果"]
            )
            with tab_summary:
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("评分", f"{candidate.score_result.weighted_total:.1f}")
                c2.metric("匹配率", f"{candidate.match_result.skill_match_rate:.1f}%")
                c3.metric("经验", f"{candidate.resume_data.years_of_experience} 年")
                c4.metric("推荐", candidate.score_result.hire_recommendation)
                st.markdown("**优势**")
                render_bullets(candidate.match_result.strengths)
                st.markdown("**不足**")
                render_bullets(candidate.match_result.weaknesses)
            with tab_skills:
                for skill in candidate.skill_profile.skills:
                    st.markdown(f"- **{skill.name}** ({skill.category}) - {skill.proficiency}")
            with tab_questions:
                for question in candidate.interview_questions.questions:
                    st.markdown(f"**Q:** {question.question}")
                    st.caption(f"{question.category} | {question.difficulty} | {question.purpose}")
            with tab_salary:
                st.metric("参考薪资", format_salary(candidate.score_result))
                st.info(candidate.score_result.salary_rationale or "暂无说明")
            with tab_parsed:
                st.markdown("**结构化简历**")
                st.json(candidate.resume_data.model_dump())
                st.markdown("**原始解析文本**")
                st.text_area(
                    "raw_text",
                    value=candidate.resume_data.raw_text or "暂无",
                    height=260,
                    key=f"raw_text_{candidate.rank}_{candidate.resume_data.name}",
                    label_visibility="collapsed",
                )

    d1, d2 = st.columns(2)
    d1.download_button(
        "下载 Markdown 报告",
        rendered["md_content"],
        file_name=f"report_{report.generated_at[:10]}.md",
    )
    d2.download_button(
        "下载 HTML 报告",
        rendered["html_content"],
        file_name=f"report_{report.generated_at[:10]}.html",
    )
