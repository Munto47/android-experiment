#!/usr/bin/env python3
"""
Android experiment report generator.
Produces a formatted docx report with embedded screenshots and code listings.

Usage:
  python generate_report.py --project-dir <dir> --screenshots-dir <dir> \
    --output report.docx --title "实验X：标题"
"""
import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

try:
    from docx import Document
    from docx.shared import Inches, Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn, nsdecls
    from docx.oxml import parse_xml
except ImportError:
    print("ERROR: python-docx is required. Install with: pip install python-docx")
    sys.exit(1)


class ReportGenerator:
    def __init__(self, output_path, title="Android实验报告", course="Android 应用开发"):
        self.doc = Document()
        self.output_path = output_path
        self.title = title
        self.course = course

        # Page setup
        for section in self.doc.sections:
            section.top_margin = Cm(2.54)
            section.bottom_margin = Cm(2.54)
            section.left_margin = Cm(3.18)
            section.right_margin = Cm(3.18)

        # Default font
        style = self.doc.styles['Normal']
        style.font.name = '宋体'
        style.font.size = Pt(12)
        style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    def add_heading(self, text, level=1):
        heading = self.doc.add_heading(text, level=level)
        for run in heading.runs:
            run.font.name = '黑体'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        return heading

    def add_para(self, text, bold=False, indent=True, size=12):
        para = self.doc.add_paragraph()
        if indent:
            para.paragraph_format.first_line_indent = Pt(24)
        run = para.add_run(text)
        run.font.name = '宋体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(size)
        run.bold = bold
        return para

    def add_code_block(self, code_text):
        para = self.doc.add_paragraph()
        para.paragraph_format.left_indent = Cm(1)
        para.paragraph_format.space_before = Pt(6)
        para.paragraph_format.space_after = Pt(6)
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5" w:val="clear"/>')
        para.paragraph_format.element.get_or_add_pPr().append(shading)
        run = para.add_run(code_text)
        run.font.name = 'Consolas'
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        return para

    def add_image(self, image_path, caption, width=5.0):
        if not Path(image_path).exists():
            self.add_para(f"[图片未找到: {Path(image_path).name}]", size=10)
            return

        # Caption
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(6)
        run = para.add_run(f"图 {caption}")
        run.font.name = '宋体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(10)
        run.bold = True

        # Image
        img_para = self.doc.add_paragraph()
        img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = img_para.add_run()
        run.add_picture(str(image_path), width=Inches(width))

        self.doc.add_paragraph()

    def add_title_page(self):
        for _ in range(4):
            self.doc.add_paragraph()

        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(self.title)
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        run.font.size = Pt(26)
        run.bold = True

        self.doc.add_paragraph()

        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(self.course)
        run.font.name = '宋体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(16)

        self.doc.add_paragraph()
        self.doc.add_paragraph()

        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"实验日期：{datetime.now().strftime('%Y年%m月%d日')}")
        run.font.name = '宋体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(14)

        self.doc.add_page_break()

    def save(self):
        self.doc.save(self.output_path)
        print(f"Report saved to: {self.output_path}")


def load_sections_config(config_path):
    """Load report sections from JSON config."""
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Generate Android experiment report")
    parser.add_argument("--output", required=True, help="Output docx file path")
    parser.add_argument("--title", default="Android 实验报告", help="Report title")
    parser.add_argument("--course", default="Android 应用开发", help="Course name")
    parser.add_argument("--screenshots-dir", help="Directory containing screenshot PNGs")
    parser.add_argument("--config", help="JSON config file for report sections")
    parser.add_argument("--project-dir", help="Project directory (for context)")

    args = parser.parse_args()

    report = ReportGenerator(
        output_path=args.output,
        title=args.title,
        course=args.course,
    )
    report.add_title_page()

    # If config provided, generate from config
    if args.config:
        sections = load_sections_config(args.config)
        for section in sections:
            stype = section.get("type", "heading")
            if stype == "heading":
                report.add_heading(section["text"], level=section.get("level", 1))
            elif stype == "paragraph":
                report.add_para(section["text"], indent=section.get("indent", True))
            elif stype == "code":
                report.add_code_block(section["text"])
            elif stype == "image":
                img_path = section["path"]
                if args.screenshots_dir and not os.path.isabs(img_path):
                    img_path = os.path.join(args.screenshots_dir, img_path)
                report.add_image(img_path, section.get("caption", ""))
            elif stype == "page_break":
                report.doc.add_page_break()
        report.save()
        return 0

    # Without config, generate a basic structure
    report.add_heading("一、实验目的", level=1)
    report.add_para("[在此填写实验目的]")

    report.add_heading("二、实验原理", level=1)
    report.add_para("[在此填写实验原理]")

    report.add_heading("三、实验内容与步骤", level=1)
    report.add_para("[在此填写实验内容与步骤]")

    report.add_heading("四、实验结果", level=1)
    report.add_para("[在此填写实验结果]")

    # Auto-insert screenshots if directory provided
    if args.screenshots_dir:
        screenshot_dir = Path(args.screenshots_dir)
        if screenshot_dir.exists():
            pngs = sorted(screenshot_dir.glob("*.png"))
            for i, png in enumerate(pngs, 1):
                report.add_image(str(png), f"{i} - {png.stem}", width=4.5)
        else:
            report.add_para(f"[截图目录未找到: {args.screenshots_dir}]")

    report.add_heading("五、分析与讨论", level=1)
    report.add_para("[在此填写分析与讨论]")

    report.add_heading("六、实验总结", level=1)
    report.add_para("[在此填写实验总结]")

    report.save()
    return 0


if __name__ == "__main__":
    main()
