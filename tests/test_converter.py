"""Unit tests for the conversion engine and unit definitions."""

import pytest

from scale_converter.converter import (
    convert,
    format_decimal,
    format_feet_and_inches,
    format_fractional_inches,
    parse_custom_scale,
)
from scale_converter.units import ORDERED_UNITS, SCALE_PRESETS, UNITS


def test_units_and_presets_definitions():
    """Verify required units and presets exist according to specifications."""
    expected_units = [
        "millimeter",
        "centimeter",
        "meter",
        "kilometer",
        "mile",
        "feet",
        "yard",
        "inch",
    ]
    for unit in expected_units:
        assert unit in UNITS
        assert unit in ORDERED_UNITS

    presets = {p.id: p for p in SCALE_PRESETS}
    assert "1:1" in presets and presets["1:1"].ratio == 1.0
    assert "HO" in presets and presets["HO"].ratio == 87.0
    assert "TT" in presets and presets["TT"].ratio == 120.0
    assert "N" in presets and presets["N"].ratio == 160.0
    assert "O" in presets and presets["O"].ratio == 48.0
    assert "custom" in presets and presets["custom"].ratio is None


def test_parse_custom_scale():
    """Verify strict 1:X custom scale parser."""
    assert parse_custom_scale("1:87") == 87.0
    assert parse_custom_scale("1:160") == 160.0
    assert parse_custom_scale("1:43.5") == 43.5
    assert parse_custom_scale("1: 72") == 72.0
    assert parse_custom_scale("  1:35  ") == 35.0

    # Invalid formats
    with pytest.raises(ValueError, match="Custom scale must be in strict '1:X' format"):
        parse_custom_scale("87")
    with pytest.raises(ValueError, match="Custom scale must be in strict '1:X' format"):
        parse_custom_scale("HO")
    with pytest.raises(ValueError, match="Custom scale must be in strict '1:X' format"):
        parse_custom_scale("1/-87")
    with pytest.raises(ValueError, match="greater than zero"):
        parse_custom_scale("1:0")


def test_format_decimal():
    """Verify decimal formatting with trimmed trailing zeros."""
    assert format_decimal(10.0) == "10"
    assert format_decimal(10.5) == "10.5"
    assert format_decimal(10.123456) == "10.1235"
    assert format_decimal(0.0) == "0"
    assert format_decimal(float("nan")) == "nan"
    assert format_decimal(float("inf")) == "inf"
    assert format_decimal(-0.0) == "0"


def test_format_fractional_inches():
    """Verify formatting inches to 1/64 fractions."""
    assert format_fractional_inches(0.0) == "0 in"
    assert format_fractional_inches(0.5) == "1/2 in"
    assert format_fractional_inches(0.25) == "1/4 in"
    assert format_fractional_inches(1.75) == "1 3/4 in"
    assert format_fractional_inches(2.0) == "2 in"
    # Negative inches
    assert format_fractional_inches(-1.5) == "-1 1/2 in"
    # 1/64 = 0.015625
    assert format_fractional_inches(0.015625) == "1/64 in"
    # Rounding up to whole inch
    assert format_fractional_inches(0.999) == "1 in"


def test_format_feet_and_inches():
    """Verify formatting inches to feet + inches."""
    # Under a foot
    assert format_feet_and_inches(6.0) == "6 in"
    # Over a foot
    assert format_feet_and_inches(14.5) == "1 ft 2.5 in"
    assert format_feet_and_inches(24.0) == "2 ft 0 in"
    # Negative inches
    assert format_feet_and_inches(-14.5) == "-1 ft 2.5 in"
    assert format_feet_and_inches(-6.0) == "-6 in"

    # With rounding to 1/16
    assert format_feet_and_inches(6.5, round_to_fraction=16) == "6 1/2 in"
    assert format_feet_and_inches(14.25, round_to_fraction=16) == "1 ft 2 1/4 in"
    # Carryover 11.99 inches with round_to_fraction=16 -> 1 ft 0 in
    assert format_feet_and_inches(11.99, round_to_fraction=16) == "1 ft 0 in"


def test_convert_1_to_1():
    """Verify 1:1 conversion (no scale)."""
    res = convert(1.0, "meter", "millimeter", 1.0)
    assert res.output_value == 1000.0
    assert res.output_formatted == "1000"
    assert res.summary_line == "1 meter ≈ 1000 millimeter"
    # Metric to metric has only one row
    assert len(res.table_rows) == 1
    assert res.table_rows[0].label == "millimeter"
    assert res.table_rows[0].value == "1000 mm"


def test_convert_metric_to_imperial_inches():
    """Verify metric to inch conversion includes fractional inches and feet + inches."""
    # Real world 10 meters in HO scale (1:87) -> model size
    # 10 m / 87 = 0.1149425287 m = 4.5252964 inches
    res = convert(10.0, "meter", "inch", 87.0)
    assert pytest.approx(res.output_value, rel=1e-4) == 4.5253
    assert len(res.table_rows) == 3
    assert res.table_rows[0].label == "inch"
    assert res.table_rows[1].label == "fractional inches (round to 1/64)"
    assert res.table_rows[2].label == "feet + inches"


def test_convert_metric_to_imperial_feet():
    """Verify metric to feet conversion includes feet+inches, nearest 1/16, and inches."""
    # 10 meters in 1:1 scale to feet -> ~32.8084 feet
    res = convert(10.0, "meter", "feet", 1.0)
    assert pytest.approx(res.output_value, rel=1e-4) == 32.8084
    assert len(res.table_rows) == 4
    assert res.table_rows[0].label == "feet"
    assert res.table_rows[1].label == "feet + inches"
    assert res.table_rows[2].label == "nearest 1/16 inch"
    assert res.table_rows[3].label == "inches"


def test_convert_metric_to_imperial_yards():
    """Verify metric to yard conversion includes feet and feet + inches."""
    res = convert(10.0, "meter", "yard", 1.0)
    assert len(res.table_rows) == 3
    assert res.table_rows[0].label == "yard"
    assert res.table_rows[1].label == "feet"
    assert res.table_rows[2].label == "feet + inches"


def test_convert_errors():
    """Verify error conditions on bad input."""
    with pytest.raises(ValueError, match="greater than zero"):
        convert(10.0, "meter", "inch", 0.0)
    with pytest.raises(ValueError, match="Unknown unit"):
        convert(10.0, "furlong", "inch", 87.0)
    with pytest.raises(ValueError, match="Unknown unit"):
        convert(10.0, "meter", "lightyear", 87.0)
