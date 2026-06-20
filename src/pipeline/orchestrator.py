from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from loguru import logger

from src.agents.combined_analyzer import CombinedAnalysisAgent
from src.agents.question_generator import QuestionGeneratorAgent
from src.agents.reporter import ReporterAgent
from src.agents.resume_parser import TextResumeParserAgent, VisionResumeParserAgent
from src.config import AgentModelConfig, AppConfig
from src.llm.client import LLMClient
from src.llm.vision_client import VisionLLMClient
from src.models.report import AnalysisReport, CandidateReport
from src.parsers.docx_parser import DOCXParser
from src.parsers.pdf_parser import PDFParser
from src.pipeline.ranking import rank_candidates

ProgressCallback = Callable[[dict[str, Any]], None]


class PipelineOrchestrator:
    def __init__(self, model_config: AgentModelConfig, app_config: AppConfig | None = None):
        self.app_config = app_config or AppConfig(models=model_config)
        vision_client = VisionLLMClient(model_config.resume_parser_vision)
        self.vision_parser = VisionResumeParserAgent(vision_client)
        self.text_parser = TextResumeParserAgent(LLMClient(model_config.resume_parser_text))
        self.combined_agent = CombinedAnalysisAgent(LLMClient(model_config.job_matcher))
        self.question_agent = QuestionGeneratorAgent(LLMClient(model_config.question_generator))
        self.reporter_agent = ReporterAgent(LLMClient(model_config.reporter))
        self.pdf_parser = PDFParser(dpi=self.app_config.pdf_dpi)
        self.docx_parser = DOCXParser()

    def process_single(
        self,
        file_path: str,
        job_description: str,
        job_title: str,
        salary_min_k: int = 0,
        salary_max_k: int = 0,
        generate_questions: bool = True,
        progress_callback: ProgressCallback | None = None,
        candidate_index: int = 1,
        candidate_total: int = 1,
        parse_progress: float = 0.0,
        analysis_progress: float = 0.0,
    ) -> CandidateReport:
        path = Path(file_path)
        suffix = path.suffix.lower()
        candidate_name = path.stem
        report = CandidateReport(status="success")

        try:
            self._emit_progress(
                progress_callback,
                "parse_resume",
                f"正在解析简历 {candidate_index}/{candidate_total}：{path.name}",
                candidate_index,
                candidate_total,
                parse_progress,
            )
            if suffix == ".pdf":
                raw_text = self.pdf_parser.extract_text(
                    path, max_pages=self.app_config.max_pages_per_resume
                )
                if len(raw_text.strip()) >= 120:
                    logger.info(f"PDF text -> DeepSeek: {path.name}")
                    report.resume_data = self.text_parser.run(raw_text=raw_text)
                else:
                    logger.info(f"Scanned PDF -> Kimi K2.6: {path.name}")
                    image_paths = self.pdf_parser.to_images(
                        path, max_pages=self.app_config.max_pages_per_resume
                    )
                    report.resume_data = self.vision_parser.run(image_paths=image_paths)
            elif suffix == ".docx":
                logger.info(f"DOCX -> DeepSeek: {path.name}")
                raw_text = self.docx_parser.extract_text(path)
                report.resume_data = self.text_parser.run(raw_text=raw_text)
            else:
                raise ValueError(f"不支持的文件格式: {suffix}（仅支持 .pdf 和 .docx）")

            try:
                display_name = report.resume_data.name if report.resume_data.name else path.stem
                self._emit_progress(
                    progress_callback,
                    "combined_analysis",
                    f"正在分析岗位匹配度 {candidate_index}/{candidate_total}：{display_name}",
                    candidate_index,
                    candidate_total,
                    analysis_progress,
                )
                (
                    report.skill_profile,
                    report.match_result,
                    report.score_result,
                ) = self.combined_agent.run(
                    resume=report.resume_data,
                    job_title=job_title,
                    job_description=job_description,
                    salary_min_k=salary_min_k,
                    salary_max_k=salary_max_k,
                )
            except Exception as exc:
                self._mark_partial(report, f"综合分析失败: {exc}")
                logger.exception(f"[{candidate_name}] 综合分析失败")

            if generate_questions:
                self.generate_interview_questions(report, candidate_name)

        except Exception as exc:
            report.status = "failed"
            report.error_message = f"简历解析失败: {exc}"
            logger.exception(f"[{candidate_name}] 简历解析失败")

        return report

    def process_batch(
        self,
        file_paths: list[str],
        job_description: str,
        job_title: str,
        salary_min_k: int = 0,
        salary_max_k: int = 0,
        question_top_n: int | None = None,
        progress_callback: ProgressCallback | None = None,
    ) -> AnalysisReport:
        total_files = max(len(file_paths), 1)
        question_count = min(question_top_n or 0, len(file_paths))
        total_units = max((2 * total_files) + 1 + question_count + 1, 1)
        completed_units = 0
        candidate_reports: list[CandidateReport] = []

        for index, file_path in enumerate(file_paths, start=1):
            parse_progress = completed_units / total_units
            completed_units += 1
            analysis_progress = completed_units / total_units
            report = self.process_single(
                file_path,
                job_description,
                job_title,
                salary_min_k=salary_min_k,
                salary_max_k=salary_max_k,
                generate_questions=question_top_n is None,
                progress_callback=progress_callback,
                candidate_index=index,
                candidate_total=total_files,
                parse_progress=parse_progress,
                analysis_progress=analysis_progress,
            )
            candidate_reports.append(report)
            completed_units += 1

        self._emit_progress(
            progress_callback,
            "ranking",
            "正在计算候选人排名...",
            1,
            1,
            completed_units / total_units,
        )
        ranked = rank_candidates(candidate_reports)
        completed_units += 1

        if question_top_n is not None and question_top_n > 0:
            eligible = [candidate for candidate in ranked if candidate.status != "failed"]
            for question_index, candidate in enumerate(eligible[:question_top_n], start=1):
                if candidate.status != "failed":
                    self._emit_progress(
                        progress_callback,
                        "question_generation",
                        f"正在生成面试题 {question_index}/{min(question_top_n, len(eligible))}：{candidate.resume_data.name}",
                        question_index,
                        min(question_top_n, len(eligible)),
                        completed_units / total_units,
                    )
                    self.generate_interview_questions(candidate, candidate.resume_data.name)
                    completed_units += 1
        self._emit_progress(
            progress_callback,
            "report_rendering",
            "正在生成 Markdown / HTML 报告...",
            1,
            1,
            min(completed_units / total_units, 0.98),
        )
        return AnalysisReport(
            job_title=job_title,
            job_description=job_description,
            generated_at=datetime.now().isoformat(timespec="seconds"),
            candidates=ranked,
            summary=self._generate_summary(ranked),
        )

    def generate_interview_questions(self, report: CandidateReport, candidate_name: str = "") -> None:
        try:
            report.interview_questions = self.question_agent.run(
                skill_profile=report.skill_profile,
                match_result=report.match_result,
                years_of_experience=report.resume_data.years_of_experience,
            )
        except Exception as exc:
            self._mark_partial(report, f"面试题生成失败: {exc}")
            logger.exception(f"[{candidate_name}] 面试题生成失败")

    @staticmethod
    def _mark_partial(report: CandidateReport, message: str) -> None:
        if report.status != "failed":
            report.status = "partial_failed"
        report.error_message = f"{report.error_message}; {message}" if report.error_message else message

    @staticmethod
    def _generate_summary(candidates: list[CandidateReport]) -> str:
        if not candidates:
            return "无候选人数据。"
        top = candidates[0]
        return (
            f"共分析 {len(candidates)} 位候选人。"
            f"当前最高分：{top.resume_data.name}，"
            f"{top.score_result.weighted_total:.1f} 分。"
        )

    @staticmethod
    def _emit_progress(
        callback: ProgressCallback | None,
        stage: str,
        message: str,
        current: int,
        total: int,
        progress: float,
    ) -> None:
        if callback is None:
            return
        callback(
            {
                "stage": stage,
                "message": message,
                "current": current,
                "total": total,
                "progress": max(0.0, min(progress, 1.0)),
            }
        )
