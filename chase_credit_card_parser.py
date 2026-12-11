import csv
import io
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from clean_csv import clean_description

REQUIRED_COLUMNS = ["Post Date", "Description", "Type", "Amount"]

# Type (uppercase) -> (is_transfer, needs_review)
TYPE_BEHAVIOR = {
    "SALE": (False, False),
    "RETURN": (False, False),
    "ADJUSTMENT": (False, False),
    "PAYMENT": (True, False),
    "FEE": (False, True),
}
UNKNOWN_TYPE_BEHAVIOR = (False, True)


class ParseError(Exception):
    """Raised when the whole file can't be used (not a single bad row)."""


@dataclass
class ParsedTransaction:
    posted_date: date
    amount: Decimal
    raw_description: str
    description: str
    type: str
    is_transfer: bool
    needs_review: bool


@dataclass
class RejectedRow:
    line_number: int
    reason: str
    raw_text: str


@dataclass
class ParseResult:
    transactions: list = field(default_factory=list)
    rejected: list = field(default_factory=list)

    @property
    def rows_in_file(self):
        return len(self.transactions) + len(self.rejected)


def parse_chase_card_csv(data):
    # --- Stage 1: decode and check the header ---
    if isinstance(data, bytes):
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise ParseError("The file couldn't be read as text.")
    else:
        text = data.lstrip("\ufeff")

    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ParseError("The file is empty.")
    reader.fieldnames = [name.strip() for name in reader.fieldnames]

    missing = [col for col in REQUIRED_COLUMNS if col not in reader.fieldnames]
    if missing:
        raise ParseError(
            "This doesn't look like a Chase card file. Missing columns: "
            + ", ".join(missing)
        )

    result = ParseResult()

    # --- Stage 2: validate and convert each row ---
    for row in reader:
        line_number = reader.line_num
        raw_text = ",".join(str(v) for v in row.values() if v is not None)

        # extra fields land under the key None (e.g. two rows glued together)
        if None in row:
            result.rejected.append(
                RejectedRow(line_number, "Too many fields in this row", raw_text)
            )
            continue

        values = {key: (value or "").strip() for key, value in row.items()}

        if not any(values.values()):
            continue  # blank line

        missing_here = [col for col in REQUIRED_COLUMNS if not values[col]]
        if missing_here:
            result.rejected.append(
                RejectedRow(line_number, "Missing value: " + ", ".join(missing_here), raw_text)
            )
            continue

        try:
            posted_date = datetime.strptime(values["Post Date"], "%m/%d/%Y").date()
        except ValueError:
            result.rejected.append(
                RejectedRow(line_number, f"Bad Post Date: {values['Post Date']!r}", raw_text)
            )
            continue

        try:
            amount = Decimal(values["Amount"].replace(",", "").replace("$", ""))
            if not amount.is_finite():
                raise InvalidOperation
        except InvalidOperation:
            result.rejected.append(
                RejectedRow(line_number, f"Bad Amount: {values['Amount']!r}", raw_text)
            )
            continue

        # --- Stage 3: the Type column ---
        type_text = values["Type"]
        is_transfer, needs_review = TYPE_BEHAVIOR.get(
            type_text.upper(), UNKNOWN_TYPE_BEHAVIOR
        )

        # --- Stage 4: build the record ---
        raw_description = values["Description"]
        result.transactions.append(
            ParsedTransaction(
                posted_date=posted_date,
                amount=amount,
                raw_description=raw_description,
                description=clean_description(raw_description),
                type=type_text,
                is_transfer=is_transfer,
                needs_review=needs_review,
            )
        )

    return result