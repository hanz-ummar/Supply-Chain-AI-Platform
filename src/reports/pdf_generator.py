"""
Supply Chain AI Platform - PDF Report Generator
================================================
Generates professional PDF reports from analysis results.
Uses fpdf2 for PDF generation with custom styling.
"""

import io
import re
from datetime import datetime
from typing import Any

from fpdf import FPDF

from src.utils.helpers import logger


class PDFReportGenerator(FPDF):
    """Custom PDF generator with Supply Chain AI branding."""

    # Color scheme (RGB)
    PRIMARY_COLOR = (41, 128, 185)  # Blue
    SECONDARY_COLOR = (44, 62, 80)  # Dark blue-gray
    ACCENT_COLOR = (46, 204, 113)  # Green
    WARNING_COLOR = (231, 76, 60)  # Red
    TEXT_COLOR = (52, 73, 94)  # Dark gray

    def __init__(self) -> None:
        """Initialize PDF with custom settings."""
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)
        self.add_page()
        self._setup_fonts()

    def _setup_fonts(self) -> None:
        """Setup fonts - using built-in fonts for compatibility."""
        # FPDF2 has built-in support for standard fonts
        self.set_font("Helvetica", size=10)

    def _clean_text(self, text: str) -> str:
        """Clean text for PDF compatibility - remove unsupported characters."""
        if not text:
            return ""
        # Replace common problematic characters
        replacements = {
            "\u2022": "-",  # bullet
            "\u2019": "'",  # right single quote
            "\u2018": "'",  # left single quote
            "\u201c": '"',  # left double quote
            "\u201d": '"',  # right double quote
            "\u2013": "-",  # en dash
            "\u2014": "-",  # em dash
            "\u2026": "...",  # ellipsis
            "\u00a0": " ",  # non-breaking space
            "\u2192": "->",  # right arrow
            "\u2190": "<-",  # left arrow
            "\u2191": "^",  # up arrow
            "\u2193": "v",  # down arrow
            "\u2714": "[x]",  # check mark
            "\u2716": "[!]",  # x mark
            "\u26a0": "[!]",  # warning
            "\u2605": "*",  # star
            "\u2606": "*",  # star outline
            "\u00b0": " degrees",  # degree symbol
            "\u00b1": "+/-",  # plus-minus
            "\u00d7": "x",  # multiplication
            "\u00f7": "/",  # division
            "\u00ae": "(R)",  # registered
            "\u2122": "(TM)",  # trademark
            "\u00a9": "(C)",  # copyright
        }
        for char, replacement in replacements.items():
            text = text.replace(char, replacement)
        # Remove any remaining non-latin1 characters
        return text.encode("latin-1", errors="replace").decode("latin-1")

    def header(self) -> None:
        """Add header to each page."""
        # Logo/Title area
        self.set_fill_color(*self.PRIMARY_COLOR)
        self.rect(0, 0, 210, 25, "F")

        # Title
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 8)
        self.cell(0, 10, "Supply Chain Intelligence Platform", align="L")

        # Date
        self.set_font("Helvetica", size=9)
        self.set_xy(150, 8)
        self.cell(0, 10, datetime.now().strftime("%Y-%m-%d %H:%M"), align="R")

        self.ln(25)

    def footer(self) -> None:
        """Add footer to each page."""
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def add_title(self, title: str) -> None:
        """Add a main title section."""
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(*self.SECONDARY_COLOR)
        self.ln(5)
        self.cell(0, 12, self._clean_text(title), ln=True)
        self.ln(3)

    def add_section(self, title: str) -> None:
        """Add a section header."""
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*self.PRIMARY_COLOR)
        self.ln(8)
        self.cell(0, 10, self._clean_text(title), ln=True)
        # Underline
        self.set_draw_color(*self.PRIMARY_COLOR)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def add_subsection(self, title: str) -> None:
        """Add a subsection header."""
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*self.SECONDARY_COLOR)
        self.ln(4)
        self.cell(0, 8, self._clean_text(title), ln=True)
        self.ln(2)

    def add_paragraph(self, text: str) -> None:
        """Add a paragraph of text."""
        self.set_font("Helvetica", size=10)
        self.set_text_color(*self.TEXT_COLOR)
        self.multi_cell(0, 6, self._clean_text(text))
        self.ln(3)

    def add_bullet_point(self, text: str, level: int = 0) -> None:
        """Add a bullet point."""
        indent = 10 + (level * 5)
        self.set_x(indent)
        self.set_font("Helvetica", size=10)
        self.set_text_color(*self.TEXT_COLOR)
        bullet = "-" if level == 0 else "o"
        self.multi_cell(0, 6, f"  {bullet} {self._clean_text(text)}")

    def add_kpi_box(
        self,
        label: str,
        value: str,
        color: tuple[int, int, int] | None = None,
    ) -> None:
        """Add a KPI metric box."""
        if color is None:
            color = self.ACCENT_COLOR

        # Box background
        x = self.get_x()
        y = self.get_y()
        self.set_fill_color(*color)
        self.rect(x, y, 60, 20, "F")

        # Value
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(255, 255, 255)
        self.set_xy(x + 2, y + 2)
        self.cell(56, 8, self._clean_text(str(value)), align="C")

        # Label
        self.set_font("Helvetica", size=8)
        self.set_xy(x + 2, y + 11)
        self.cell(56, 6, self._clean_text(label), align="C")

        self.set_xy(x + 65, y)

    def add_alert_box(self, text: str, alert_type: str = "warning") -> None:
        """Add an alert/warning box."""
        colors = {
            "warning": (255, 243, 205),  # Yellow bg
            "danger": (248, 215, 218),  # Red bg
            "success": (212, 237, 218),  # Green bg
            "info": (209, 236, 241),  # Blue bg
        }
        text_colors = {
            "warning": (133, 100, 4),
            "danger": (114, 28, 36),
            "success": (21, 87, 36),
            "info": (12, 84, 96),
        }

        bg_color = colors.get(alert_type, colors["info"])
        txt_color = text_colors.get(alert_type, text_colors["info"])

        self.set_fill_color(*bg_color)
        self.set_text_color(*txt_color)
        self.set_font("Helvetica", size=10)

        # Calculate height needed
        self.set_x(15)
        y_start = self.get_y()
        self.multi_cell(180, 6, self._clean_text(text), fill=True)
        self.ln(3)

    def add_table(
        self,
        headers: list[str],
        data: list[list[str]],
        col_widths: list[int] | None = None,
    ) -> None:
        """Add a simple table."""
        if col_widths is None:
            col_widths = [190 // len(headers)] * len(headers)

        # Headers
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(*self.PRIMARY_COLOR)
        self.set_text_color(255, 255, 255)
        for i, header in enumerate(headers):
            self.cell(col_widths[i], 8, self._clean_text(header), border=1, fill=True)
        self.ln()

        # Data rows
        self.set_font("Helvetica", size=9)
        self.set_text_color(*self.TEXT_COLOR)
        fill = False
        for row in data:
            if fill:
                self.set_fill_color(245, 245, 245)
            else:
                self.set_fill_color(255, 255, 255)
            for i, cell in enumerate(row):
                self.cell(
                    col_widths[i],
                    7,
                    self._clean_text(str(cell)[:30]),
                    border=1,
                    fill=True,
                )
            self.ln()
            fill = not fill

        self.ln(5)


def generate_executive_report(
    analysis_results: dict[str, Any],
    filename: str | None = None,
) -> bytes | str:
    """
    Generate a comprehensive executive PDF report from analysis results.

    Args:
        analysis_results: Dictionary containing all agent analysis outputs
        filename: Optional filename to save to. If None, returns bytes.

    Returns:
        PDF bytes if filename is None, otherwise the filename
    """
    logger.info("Generating executive PDF report...")

    pdf = PDFReportGenerator()
    pdf.alias_nb_pages()

    # Title Page
    pdf.add_title("Executive Summary Report")
    pdf.add_paragraph(
        f"Generated on: {datetime.now().strftime('%B %d, %Y at %H:%M')}"
    )
    pdf.add_paragraph(
        "This report provides a comprehensive analysis of your supply chain operations, "
        "including inventory status, supplier performance, logistics efficiency, "
        "manufacturing quality, and risk assessment."
    )

    # Executive Summary Section
    if "summary" in analysis_results:
        summary = analysis_results["summary"]
        pdf.add_section("Executive Overview")

        if isinstance(summary, dict):
            # Health Score
            health_score = summary.get("health_score", "N/A")
            pdf.add_paragraph(f"Overall Supply Chain Health Score: {health_score}")

            # Key Findings
            if "findings" in summary:
                pdf.add_subsection("Key Findings")
                findings = summary["findings"]
                if isinstance(findings, list):
                    for finding in findings[:10]:
                        pdf.add_bullet_point(str(finding))
                elif isinstance(findings, str):
                    pdf.add_paragraph(findings)

            # Recommendations
            if "recommendations" in summary:
                pdf.add_subsection("Top Recommendations")
                recs = summary["recommendations"]
                if isinstance(recs, list):
                    for rec in recs[:10]:
                        pdf.add_bullet_point(str(rec))
                elif isinstance(recs, str):
                    pdf.add_paragraph(recs)
        else:
            pdf.add_paragraph(str(summary))

    # Inventory Analysis
    if "inventory" in analysis_results:
        pdf.add_page()
        pdf.add_section("Inventory Analysis")
        _add_agent_section(pdf, analysis_results["inventory"])

    # Supplier Performance
    if "supplier" in analysis_results:
        pdf.add_page()
        pdf.add_section("Supplier Performance")
        _add_agent_section(pdf, analysis_results["supplier"])

    # Logistics Analysis
    if "logistics" in analysis_results:
        pdf.add_page()
        pdf.add_section("Logistics & Shipping")
        _add_agent_section(pdf, analysis_results["logistics"])

    # Manufacturing Quality
    if "manufacturing" in analysis_results:
        pdf.add_page()
        pdf.add_section("Manufacturing Quality")
        _add_agent_section(pdf, analysis_results["manufacturing"])

    # Risk Assessment
    if "risk" in analysis_results:
        pdf.add_page()
        pdf.add_section("Risk Assessment")
        _add_agent_section(pdf, analysis_results["risk"])

    # Procurement Planning
    if "procurement" in analysis_results:
        pdf.add_page()
        pdf.add_section("Procurement Planning")
        _add_agent_section(pdf, analysis_results["procurement"])

    # Forecasting
    if "forecast" in analysis_results:
        pdf.add_page()
        pdf.add_section("Demand Forecasting")
        _add_agent_section(pdf, analysis_results["forecast"])

    # Generate output
    if filename:
        pdf.output(filename)
        logger.info(f"PDF report saved to: {filename}")
        return filename
    else:
        # Return as bytes
        return bytes(pdf.output())


def _add_agent_section(pdf: PDFReportGenerator, agent_data: dict[str, Any]) -> None:
    """Add an agent's analysis to the PDF."""
    if not agent_data:
        pdf.add_paragraph("No data available for this section.")
        return

    if isinstance(agent_data, str):
        pdf.add_paragraph(agent_data)
        return

    # Analysis/Findings
    if "analysis" in agent_data:
        pdf.add_subsection("Analysis")
        analysis = agent_data["analysis"]
        if isinstance(analysis, list):
            for item in analysis[:15]:
                pdf.add_bullet_point(str(item))
        else:
            pdf.add_paragraph(str(analysis))

    if "findings" in agent_data:
        pdf.add_subsection("Key Findings")
        findings = agent_data["findings"]
        if isinstance(findings, list):
            for finding in findings[:15]:
                pdf.add_bullet_point(str(finding))
        else:
            pdf.add_paragraph(str(findings))

    # Recommendations
    if "recommendations" in agent_data:
        pdf.add_subsection("Recommendations")
        recs = agent_data["recommendations"]
        if isinstance(recs, list):
            for rec in recs[:10]:
                pdf.add_bullet_point(str(rec))
        else:
            pdf.add_paragraph(str(recs))

    # Risks
    if "risks" in agent_data:
        pdf.add_subsection("Identified Risks")
        risks = agent_data["risks"]
        if isinstance(risks, list):
            for risk in risks[:10]:
                pdf.add_alert_box(str(risk), "warning")
        else:
            pdf.add_alert_box(str(risks), "warning")

    # Metrics table if available
    if "metrics" in agent_data and isinstance(agent_data["metrics"], dict):
        pdf.add_subsection("Key Metrics")
        metrics = agent_data["metrics"]
        headers = ["Metric", "Value"]
        data = [[str(k), str(v)] for k, v in list(metrics.items())[:10]]
        if data:
            pdf.add_table(headers, data, [100, 90])
