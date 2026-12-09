"""Pure cleaning functions: no files, no database, so they are easy to test."""
import re

STORE_REGION = {"BLR": "South", "CHN": "South", "HYD": "South", "DEL": "North",
                "KOL": "East", "MUM": "West", "PUN": "West", "AHM": "West"}


def clean_region(text):
    """' south ' -> 'South'"""
    return text.strip().title()


def clean_phone(text):
    """Any phone format -> last 10 digits, or None if there aren't 10."""
    if text is None:
        return None
    digits = re.sub(r"\D", "", str(text))
    return digits[-10:] if len(digits) >= 10 else None


def to_amount(text):
    """Money text -> float, or None for blanks, junk and negatives. '₹1,234.50' -> 1234.5"""
    if text is None:
        return None
    s = str(text).replace("Rs.", "").replace("₹", "").replace(",", "").strip()
    if s in ("", "NA", "N/A"):
        return None
    try:
        value = float(s)
    except ValueError:
        return None
    return value if value >= 0 else None


def store_region(code):
    """'KOL01' -> 'East'. Unknown store codes raise ValueError."""
    key = code.strip().upper()[:3]
    if key not in STORE_REGION:
        raise ValueError(f"unknown store code {code!r}")
    return STORE_REGION[key]
