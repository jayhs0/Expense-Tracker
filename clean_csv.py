import re

PREFIXES = ["OFFER:", "DD *", "SQ *", "TST*"]


def clean_description(raw: str) -> str:
    # 1. trim and collapse repeated spaces
    text = " ".join(raw.split())

    # 2. strip one known prefix (case-insensitive)
    for prefix in PREFIXES:
        if text.upper().startswith(prefix):
            text = text[len(prefix):].strip()
            break

    # 3. spaced dash = separator; keep only what comes before it
    text = text.split(" - ")[0]

    # 4. remove "#" followed by digits
    text = re.sub(r"#\d+", "", text)

    # 5. remove standalone digit tokens (optionally with dash-digits)
    #    that come after the name, e.g. 004794, 0402205900, 1629-00
    text = re.sub(r"(?<=\s)\d+(?:-\d+)*(?=\s|$)", "", text)

    # 6. tidy leftovers and normalize case
    text = " ".join(text.split()).strip(" -")
    return text.upper() or " ".join(raw.split()).upper()