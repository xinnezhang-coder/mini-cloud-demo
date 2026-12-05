# -*- coding: utf-8 -*-
"""Word report building helpers for the course-design report.

The template is intentionally used as the base document so that the school
cover image, page setup and heading family remain intact.
"""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

INK = RGBColor(0x21, 0x30, 0x2A)
TEAL = RGBColor(0x2F, 0x6F, 0x5E)
TEAL_DARK = RGBColor(0x1F, 0x4C, 0x40)
ACCENT = RGBColor(0xC6, 0x80, 0x54)
GRAY = RGBColor(0x6B, 0x7C, 0x73)
LIGHT = RGBColor(0x8D, 0x9A, 0x93)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL_HEX = "2F6F5E"
TEAL_SOFT_HEX = "EAF3EF"
ALT_HEX = "F7FAF8"
CODE_HEX = "F5F8F5"
LINE_HEX = "D8E4DD"
DASH_HEX = "A9BDB2"


def set_font(run, ascii_font="Times New Roman", east_asia="宋体",
             size=None, bold=None, color=None):
    run.font.name = ascii_font
    if east_asia:
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.rFonts
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        rfonts.set(qn("w:eastAsia"), east_asia)
        rfonts.set(qn("w:ascii"), ascii_font)
        rfonts.set(qn("w:hAnsi"), ascii_font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def clear_paragraph(paragraph):
    for child in list(paragraph._p):
        if child.tag == qn("w:pPr"):
            continue
        paragraph._p.remove(child)
    return paragraph


def shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def cell_margins(cell, top=30, bottom=30, left=70, right=70):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement("w:" + side)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tc_pr.append(mar)


def cell_border(cell, color=LINE_HEX, size=4, style="single"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), style)
        element.set(qn("w:sz"), str(size))
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def table_borders(table, color=LINE_HEX, size=4):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = tblPr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tblPr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), str(size))
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:cantSplit")
    tr_pr.append(node)


def set_row_height(row, inches):
    tr_pr = row._tr.get_or_add_trPr()
    height = OxmlElement("w:trHeight")
    height.set(qn("w:val"), str(int(inches * 1440)))
    height.set(qn("w:hRule"), "atLeast")
    tr_pr.append(height)


def set_cell_width(cell, inches):
    tc_pr = cell._tc.get_or_add_tcPr()
    width = tc_pr.find(qn("w:tcW"))
    if width is None:
        width = OxmlElement("w:tcW")
        tc_pr.append(width)
    width.set(qn("w:w"), str(int(inches * 1440)))
    width.set(qn("w:type"), "dxa")


def add_field(paragraph, instruction, placeholder="", size=9,
              color=GRAY, bold=False, center=True):
    if center:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    set_font(run, "Times New Roman", "宋体", size, bold, color)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    text_run = paragraph.add_run(placeholder)
    set_font(text_run, "Times New Roman", "宋体", size, bold, color)
    end_run = paragraph.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    end_run._r.append(end)
    return paragraph


