from __future__ import annotations

from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = ROOT / "data" / "sample"


def create_jd() -> None:
    text = """岗位名称：AI 应用实践工程师

职责：
- 负责企业内部 AI 应用原型和自动化工具开发。
- 使用 Python、Streamlit、LLM API、RAG 等技术交付可用产品。
- 与业务团队沟通需求，沉淀提示词、评估指标和交付文档。

要求：
- 3 年以上 Python 或后端开发经验。
- 熟悉 OpenAI-compatible API、JSON 输出、异常处理和基础前端交互。
- 有简历解析、文档处理、数据分析或自动化工具经验优先。
"""
    (SAMPLE_DIR / "sample_jd.txt").write_text(text, encoding="utf-8")


def create_docx_resume() -> None:
    doc = Document()
    doc.add_heading("张明 - AI 应用工程师", level=1)
    doc.add_paragraph("邮箱：zhangming@example.com | 电话：13800000001 | 地点：上海")
    doc.add_heading("个人总结", level=2)
    doc.add_paragraph("4 年 Python 后端与 AI 工具开发经验，熟悉 Streamlit、LLM API、文档解析和自动化流程。")
    doc.add_heading("工作经历", level=2)
    doc.add_paragraph("星河科技 | AI 应用工程师 | 2022-01 至今")
    doc.add_paragraph("负责搭建内部知识库问答、简历解析和销售线索自动化工具，使用 Python、FastAPI、Streamlit、OpenAI-compatible API。")
    doc.add_paragraph("云启软件 | Python 开发工程师 | 2020-07 至 2021-12")
    doc.add_paragraph("开发数据处理脚本和后台管理系统，维护 PostgreSQL 与 Celery 任务。")
    doc.add_heading("教育经历", level=2)
    doc.add_paragraph("华东理工大学 | 本科 | 软件工程 | 2016-2020")
    doc.add_heading("技能", level=2)
    doc.add_paragraph("Python, Streamlit, FastAPI, PyMuPDF, python-docx, LLM API, Prompt Engineering, PostgreSQL")
    doc.save(SAMPLE_DIR / "sample_resume_1.docx")


def create_pdf_resume() -> None:
    path = SAMPLE_DIR / "sample_resume_2.pdf"
    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    y = height - 72
    lines = [
        "Li Na - AI Product Engineer",
        "Email: lina@example.com | Phone: 13800000002 | Location: Hangzhou",
        "Summary: 5 years product and data experience, 2 years building LLM workflow tools.",
        "Experience:",
        "FutureData - AI Product Engineer - 2023-now",
        "Built resume screening workflow, prompt evaluation sheets, and internal Streamlit dashboards.",
        "Bright CRM - Data Analyst - 2019-2022",
        "Automated weekly KPI reporting with Python and SQL.",
        "Education: Zhejiang University, Information Management, Bachelor, 2015-2019",
        "Skills: Python, SQL, Streamlit, LLM API, Data Analysis, Prompt Evaluation",
    ]
    for line in lines:
        c.drawString(72, y, line)
        y -= 22
    c.save()


def main() -> None:
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    create_jd()
    create_docx_resume()
    create_pdf_resume()


if __name__ == "__main__":
    main()
