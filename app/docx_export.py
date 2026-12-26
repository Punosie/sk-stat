"""Word (.docx) export: the results as real, editable tables in the plain style theses use (rules above and below, none
between columns). Written directly as Office Open XML with the standard library, so the server needs no extra package."""
from __future__ import annotations

import base64
import binascii
import io
import re
import struct
import zipfile
from datetime import datetime
from xml.sax.saxutils import escape, quoteattr

from fileio import RESULT_NOTICE
from opstat_engine import __version__

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
_BAD = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")      # not allowed in XML at all
_NUMBER = re.compile(r"^(< ?)?[-+−]?\d[\d,]*(\.\d+)?(e[-+]?\d+)?\*{0,4}$", re.I)
EMU = 9525                   # per CSS pixel
TEXT_WIDTH = 9026            # twips between the margins of a portrait A4 page
PX_WIDTH = 600               # the same width in pixels


def _t(v) -> str:
    return escape(_BAD.sub("", str("" if v is None else v)))


def _run(text, bold=False, italic=False, size=None) -> str:
    props = ("<w:b/>" if bold else "") + ("<w:i/>" if italic else "") + \
        (f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>' if size else "")
    parts = _t(text).replace("\r", "").split("\n")
    body = "<w:br/>".join(f'<w:t xml:space="preserve">{p}</w:t>' for p in parts)
    return f"<w:r>{f'<w:rPr>{props}</w:rPr>' if props else ''}{body}</w:r>"


def _p(runs: str, style: str | None = None, align: str | None = None, keep=False) -> str:
    props = (f'<w:pStyle w:val="{style}"/>' if style else "") + ("<w:keepNext/>" if keep else "") + \
        (f'<w:jc w:val="{align}"/>' if align else "")
    return f"<w:p>{f'<w:pPr>{props}</w:pPr>' if props else ''}{runs}</w:p>"


def _border(**sides) -> str:
    return "<w:tcBorders>" + "".join(f'<w:{s} w:val="single" w:sz="{sides[s]}" w:space="0" w:color="000000"/>'
                                     for s in ("top", "bottom") if s in sides) + "</w:tcBorders>"


def _need(texts: list[str], size: int) -> tuple[int, int]:
    """Twips a column needs: (without breaking a number or a word of up to 18 letters, on one line). A Times digit is
    half as wide as the letter height; bold headings are a little wider."""
    def twips(n):
        return round(n * size * 5.6) + 220
    words = [w for t in texts for w in ([t] if _NUMBER.match(t) else t.split())]
    return twips(max([3] + [min(18, len(w)) if not _NUMBER.match(w) else len(w) for w in words])), \
        twips(max([3] + [min(34, len(t)) for t in texts]))


def _parts(needs: list[int]) -> list[list[int]]:
    """Column numbers of each table on the page: one table when it fits, else several that repeat the first column.
    Word itself refuses a table of more than 63 columns; the width limit always stops long before that."""
    parts, used = [[0]], needs[0]
    for j in range(1, len(needs)):
        if used + needs[j] > TEXT_WIDTH and len(parts[-1]) > 1:
            parts.append([0])
            used = needs[0]
        parts[-1].append(j)
        used += needs[j]
    return parts


def _table(cols: list, rows: list[list]) -> str:
    n = max([len(cols)] + [len(r) for r in rows] + [1])
    cols = [str(c) for c in cols] + [""] * (n - len(cols))
    rows = [[str("" if v is None else v).strip() for v in r] + [""] * (n - len(r)) for r in rows]
    texts = [[cols[j]] + [r[j] for r in rows] for j in range(n)]
    for size in (20, 17):
        needs = [_need(t, size) for t in texts]
        parts = _parts([least for least, _ in needs])
        if len(parts) == 1:
            break
    # a column of numbers is set to the right, so the decimal points line up
    # (also when a few words stand among them); short words such as group letters are centred
    def side(j):
        vals = [r[j] for r in rows if r[j] not in ("", "NS", "—", "-")]
        if j == 0:
            return "left"
        if 2 * sum(bool(_NUMBER.match(v)) for v in vals) >= len(vals):
            return "right"
        return "center" if max(map(len, vals)) <= 14 else "left"
    sides = [side(j) for j in range(n)]
    return "".join(_one_table(cols, rows, part, needs, sides, size) for part in parts)


def _one_table(cols, rows, part, needs, sides, size) -> str:
    least, full = [needs[j][0] for j in part], [needs[j][1] for j in part]
    spare = TEXT_WIDTH - sum(least)
    widths = [max(300, w + spare * f // sum(full)) for w, f in zip(least, full)]

    def cell(v, k, borders="", bold=False):
        return (f'<w:tc><w:tcPr><w:tcW w:w="{widths[k]}" w:type="dxa"/>{borders}<w:vAlign w:val="center"/></w:tcPr>'
                + _p(_run(v, bold=bold, size=size), "TableText", sides[part[k]]) + "</w:tc>")
    out = ['<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblLayout w:type="fixed"/>'
           '<w:tblCellMar><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr>'
           "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>",
           "<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>"
           + "".join(cell(cols[j], k, _border(top=12, bottom=6), True) for k, j in enumerate(part)) + "</w:tr>"]
    for i, r in enumerate(rows):
        last = _border(bottom=12) if i == len(rows) - 1 else ""
        out.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>"
                   + "".join(cell(r[j], k, last) for k, j in enumerate(part)) + "</w:tr>")
    return "".join(out) + "</w:tbl>" + _p("", "TableText")


def _png_size(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return (w, h) if w and h else None


def _picture(k: int, w: float, h: float, alt: str) -> str:
    cx, cy = round(w * EMU), round(h * EMU)
    name = quoteattr(_BAD.sub("", alt)[:200] or "Graph")
    return ('<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{k}" name="Graph {k}" descr={name}/>'
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
            f'<pic:nvPicPr><pic:cNvPr id="{k}" name="graph{k}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="img{k}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            "</wp:inline></w:drawing></w:r>")


def _style(sid, name, ppr="", rpr="", based="Normal") -> str:
    return (f'<w:style w:type="paragraph" w:styleId="{sid}"{" w:default=\"1\"" if sid == "Normal" else ""}>'
            f'<w:name w:val="{name}"/>{f"<w:basedOn w:val=\"{based}\"/>" if sid != "Normal" else ""}'
            f"<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>")


def _sz(n: int) -> str:
    return f'<w:sz w:val="{n}"/><w:szCs w:val="{n}"/>'


STYLES = (HEAD + f"<w:styles {NS}><w:docDefaults><w:rPrDefault><w:rPr>"
          '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
          f'{_sz(24)}<w:lang w:val="en-GB"/></w:rPr></w:rPrDefault></w:docDefaults>'
          + _style("Normal", "Normal", '<w:spacing w:after="120"/>')
          + _style("Heading1", "heading 1", '<w:keepNext/><w:spacing w:after="60"/><w:outlineLvl w:val="0"/>', "<w:b/>" + _sz(32))
          + _style("Heading2", "heading 2", '<w:keepNext/><w:spacing w:before="200" w:after="80"/><w:outlineLvl w:val="1"/>',
                   "<w:b/>" + _sz(24))
          + _style("TableText", "Table Text", '<w:spacing w:before="20" w:after="20"/>', _sz(20))
          + _style("Note", "Note", '<w:spacing w:after="120"/>', _sz(20)) + "</w:styles>")


def export_docx(result: dict, charts: list[dict] | None = None, inputs: list[list[str]] | None = None,
                module: str | None = None) -> bytes:
    """Every table, note and graph of a result in the order shown on screen, the settings used, and the notice to
    verify before publishing. Cells are written exactly as they arrive."""
    images: list[bytes] = []
    pics: dict[int, list[str]] = {}
    for ch in charts or []:
        try:
            png = base64.b64decode(ch["png"], validate=True)
            size = _png_size(png)
            i = int(ch.get("i", -1))
            w, h = float(ch.get("w") or 0) or (size or (0, 0))[0], float(ch.get("h") or 0) or (size or (0, 0))[1]
        except (KeyError, TypeError, ValueError, binascii.Error):
            continue
        if not size or not (0 < w < 1e5 and 0 < h < 1e5):
            continue
        images.append(png)
        scale = min(1.0, PX_WIDTH / w, 800 / h)
        title = str(ch.get("title") or "")
        pics.setdefault(i, []).append((_p(_run(title), "Heading2") if title else "")
                                      + _p(_picture(len(images), w * scale, h * scale, title or "Graph of the table below"),
                                           align="center", keep=True))
    body = [_p(_run(result.get("title", "Results")), "Heading1"),
            _p(_run((f"{module} · " if module else "") + f"{datetime.now():%d %B %Y}", italic=True), "Note"),
            _p(_run(RESULT_NOTICE.format(v=__version__), italic=True), "Note")]
    for i, s in enumerate(result.get("sections", [])):
        kind = s.get("type")
        if kind == "chart":
            body += pics.get(i, [])
        if kind == "table":
            body.append(_p(_run(s.get("heading", "")), "Heading2"))
            body += pics.get(i, [])                # the graph: under the heading, above its table
            body.append(_table(s.get("columns", []), s.get("rows", [])))
        elif kind == "note" and s.get("text"):
            head = s.get("heading")
            body.append(_p((_run(f"{head}: ", bold=True) if head else "") + _run(s["text"]), "Note"))
    short = [(k, v) for k, v in inputs or [] if str(v).strip() and "\n" not in str(v).strip()]
    if short:
        body.append(_p(_run("Settings used"), "Heading2"))
        body.append(_table(["Setting", "Value"], [[k, v] for k, v in short]))
    document = (HEAD + f"<w:document {NS}><w:body>{''.join(body)}"
                '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>'
                "</w:sectPr></w:body></w:document>")
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    pkg = "http://schemas.openxmlformats.org/package/2006"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", HEAD + f'<Types xmlns="{pkg}/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
                   '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                   '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>')
        z.writestr("_rels/.rels", HEAD + f'<Relationships xmlns="{pkg}/relationships">'
                   f'<Relationship Id="rId1" Type="{rel}/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/_rels/document.xml.rels", HEAD + f'<Relationships xmlns="{pkg}/relationships">'
                   f'<Relationship Id="rId1" Type="{rel}/styles" Target="styles.xml"/>'
                   + "".join(f'<Relationship Id="img{k}" Type="{rel}/image" Target="media/graph{k}.png"/>'
                             for k in range(1, len(images) + 1)) + "</Relationships>")
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", STYLES)
        for k, png in enumerate(images, 1):
            z.writestr(f"word/media/graph{k}.png", png)
    return buf.getvalue()
