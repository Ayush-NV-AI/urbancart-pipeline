import pytest
from urbancart.transforms import clean_phone, clean_region, store_region, to_amount


def test_clean_region():
    assert clean_region("  south ") == "South"


@pytest.mark.parametrize("raw, expected", [
    ("9379608825", "9379608825"),
    ("+91 93796 08825", "9379608825"),
    ("093796-08825", "9379608825"),
    ("N/A", None),
    (None, None),
])
def test_clean_phone(raw, expected):
    assert clean_phone(raw) == expected


@pytest.mark.parametrize("raw, expected", [
    ("1,234.50", 1234.5), ("₹2,925.27", 2925.27), ("Rs. 59,891", 59891.0), (" 950 ", 950.0),
    ("", None), ("NA", None), ("N/A", None), (None, None), ("abc", None), ("-50", None),
])
def test_to_amount(raw, expected):
    assert to_amount(raw) == expected


@pytest.mark.parametrize("code, region", [("BLR01", "South"), ("DEL01", "North"), ("KOL01", "East"),
                                          ("AHM01", "West"), ("MUM01", "West"), (" kol01 ", "East")])
def test_store_region(code, region):
    assert store_region(code) == region


def test_unknown_store_raises():
    with pytest.raises(ValueError):
        store_region("XYZ01")
