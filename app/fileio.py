"""File upload parsing (CSV / TSV / TXT / Excel) and Excel export of results."""
from __future__ import annotations

import base64
import csv
import io
import math
from datetime import date, datetime

MAX_BYTES = 5 * 1024 * 1024
TEXT_EXT = {"csv", "tsv", "txt", "tab", "dat"}
EXCEL_EXT = {"xlsx", "xlsm"}


def _cell_text(v) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            return ""
        return str(int(v)) if v.is_integer() else f"{v:.12g}"
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    return str(v).strip()


def _is_number(s: str) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def _trim(rows: list[list[str]]) -> list[list[str]]:
    """Drop trailing empty cells, leading/trailing empty rows and fully empty columns.
    Empty rows in the middle are kept: they separate blocks (environments, characters)."""
    rows = [list(r) for r in rows]
    for r in rows:
        while r and r[-1] == "":
            r.pop()
    while rows and not rows[0]:
        rows.pop(0)
    while rows and not rows[-1]:
        rows.pop()
    if not rows:
        return rows
    ncol = max(len(r) for r in rows)
    keep = [j for j in range(ncol) if any(j < len(r) and r[j] != "" for r in rows)]
    out = []
    for r in rows:
        out.append([r[j] if j < len(r) else "" for j in keep] if r else [])
    for r in out:
        while r and r[-1] == "":
            r.pop()
    return out


def _sniff_rows(text: str) -> list[list[str]]:
    lines = text.splitlines()
    sample = "\n".join(l for l in lines[:50] if l.strip())
    if "\t" in sample:
        delim = "\t"
    else:
        try:
            delim = csv.Sniffer().sniff(sample, delimiters=",;|").delimiter
        except csv.Error:
            delim = None
    if delim is None:
        return [l.split() for l in lines]
    return [[c.strip() for c in row] for row in csv.reader(lines, delimiter=delim)]


def _decode(raw: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("Could not read the file's text encoding; save it as UTF-8 CSV.")


def parse_upload(filename: str, content_b64: str, sheet: str | None = None) -> dict:
    """Return the file as a grid of strings plus layout guesses for the UI."""
    try:
        raw = base64.b64decode(content_b64, validate=True)
    except (ValueError, TypeError):
        raise ValueError("The uploaded file could not be decoded.") from None
    if len(raw) > MAX_BYTES:
        raise ValueError(f"File is larger than {MAX_BYTES // (1024 * 1024)} MB.")
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    sheets: list[str] = []
    if ext in EXCEL_EXT:
        from openpyxl import load_workbook
        try:
            wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        except Exception:
            raise ValueError("This does not look like a valid Excel (.xlsx) file.") from None
        sheets = wb.sheetnames
        name = sheet if sheet in sheets else sheets[0]
        rows = [[_cell_text(v) for v in r] for r in wb[name].iter_rows(values_only=True)]
        wb.close()
        sheet = name
    elif ext == "xls":
        raise ValueError("Old .xls files are not supported. In Excel use Save As → .xlsx or .csv, then upload again.")
    elif ext in TEXT_EXT or ext == "":
        rows = _sniff_rows(_decode(raw))
        sheet = None
    else:
        raise ValueError(f"Unsupported file type '.{ext}'. Upload .csv, .tsv, .txt or .xlsx.")
    rows = _trim(rows)
    if not rows:
        raise ValueError("The file (or sheet) is empty.")
    filled = [r for r in rows if r]
    first = filled[0]
    rest = filled[1:]
    header = bool(rest) and any(c and not _is_number(c) for c in first) and \
        sum(_is_number(c) for r in rest[:5] for c in r if c) >= 0.6 * max(1, sum(1 for r in rest[:5] for c in r if c))
    body = rest if header else filled
    label_col = bool(body) and sum(1 for r in body if r and r[0] and not _is_number(r[0])) >= 0.6 * len(body) \
        and any(len(r) > 1 for r in body)
    return {
        "sheets": sheets,
        "sheet": sheet,
        "rows": rows,
        "n_rows": len(filled),
        "n_cols": max(len(r) for r in filled),
        "header_guess": header,
        "label_col_guess": label_col,
    }


# ---------------------------------------------------------------- Excel export
GREEN, INK, MUTED, BAND, LINE = "2E6B3F", "1B2A20", "56665A", "F3F6EF", "C9D3C4"
P_COLUMNS = ("p-value", "p value", "adjusted p value", "p (approx.)", "p (normal approx.)", "p (exact)", "p")
SIG_COLUMNS = ("sig.", "summary", "sig. of r_p", "sig. (bi ≠ 1)")


def _as_number(v):
    """Numbers stay numbers; numeric strings such as '1.7523e-05' become numbers so Excel can format them."""
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float)):
        return v
    s = str(v).strip()
    try:
        return float(s) if s and s.lower() not in ("nan", "inf", "-inf") else v
    except ValueError:
        return v


