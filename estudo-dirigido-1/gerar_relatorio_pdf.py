from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
TEX_PATH = REPO / "template-artigo" / "main.tex"
OUT = ROOT / "relatorio.pdf"
_VENDOR = ROOT / "codigo-fonte" / "_vendor2"


def _ensure_reportlab() -> None:
    try:
        import reportlab  # noqa: F401
    except ImportError:
        sys.path.insert(0, str(_VENDOR))
        import reportlab  # noqa: F401


def _escape_xml(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _tex_inline_to_xml(s: str) -> str:
    s = re.sub(r"\\textbf\{([^}]*)\}", r"<b>\1</b>", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"<font name=courier>\1</font>", s)
    s = re.sub(r"\\citep\{[^}]+\}", "", s)
    s = re.sub(
        r"\$([^$]+)\$",
        lambda m: m.group(1)
        .replace(r"\times", "×")
        .replace(r"\geq", "≥")
        .replace(r"\leq", "≤"),
        s,
    )
    s = s.replace(r"\^", "^")
    s = re.sub(r"\\label\{[^}]+\}", "", s)
    s = re.sub(r"~\\ref\{[^}]+\}~", " (tabela) ", s)
    s = re.sub(r"\\ref\{[^}]+\}", "(tabela)", s)
    return _escape_xml(s)


def _tabular_to_text(block: str) -> str:
    m = re.search(r"\\begin\{tabular\}\{[^}]*\}([\s\S]*?)\\end\{tabular\}", block)
    if not m:
        return ""
    inner = m.group(1)
    inner = re.sub(r"\\toprule|\\midrule|\\bottomrule", "", inner)
    rows = []
    for line in inner.split("\\\\"):
        line = line.strip()
        if not line:
            continue
        cells = [c.strip() for c in line.split("&")]
        rows.append(" | ".join(cells))
    return "\n".join(rows)


def _read_tex() -> str:
    return TEX_PATH.read_text(encoding="utf-8")


def _extract_braced(tex: str, cmd: str) -> str:
    token = "\\" + cmd + "{"
    i = tex.find(token)
    if i < 0:
        return ""
    i += len(token)
    depth = 1
    start = i
    while i < len(tex) and depth > 0:
        c = tex[i]
        if c == "{" and (i == 0 or tex[i - 1] != "\\"):
            depth += 1
        elif c == "}" and (i == 0 or tex[i - 1] != "\\"):
            depth -= 1
        i += 1
    return tex[start : i - 1].strip()


def _author_plain(author_tex: str) -> str:
    t = author_tex.replace("\\\\", "\n")
    t = re.sub(r"\\texttt\{([^}]+)\}", r"\1", t)
    t = re.sub(r"\{|\}", "", t)
    return t.strip()


def _extract_abstract(tex: str) -> str:
    m = re.search(r"\\begin\{abstract\}([\s\S]*?)\\end\{abstract\}", tex)
    return m.group(1).strip() if m else ""


def _extract_document_body(tex: str) -> str:
    m = re.search(r"\\begin\{document\}([\s\S]*?)\\bibliographystyle", tex)
    if not m:
        return ""
    body = m.group(1).strip()
    body = re.sub(r"\\begin\{abstract\}[\s\S]*?\\end\{abstract\}", "", body)
    return body.strip()


def _strip_preamble_commands(s: str) -> str:
    s = re.sub(r"\\maketitle\s*", "", s)
    return s


def _split_sections(body: str) -> list[tuple[str, str]]:
    body = _strip_preamble_commands(body)
    parts = re.split(r"\\section\{([^}]+)\}", body)
    out: list[tuple[str, str]] = []
    if not parts:
        return out
    if parts[0].strip():
        out.append(("", parts[0].strip()))
    i = 1
    while i + 1 < len(parts):
        title = parts[i].strip()
        content = parts[i + 1].strip()
        out.append((title, content))
        i += 2
    return out


def _clean_section_content(content: str) -> str:
    content = re.sub(r"\\begin\{table\}[\s\S]*?\\end\{table\}", lambda m: "\n\n" + _tabular_to_text(m.group(0)) + "\n\n", content)
    content = re.sub(r"\\caption\{([^}]*)\}", r"\n[\1]\n", content)
    content = re.sub(r"\\centering\s*", "", content)
    content = re.sub(r"\\[a-zA-Z]+\{[^}]*\}", "", content)
    content = re.sub(r"\s+", " ", content)
    return content.strip()


def main() -> None:
    _ensure_reportlab()
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    if not TEX_PATH.is_file():
        print("nao encontrado", TEX_PATH, file=sys.stderr)
        sys.exit(1)

    tex = _read_tex()
    title = _extract_braced(tex, "title").replace(r"\_", "_")
    author_tex = _extract_braced(tex, "author")
    author_plain = _author_plain(author_tex)
    ano = _extract_braced(tex, "date") or "2026"
    abstract = _extract_abstract(tex)
    body = _extract_document_body(tex)
    sections = _split_sections(body)

    font_name = "Helvetica"
    try:
        from reportlab.pdfbase import pdfmetrics

        noto_paths = [
            Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
            Path("/Library/Fonts/Arial Unicode.ttf"),
        ]
        for p in noto_paths:
            if p.is_file():
                pdfmetrics.registerFont(TTFont("BodyFont", str(p)))
                font_name = "BodyFont"
                break
    except Exception:
        pass

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        name="Titulo",
        parent=styles["Title"],
        fontName=font_name,
        fontSize=16,
        leading=20,
        spaceAfter=12,
    )
    meta_style = ParagraphStyle(
        name="Meta",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=10,
        leading=14,
    )
    h1_style = ParagraphStyle(
        name="H1",
        parent=styles["Heading1"],
        fontName=font_name,
        fontSize=13,
        leading=16,
        spaceBefore=10,
        spaceAfter=8,
    )
    body_style = ParagraphStyle(
        name="Corpo",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=11,
        leading=14,
        spaceAfter=6,
    )
    abs_style = ParagraphStyle(
        name="Resumo",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=11,
        leading=14,
        leftIndent=0.5 * cm,
        rightIndent=0.5 * cm,
        spaceAfter=12,
    )

    story: list = []
    story.append(Paragraph(_tex_inline_to_xml(title), title_style))
    for line in author_plain.split("\n"):
        if line.strip():
            story.append(Paragraph(_tex_inline_to_xml(line.strip()), meta_style))
    story.append(Paragraph(_tex_inline_to_xml(ano), meta_style))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("<b>Resumo</b>", h1_style))
    story.append(Paragraph(_tex_inline_to_xml(abstract), abs_style))

    for sec_title, sec_body in sections:
        if not sec_title and not sec_body:
            continue
        if sec_title:
            story.append(Paragraph(_tex_inline_to_xml(sec_title), h1_style))
        cleaned = _clean_section_content(sec_body)
        if cleaned:
            story.append(Paragraph(_tex_inline_to_xml(cleaned), body_style))

    story.append(Spacer(1, 0.5 * cm))
    story.append(
        Paragraph(
            _tex_inline_to_xml(
                "Referências: Russell e Norvig (2021); Hart, Nilsson e Raphael (1968). "
                "Versão PDF gerada a partir de template-artigo/main.tex (sem pdflatex neste ambiente)."
            ),
            meta_style,
        )
    )

    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        rightMargin=2.5 * cm,
        leftMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
    )
    doc.build(story)
    print("gravado", OUT)


if __name__ == "__main__":
    main()
