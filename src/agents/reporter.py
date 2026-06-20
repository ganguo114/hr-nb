from __future__ import annotations

from datetime import datetime

from jinja2 import Environment, FileSystemLoader, select_autoescape

from src.config import OUTPUT_DIR, PROJECT_ROOT
from src.models.report import AnalysisReport
from src.utils.salary import format_salary


class ReporterAgent:
    def __init__(self, llm_client=None):
        self.llm = llm_client
        template_dir = PROJECT_ROOT / "src" / "templates"
        self.env = Environment(
            loader=FileSystemLoader(str(template_dir)),
            autoescape=select_autoescape(["html", "xml"]),
        )
        self.env.filters["format_salary"] = format_salary

    def run(self, report: AnalysisReport) -> dict[str, str]:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        md_content = self.env.get_template("report.md.j2").render(report=report)
        html_content = self.env.get_template("report.html.j2").render(report=report)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        md_path = OUTPUT_DIR / f"report_{stamp}.md"
        html_path = OUTPUT_DIR / f"report_{stamp}.html"
        md_path.write_text(md_content, encoding="utf-8")
        html_path.write_text(html_content, encoding="utf-8")
        return {
            "md_content": md_content,
            "html_content": html_content,
            "md_path": str(md_path),
            "html_path": str(html_path),
        }
