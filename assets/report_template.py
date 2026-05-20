#!/usr/bin/env python3
"""
Report template for Android experiment reports.
This module provides the full report generation logic used by generate_report.py.
Can be imported and customized for specific experiment report layouts.

Usage:
  from report_template import AndroidExperimentReport
  report = AndroidExperimentReport("output.docx", title="实验X：XXX")
  report.add_objectives([...])
  report.add_principles([...])
  report.add_steps([...])
  report.add_screenshots("screenshots/", [...])
  report.add_analysis(...)
  report.add_summary(...)
  report.save()
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from datetime import datetime
from pathlib import Path


class AndroidExperimentReport:
    """Generate a formatted Android experiment report docx."""

    def __init__(self, output_path, title="Android 实验报告",
                 course="Android 应用开发", author=""):
        self.doc = Document()
        self.output_path = output_path
        self.title = title
        self.course = course
        self.author = author

        self._setup_styles()

    def _setup_styles(self):
        """Configure document styles."""
        for section in self.doc.sections:
            section.top_margin = Cm(2.54)
            section.bottom_margin = Cm(2.54)
            section.left_margin = Cm(3.18)
            section.right_margin = Cm(3.18)

        style = self.doc.styles['Normal']
        style.font.name = '宋体'
        style.font.size = Pt(12)
        style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    def heading(self, text, level=1):
        h = self.doc.add_heading(text, level=level)
        for run in h.runs:
            run.font.name = '黑体'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        return h

    def para(self, text, indent=True, bold=False, size=12):
        p = self.doc.add_paragraph()
        if indent:
            p.paragraph_format.first_line_indent = Pt(24)
        r = p.add_run(text)
        r.font.name = '宋体'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        r.font.size = Pt(size)
        r.bold = bold
        return p

    def code(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        shading = parse_xml(
            f'<w:shd {nsdecls("w")} w:fill="F5F5F5" w:val="clear"/>')
        p.paragraph_format.element.get_or_add_pPr().append(shading)
        r = p.add_run(text)
        r.font.name = 'Consolas'
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        return p

    def image(self, path, caption="", width=4.5):
        path = Path(path)
        if not path.exists():
            return self.para(f"[图片缺失: {path.name}]", size=10)
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(f"图 {caption}")
        r.font.name = '宋体'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        r.font.size = Pt(10)
        r.bold = True
        img_p = self.doc.add_paragraph()
        img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        img_p.add_run().add_picture(str(path), width=Inches(width))
        self.doc.add_paragraph()

    def page_break(self):
        self.doc.add_page_break()

    def title_page(self):
        for _ in range(4):
            self.doc.add_paragraph()
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(self.title)
        r.font.name = '黑体'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        r.font.size = Pt(26)
        r.bold = True
        self.doc.add_paragraph()
        self.doc.add_paragraph()
        for label, value in [
            ("实验课程", self.course),
            ("实验日期", datetime.now().strftime("%Y年%m月%d日")),
        ]:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(f"{label}：{value}")
            r.font.name = '宋体'
            r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
            r.font.size = Pt(14)
        self.page_break()

    # -- High-level section builders --

    def add_objectives(self, items):
        self.heading("一、实验目的", 1)
        for i, item in enumerate(items, 1):
            self.para(f"{i}. {item}")

    def add_principles(self, sections):
        """
        sections: list of (subtitle, paragraphs)
        """
        self.heading("二、实验原理", 1)
        for subtitle, paragraphs in sections:
            self.heading(subtitle, 2)
            for p in paragraphs:
                self.para(p)

    def add_steps(self, sections):
        """
        sections: list of (subtitle, content_list, code_blocks)
        code_blocks: list of code strings (optional)
        """
        self.heading("三、实验内容与步骤", 1)
        for subtitle, content_items, code_items in sections:
            self.heading(subtitle, 2)
            for item in content_items:
                self.para(item)
            for code in (code_items or []):
                self.code(code)

    def add_results(self, sections):
        """
        sections: list of (subtitle, description, screenshots)
        screenshots: list of (filename, caption)
        """
        self.heading("四、实验结果", 1)
        for subtitle, desc, screenshots in sections:
            self.heading(subtitle, 2)
            if desc:
                self.para(desc)
            for fname, caption in screenshots:
                self.image(fname, caption)

    def add_analysis(self, sections):
        """
        sections: list of (subtitle, paragraphs)
        """
        self.heading("五、分析与讨论", 1)
        for subtitle, paragraphs in sections:
            self.heading(subtitle, 2)
            for p in paragraphs:
                self.para(p)

    def add_summary(self, paragraphs):
        self.heading("六、实验总结", 1)
        for p in paragraphs:
            self.para(p)

    def save(self):
        self.doc.save(self.output_path)
        print(f"Report saved: {self.output_path}")