class ReportTools:
    def __init__(self, template_path):
        self.doc = Document(template_path)
        self.figure_no = 0
        self.table_no = 0

    # ------------------------------------------------------------------
    def setup_styles(self):
        styles = self.doc.styles

        normal = styles["Normal"]
        normal.font.name = "Times New Roman"
        normal.font.size = Pt(10.5)
        normal.font.color.rgb = INK
        normal.paragraph_format.line_spacing = 1.5
        normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        normal.paragraph_format.space_before = Pt(0)
        normal.paragraph_format.space_after = Pt(0)
        normal.paragraph_format.widow_control = True
        normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

        h1 = styles["Heading 1"]
        h1.font.name = "Times New Roman"
        h1.font.size = Pt(22)
        h1.font.bold = True
        h1.font.color.rgb = INK
        h1.paragraph_format.line_spacing = 1.5
        h1.paragraph_format.space_before = Pt(10)
        h1.paragraph_format.space_after = Pt(10)
        h1.paragraph_format.keep_with_next = True
        h1.paragraph_format.keep_together = True
        h1._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

        h2 = styles["Heading 2"]
        h2.font.name = "Times New Roman"
        h2.font.size = Pt(16)
        h2.font.bold = True
        h2.font.color.rgb = INK
        h2.paragraph_format.line_spacing = 1.5
        h2.paragraph_format.space_before = Pt(10)
        h2.paragraph_format.space_after = Pt(6)
        h2.paragraph_format.keep_with_next = True
        h2.paragraph_format.keep_together = True
        h2._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

        try:
            h3 = styles["Heading 3"]
        except KeyError:
            from docx.enum.style import WD_STYLE_TYPE
            h3 = styles.add_style("Heading 3", WD_STYLE_TYPE.PARAGRAPH)
            h3.base_style = styles["Heading 2"]
        h3.font.name = "Times New Roman"
        h3.font.size = Pt(14)
        h3.font.bold = True
        h3.font.color.rgb = INK
        h3.paragraph_format.line_spacing = 1.5
        h3.paragraph_format.space_before = Pt(8)
        h3.paragraph_format.space_after = Pt(4)
        h3.paragraph_format.keep_with_next = True
        h3.paragraph_format.keep_together = True
        h3._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

        try:
            cap = styles["Caption"]
        except KeyError:
            from docx.enum.style import WD_STYLE_TYPE
            cap = styles.add_style("Caption", WD_STYLE_TYPE.PARAGRAPH)
        cap.font.name = "Times New Roman"
        cap.font.size = Pt(9)
        cap.font.bold = False
        cap.font.color.rgb = GRAY
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.line_spacing = 1.0
        cap.paragraph_format.space_before = Pt(4)
        cap.paragraph_format.space_after = Pt(8)
        cap._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    # ------------------------------------------------------------------
    def fill_cover(self):
        doc = self.doc
        table = doc.tables[0]
        values = ["人工智能学院", "张晨欣", "计算机科学与技术",
                  "20230210230605", "计科2023-6班", ""]
        for row, value in zip(table.rows, values):
            cell = row.cells[1]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            clear_paragraph(p)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            run = p.add_run(value)
            set_font(run, "Times New Roman", "宋体", 14, False, INK)

        # 学年/学期
        p = doc.paragraphs[2]
        clear_paragraph(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run("（2026—2027学年  ______学期）")
        set_font(run, "Times New Roman", "宋体", 14, False, INK)

        # 题目与课程名称
        p = doc.paragraphs[3]
        clear_paragraph(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.2
        run = p.add_run("课程设计题目")
        set_font(run, "Times New Roman", "黑体", 14, True, INK)

        p = doc.paragraphs[4]
        clear_paragraph(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.25
        run = p.add_run("基于微信小程序云开发的个人博客系统设计与实现")
        set_font(run, "Times New Roman", "黑体", 18, True, INK)

        p = doc.paragraphs[5]
        clear_paragraph(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.2
        run = p.add_run("课程名称：____________________________")
        set_font(run, "Times New Roman", "宋体", 14, False, INK)

        # 指导教师留空，教务处与日期保持模板
        for p in doc.paragraphs:
            if p.text.strip() in ("年   月", "年  月", "年 月"):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # ------------------------------------------------------------------
    def trim_after_cover(self):
        body = self.doc.element.body
        date_para = self.doc.paragraphs[17]
        final_sect = body.find(qn("w:sectPr"))
        started = False
        for child in list(body):
            if child is date_para._p:
                started = True
                continue
            if not started:
                continue
            if child is final_sect:
                continue
            body.remove(child)
        # 确保段前分页只来自封面后的 section break
        self._date_para = date_para

    # ------------------------------------------------------------------
    def compact_cover(self, count=2):
        """Remove a few blank spacer paragraphs so the cover date stays on page 1."""
        paragraphs = self.doc.paragraphs
        target = None
        for i, p in enumerate(paragraphs):
            if "教务处" in p.text:
                target = i
                break
        if target is None:
            return
        removed = 0
        j = target - 1
        while j >= 0 and removed < count:
            p = self.doc.paragraphs[j]
            if p.text.strip():
                break
            p._p.getparent().remove(p._p)
            removed += 1
            j -= 1

    # ------------------------------------------------------------------
    def add_toc(self):
        doc = self.doc
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(18)
        p.paragraph_format.keep_with_next = True
        run = p.add_run("目    录")
        set_font(run, "Times New Roman", "黑体", 22, True, INK)

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_field(
            p,
            'TOC \\o "1-3" \\h \\z \\u',
            "目录将在打开文档时自动生成；如未更新，请在 Word 中按 Ctrl+A 后按 F9。",
            size=10.5, color=GRAY, center=False
        )
        return p

    # ------------------------------------------------------------------
    def add_body_section(self):
        section = self.doc.add_section(WD_SECTION.NEW_PAGE)
        return section

    def configure_sections(self):
        doc = self.doc
        # cover
        cover = doc.sections[0]
        cover.header.is_linked_to_previous = False
        cover.footer.is_linked_to_previous = False
        for p in cover.header.paragraphs:
            clear_paragraph(p)
        for p in cover.footer.paragraphs:
            clear_paragraph(p)

        # TOC section
        if len(doc.sections) >= 2:
            toc = doc.sections[1]
            toc.header.is_linked_to_previous = False
            for p in toc.header.paragraphs:
                clear_paragraph(p)
            toc.footer.is_linked_to_previous = False
            for p in toc.footer.paragraphs:
                clear_paragraph(p)

        # body section
        body = doc.sections[-1]
        body.header.is_linked_to_previous = False
        header = body.header.paragraphs[0]
        clear_paragraph(header)
        header.alignment = WD_ALIGN_PARAGRAPH.CENTER
        header.paragraph_format.space_after = Pt(0)
        run = header.add_run("人工智能学院课程设计报告")
        set_font(run, "Times New Roman", "宋体", 9, False, LIGHT)

        body.footer.is_linked_to_previous = False
        footer = body.footer.paragraphs[0]
        clear_paragraph(footer)
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.paragraph_format.space_before = Pt(0)
        footer.paragraph_format.space_after = Pt(0)
        run = footer.add_run("第 ")
        set_font(run, "Times New Roman", "宋体", 9, False, GRAY)
        add_field(footer, "PAGE", "1", 9, GRAY, False, False)
        run = footer.add_run(" 页")
        set_font(run, "Times New Roman", "宋体", 9, False, GRAY)

        # 从正文第 1 页开始编号
        sect_pr = body._sectPr
        pg = sect_pr.find(qn("w:pgNumType"))
        if pg is None:
            pg = OxmlElement("w:pgNumType")
            sect_pr.append(pg)
        pg.set(qn("w:start"), "1")

    # ------------------------------------------------------------------
    def h1(self, text, page_break=True):
        p = self.doc.add_paragraph(style="Heading 1")
        p.paragraph_format.page_break_before = page_break
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Pt(0)
        p.paragraph_format.right_indent = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pPr = p._p.get_or_add_pPr()
        for num in pPr.findall(qn("w:numPr")):
            pPr.remove(num)
        run = p.add_run(text)
        set_font(run, "Times New Roman", "黑体", 22, True, INK)
        return p

    def h2(self, text):
        p = self.doc.add_paragraph(style="Heading 2")
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(text)
        set_font(run, "Times New Roman", "黑体", 16, True, INK)
        return p

    def h3(self, text):
        p = self.doc.add_paragraph(style="Heading 3")
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(text)
        set_font(run, "Times New Roman", "黑体", 14, True, INK)
        return p

    def p(self, text, first_line=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
          size=10.5, bold=False, color=INK, space_after=0):
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = align
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.first_line_indent = Pt(21) if first_line else Pt(0)
        run = p.add_run(text)
        set_font(run, "Times New Roman", "宋体", size, bold, color)
        return p

    def bullet(self, text, numbered=None):
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Pt(21)
        p.paragraph_format.first_line_indent = Pt(-10.5)
        prefix = ("（%s）" % numbered) if numbered else "• "
        run = p.add_run(prefix + text)
        set_font(run, "Times New Roman", "宋体", 10.5, False, INK)
        return p

    def note(self, text):
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Pt(14)
        p.paragraph_format.first_line_indent = Pt(0)
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "F3F7F3")
        pPr.append(shd)
        run = p.add_run(text)
        set_font(run, "Times New Roman", "宋体", 9.5, False, TEAL_DARK)
        return p

    # ------------------------------------------------------------------
    def table_caption(self, caption):
        self.table_no += 1
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.keep_with_next = True
        run = p.add_run("表%d-%d  %s" % (
            int(caption.split("|")[0]), self.table_no, caption.split("|", 1)[1]
        ))
        set_font(run, "Times New Roman", "宋体", 9, True, GRAY)
        return p

    def add_table(self, chapter, title, headers, rows, widths,
                  font_size=8.5, align_center=True):
        # caption
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.keep_with_next = True
        self.table_no += 1
        run = p.add_run("表%s-%d  %s" % (chapter, self.table_no, title))
        set_font(run, "Times New Roman", "宋体", 9, True, GRAY)

        table = self.doc.add_table(rows=1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        table_borders(table)
        tblPr = table._tbl.tblPr
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.append(layout)

        header_cells = table.rows[0].cells
        for i, (cell, text, width) in enumerate(zip(header_cells, headers, widths)):
            cell.width = Inches(width)
            set_cell_width(cell, width)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell_margins(cell)
            shading(cell, TEAL_HEX)
            p = cell.paragraphs[0]
            clear_paragraph(p)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(str(text))
            set_font(run, "Times New Roman", "宋体", font_size, True, WHITE)
        repeat_header(table.rows[0])
        cant_split(table.rows[0])

        for ri, row_data in enumerate(rows):
            row = table.add_row()
            cant_split(row)
            for ci, (cell, text) in enumerate(zip(row.cells, row_data)):
                cell.width = Inches(widths[ci])
                set_cell_width(cell, widths[ci])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                cell_margins(cell)
                if ri % 2 == 1:
                    shading(cell, ALT_HEX)
                p = cell.paragraphs[0]
                clear_paragraph(p)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if align_center else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.first_line_indent = Pt(0)
                run = p.add_run(str(text))
                set_font(run, "Times New Roman", "宋体", font_size, False, INK)
        # blank paragraph after table for breathing room
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        return table

    # ------------------------------------------------------------------
    def figure(self, path, chapter, title, width=5.45, placeholder_note=None):
        self.figure_no += 1
        if path and os.path.exists(path):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.keep_with_next = True
            run = p.add_run()
            run.add_picture(path, width=Inches(width))
        else:
            table = self.doc.add_table(rows=1, cols=1)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            cell = table.rows[0].cells[0]
            cell.width = Inches(width)
            set_cell_width(cell, width)
            cell_border(cell, DASH_HEX, 8, "dashed")
            cell_margins(cell, 120, 120, 120, 120)
            shading(cell, "F7F9F6")
            p = cell.paragraphs[0]
            clear_paragraph(p)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.5
            run = p.add_run(placeholder_note or "此处预留真实截图位置\n请按附录 A 清单在微信开发者工具中补充")
            set_font(run, "Times New Roman", "宋体", 10, False, GRAY)
            set_row_height(table.rows[0], 1.85)
            p = self.doc.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0

        cap = self.doc.add_paragraph(style="Normal")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(4)
        cap.paragraph_format.space_after = Pt(10)
        cap.paragraph_format.line_spacing = 1.0
        run = cap.add_run("图%s-%d  %s" % (chapter, self.figure_no, title))
        set_font(run, "Times New Roman", "宋体", 9, True, GRAY)
        return cap

    # ------------------------------------------------------------------
    def code(self, label, code_text, font_size=8):
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(label)
        set_font(run, "Times New Roman", "宋体", 9, True, TEAL_DARK)

        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        cell = table.rows[0].cells[0]
        cell.width = Inches(5.45)
        set_cell_width(cell, 5.45)
        cell_border(cell, "D7E3DC", 4, "single")
        cell_margins(cell, 80, 80, 100, 100)
        shading(cell, CODE_HEX)
        p = cell.paragraphs[0]
        clear_paragraph(p)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.first_line_indent = Pt(0)
        run = p.add_run(code_text)
        set_font(run, "Consolas", "宋体", font_size, False, INK)
        cant_split(table.rows[0])
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0

    # ------------------------------------------------------------------
    def ref(self, text):
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Pt(26)
        p.paragraph_format.first_line_indent = Pt(-26)
        run = p.add_run(text)
        set_font(run, "Times New Roman", "宋体", 9.5, False, INK)

    # ------------------------------------------------------------------
    def enable_update_fields(self):
        settings = self.doc.settings.element
        node = settings.find(qn("w:updateFields"))
        if node is None:
            node = OxmlElement("w:updateFields")
            settings.append(node)
        node.set(qn("w:val"), "true")

    def set_properties(self):
        cp = self.doc.core_properties
        cp.title = "基于微信小程序云开发的个人博客系统设计与实现"
        cp.subject = "人工智能学院课程设计报告"
        cp.author = "张晨欣"
        cp.last_modified_by = "张晨欣"
        cp.keywords = "微信小程序；云开发；博客；云函数；云数据库；云存储"
        cp.comments = "基于真实项目源代码整理，指导教师与课程名称待补充。"

    def save(self, path):
        self.doc.save(path)