def _number_format(v, column: str) -> str:
    col = column.strip().lower()
    if isinstance(v, int) and not isinstance(v, bool):
        return "0"
    a = abs(v)
    if col in P_COLUMNS or col.startswith("p-value") or col.startswith("adjusted p"):
        return "0.00E+00" if 0 < a < 1e-4 else "0.0000"
    if a != 0 and (a < 1e-4 or a >= 1e9):
        return "0.00E+00"
    if float(v).is_integer() and a < 1e9:
        return "#,##0" if a >= 1e4 else "0"
    if a >= 1e4:
        return "#,##0.00"
    if a < 1:                                  # keep at least 4 significant digits, as on screen
        return "0." + "0" * min(8, max(4, 3 - math.floor(math.log10(a))))
    return "0.0000"


def export_xlsx(result: dict, charts: list[dict] | None = None, inputs: list[list[str]] | None = None,
                module: str | None = None) -> bytes:
    """Thesis-ready workbook: a formatted Results sheet (tables, notes and the graphs as images, in the order
    shown on screen) and an Input data sheet with the settings and data that produced it."""
    from openpyxl import Workbook
    from openpyxl.drawing.image import Image as XLImage
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    title = result.get("title", "Results")
    wb = Workbook()
    wb.properties.title = title
    wb.properties.creator = "SK Stat"
    ws = wb.active
    ws.title = "Results"
    ws.sheet_view.showGridLines = False
    thin = Side(style="thin", color=LINE)
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill = PatternFill("solid", fgColor=GREEN)
    band_fill = PatternFill("solid", fgColor=BAND)
    note_fill = PatternFill("solid", fgColor="F7F6EE")
    warn_fill = PatternFill("solid", fgColor="FBF0D9")
    widths: dict[int, float] = {}
    max_cols = max([len(s.get("columns", [])) for s in result.get("sections", []) if s.get("type") == "table"] or [6])
    span = max(6, max_cols)

    def width(col, text, cap=42):
        longest = max((len(part) for part in str(text).split("\n")), default=0)
        widths[col] = max(widths.get(col, 9), min(cap, longest * 1.1 + 2))

    ws.cell(row=1, column=1, value="SK Stat — statistics for agricultural research").font = Font(size=9, color=MUTED)
    c = ws.cell(row=2, column=1, value=title)
    c.font = Font(size=16, bold=True, color=GREEN)
    meta = f"Generated {datetime.now():%d %b %Y, %H:%M}" + (f"  ·  Analysis: {module}" if module else "")
    ws.cell(row=3, column=1, value=meta).font = Font(size=9, italic=True, color=MUTED)
    for col in range(1, span + 1):
        ws.cell(row=4, column=col).border = Border(top=Side(style="medium", color=GREEN))
    row = 5
    images = {}
    for ch in charts or []:
        images.setdefault(int(ch.get("i", -1)), []).append(ch)

    def put_images(i):
        nonlocal row
        for ch in images.get(i, []):
            try:
                img = XLImage(io.BytesIO(base64.b64decode(ch["png"])))
            except Exception:
                continue
            w, h = float(ch.get("w") or img.width), float(ch.get("h") or img.height)
            scale = min(1.0, 680 / w)
            img.width, img.height = int(w * scale), int(h * scale)
            if ch.get("title"):
                ws.cell(row=row, column=1, value=ch["title"]).font = Font(size=12, bold=True, color=INK)
                row += 1
            ws.add_image(img, f"A{row}")
            row += math.ceil(img.height / 20) + 2

    for idx, s in enumerate(result.get("sections", [])):
        kind = s.get("type")
        if kind == "table":
            put_images(idx)                        # a mean-comparison chart sits above its table
            cols = s.get("columns", [])
            h = ws.cell(row=row, column=1, value=s.get("heading", ""))
            h.font = Font(size=12, bold=True, color=INK)
            row += 1
            for j, col in enumerate(cols, 1):
                cell = ws.cell(row=row, column=j, value=col)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = head_fill
                cell.border = box
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                width(j, col, cap=24)
            ws.row_dimensions[row].height = 30 if any(len(str(c)) > 14 for c in cols) else 18
            row += 1
            for n, r in enumerate(s.get("rows", [])):
                for j, v in enumerate(r, 1):
                    colname = str(cols[j - 1]) if j - 1 < len(cols) else ""
                    val = _as_number(v) if j > 1 else v
                    cell = ws.cell(row=row, column=j, value=val)
                    cell.border = box
                    if n % 2:
                        cell.fill = band_fill
                    if j == 1:
                        cell.font = Font(bold=True, color=INK)
                        cell.alignment = Alignment(horizontal="left", vertical="center")
                    elif colname.strip().lower() in SIG_COLUMNS or colname.strip().lower() == "group":
                        sv = str(v)
                        cell.alignment = Alignment(horizontal="center")
                        cell.font = Font(bold=sv not in ("NS", "ns", ""),
                                         color=MUTED if sv in ("NS", "ns") else ("865509" if colname.lower() == "group" else GREEN))
                    elif isinstance(val, (int, float)) and not isinstance(val, bool):
                        cell.number_format = _number_format(val, colname)
                        cell.alignment = Alignment(horizontal="right")
                    else:
                        cell.alignment = Alignment(horizontal="center" if j > 1 else "left")
                    width(j, v if not isinstance(val, float) else f"{val:,.4f}")
                row += 1
            row += 1
        elif kind == "chart":
            put_images(idx)
        elif kind == "note":
            warn = "warning" in str(s.get("heading") or "").lower()
            text = (f"{s['heading']}: " if s.get("heading") else "") + s.get("text", "")
            cell = ws.cell(row=row, column=1, value=text)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.font = Font(size=10, italic=not warn, bold=warn, color="7A4A00" if warn else MUTED)
            for col in range(1, span + 1):
                ws.cell(row=row, column=col).fill = warn_fill if warn else note_fill
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=span)
            total = sum(widths.get(col, 10) for col in range(1, span + 1)) or 80
            ws.row_dimensions[row].height = 15 * max(1, math.ceil(len(text) / max(40, total * 1.05))) + 4
            row += 2
    ws.cell(row=row + 1, column=1, value="Prepared with SK Stat. SE(m), SE(d) and C.D. follow the conventions of "
            "Indian agricultural theses.").font = Font(size=8, italic=True, color=MUTED)
    widths[1] = max(widths.get(1, 12), 14)
    for col, w in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = w
    ws.page_setup.orientation = "landscape" if max_cols > 8 else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.5
    ws.print_options.horizontalCentered = True
    ws.oddFooter.left.text = "SK Stat"
    ws.oddFooter.center.text = title[:80]
    ws.oddFooter.right.text = "Page &P of &N"

    if inputs:
        wi = wb.create_sheet("Input data")
        wi.sheet_view.showGridLines = False
        wi.cell(row=1, column=1, value=f"Input for: {title}").font = Font(size=13, bold=True, color=GREEN)
        r = 3
        for label, value in inputs:
            lab = wi.cell(row=r, column=1, value=str(label))
            lab.font = Font(bold=True, color=INK)
            lab.alignment = Alignment(vertical="top")
            text = str(value)
            if "\n" in text.strip() or "\t" in text:
                r0 = r
                for line in text.replace("\r", "").strip("\n").split("\n"):
                    cells = line.split("\t") if "\t" in line else (line.split(",") if "," in line else line.split())
                    for j, v in enumerate(cells, 2):
                        cell = wi.cell(row=r, column=j, value=_as_number(v.strip()) if v.strip() else None)
                        cell.border = box if line.strip() else Border()
                    r += 1
                r = max(r, r0 + 1) + 1
            else:
                wi.cell(row=r, column=2, value=_as_number(text))
                r += 1
        wi.column_dimensions["A"].width = 38
        for col in range(2, 40):
            wi.column_dimensions[get_column_letter(col)].width = 11
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
