"""Input-size limits, defined in one place. They sit far above any realistic field-trial dataset
(20,000 plots x 10 characters) and exist to stop abuse of the free, serverless hosting."""
from __future__ import annotations

MAX_FIELD_CHARS = 2_000_000        # one pasted text field
MAX_ROWS = 20_000                  # rows of data in one field
MAX_CELLS = 200_000                # numbers/cells in one field

MAX_UPLOAD_BYTES = 3 * 1024 * 1024         # uploaded file: Vercel takes 4.5 MB bodies and base64 adds a third
MAX_ZIP_UNCOMPRESSED = 50 * 1024 * 1024    # all members of an .xlsx, uncompressed
MAX_ZIP_RATIO = 100                        # uncompressed : compressed, per member
MAX_ZIP_MEMBERS = 1_000                    # parts in an .xlsx (a normal workbook has under ~50)
_RATIO_MIN_SIZE = 1_000_000                # small members may compress extremely well; only judge big ones


def check_text_size(text: str) -> None:
    """Raise a user-facing ValueError when pasted text is larger than SK Stat handles."""
    if len(text) > MAX_FIELD_CHARS:
        raise ValueError(f"This data box holds more than {MAX_FIELD_CHARS:,} characters; SK Stat handles up to "
                         f"{MAX_FIELD_CHARS:,}. Split the data or remove columns you do not need.")
    rows = text.count("\n") + 1
    if rows > MAX_ROWS:
        raise ValueError(f"This data has more than {MAX_ROWS:,} rows; SK Stat handles up to {MAX_ROWS:,}. "
                         "Split the data into parts and analyse them separately.")


def check_cells(n_cells: int) -> None:
    if n_cells > MAX_CELLS:
        raise ValueError(f"This data has more than {MAX_CELLS:,} cells; SK Stat handles up to {MAX_CELLS:,}. "
                         "Split the data into parts or remove columns you do not need.")
