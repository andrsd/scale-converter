"""Core conversion logic and calculation helpers for Scale Converter."""

from dataclasses import dataclass
import math
import re
from typing import Optional

from scale_converter.units import UNITS, UnitDefinition, UnitSystem


@dataclass
class ConversionTableRow:
    label: str
    value: str


@dataclass
class ConversionResult:
    input_value: float
    from_unit: UnitDefinition
    to_unit: UnitDefinition
    scale_label: str
    scale_ratio: float
    output_value: float
    output_formatted: str
    summary_line: str
    table_rows: list[ConversionTableRow]


CUSTOM_SCALE_REGEX = re.compile(r"^1\s*:\s*([0-9]+(?:\.[0-9]+)?)$")


def parse_custom_scale(scale_str: str) -> float:
    """Parse a strict '1:X' scale string and return the scale ratio X as a float.

    Raises ValueError if the string does not match strict '1:X' format or if X <= 0.
    """
    scale_str = scale_str.strip()
    match = CUSTOM_SCALE_REGEX.match(scale_str)
    if not match:
        raise ValueError(
            "Custom scale must be in strict '1:X' format (e.g. '1:87' or '1:43.5')."
        )

    ratio = float(match.group(1))
    if ratio <= 0:
        raise ValueError("Scale ratio X must be greater than zero.")
    return ratio


def format_decimal(value: float, precision: int = 4) -> str:
    """Format a float with up to `precision` decimal places, stripping unnecessary trailing zeros."""
    if math.isnan(value) or math.isinf(value):
        return str(value)
    formatted = f"{value:.{precision}f}"
    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
    if formatted == "-0" or formatted == "":
        formatted = "0"
    return formatted


def format_fractional_inches(inches: float, denominator: int = 64) -> str:
    """Format decimal inches to the nearest fraction (e.g. 1/64 or 1/16)."""
    if inches < 0:
        sign = "-"
        inches = abs(inches)
    else:
        sign = ""

    whole = int(math.floor(inches))
    remainder = inches - whole
    num = int(round(remainder * denominator))

    if num == denominator:
        whole += 1
        num = 0

    if num == 0:
        return f"{sign}{whole} in"

    gcd = math.gcd(num, denominator)
    num //= gcd
    den = denominator // gcd

    if whole == 0:
        return f"{sign}{num}/{den} in"
    return f"{sign}{whole} {num}/{den} in"


def format_feet_and_inches(
    total_inches: float, round_to_fraction: Optional[int] = None
) -> str:
    """Format inches into feet + inches, optionally rounding inches to nearest fraction."""
    if total_inches < 0:
        sign = "-"
        total_inches = abs(total_inches)
    else:
        sign = ""

    feet = int(total_inches // 12)
    rem_inches = total_inches - (feet * 12)

    if round_to_fraction is not None:
        whole_in = int(math.floor(rem_inches))
        rem_frac = rem_inches - whole_in
        num = int(round(rem_frac * round_to_fraction))

        if num == round_to_fraction:
            whole_in += 1
            num = 0

        if whole_in == 12:
            feet += 1
            whole_in = 0

        if num == 0:
            in_str = f"{whole_in} in"
        else:
            gcd = math.gcd(num, round_to_fraction)
            r_num = num // gcd
            r_den = round_to_fraction // gcd
            if whole_in == 0:
                in_str = f"{r_num}/{r_den} in"
            else:
                in_str = f"{whole_in} {r_num}/{r_den} in"
    else:
        in_str = f"{format_decimal(rem_inches, precision=2)} in"

    if feet == 0:
        return f"{sign}{in_str}"
    return f"{sign}{feet} ft {in_str}"


def convert(
    value: float,
    from_unit_name: str,
    to_unit_name: str,
    scale_ratio: float,
    scale_label: str = "",
) -> ConversionResult:
    """Convert prototype dimension to scaled model dimension.

    Args:
        value: Prototype dimension
        from_unit_name: Unit of the prototype dimension
        to_unit_name: Target unit of the model dimension
        scale_ratio: Model scale ratio X (where scale is 1:X)
        scale_label: Display label for the scale (optional)
    """
    if scale_ratio <= 0:
        raise ValueError("Scale ratio must be greater than zero.")

    if from_unit_name not in UNITS:
        raise ValueError(f"Unknown unit: '{from_unit_name}'.")
    if to_unit_name not in UNITS:
        raise ValueError(f"Unknown unit: '{to_unit_name}'.")

    from_unit = UNITS[from_unit_name]
    to_unit = UNITS[to_unit_name]

    # Prototype size converted to base unit (meters)
    prototype_meters = value * from_unit.to_meters

    # Scaled model size in meters (Prototype / ScaleFactor)
    model_meters = prototype_meters / scale_ratio

    # Scaled model size in target unit
    output_val = model_meters / to_unit.to_meters
    output_formatted = format_decimal(output_val, precision=4)

    # Primary summary line: <input> <input unit> ≈ <output> <output unit>
    summary_line = (
        f"{format_decimal(value)} {from_unit.name} ≈ {output_formatted} {to_unit.name}"
    )

    table_rows: list[ConversionTableRow] = [
        ConversionTableRow(
            label=to_unit.name,
            value=f"{output_formatted} {to_unit.symbol}",
        )
    ]

    # Additional values for Metric -> Imperial conversions
    is_metric_to_imperial = (
        from_unit.system == UnitSystem.METRIC and to_unit.system == UnitSystem.IMPERIAL
    )

    if is_metric_to_imperial:
        if to_unit_name == "inch":
            # converting to inches:
            # - fractional inches (round to 1/64)
            # - feet + inches
            table_rows.append(
                ConversionTableRow(
                    label="fractional inches (round to 1/64)",
                    value=format_fractional_inches(output_val, denominator=64),
                )
            )
            table_rows.append(
                ConversionTableRow(
                    label="feet + inches",
                    value=format_feet_and_inches(output_val),
                )
            )
        elif to_unit_name == "feet":
            # converting to feet:
            # - feet + inches
            # - nearest 1/16 inch
            # - inches
            total_inches = output_val * 12.0
            table_rows.append(
                ConversionTableRow(
                    label="feet + inches",
                    value=format_feet_and_inches(total_inches),
                )
            )
            table_rows.append(
                ConversionTableRow(
                    label="nearest 1/16 inch",
                    value=format_feet_and_inches(total_inches, round_to_fraction=16),
                )
            )
            table_rows.append(
                ConversionTableRow(
                    label="inches",
                    value=f"{format_decimal(total_inches, precision=4)} in",
                )
            )
        elif to_unit_name == "yard":
            # converting to yards:
            # - feet
            # - feet + inches
            total_feet = output_val * 3.0
            total_inches = output_val * 36.0
            table_rows.append(
                ConversionTableRow(
                    label="feet",
                    value=f"{format_decimal(total_feet, precision=4)} ft",
                )
            )
            table_rows.append(
                ConversionTableRow(
                    label="feet + inches",
                    value=format_feet_and_inches(total_inches),
                )
            )

    return ConversionResult(
        input_value=value,
        from_unit=from_unit,
        to_unit=to_unit,
        scale_label=scale_label,
        scale_ratio=scale_ratio,
        output_value=output_val,
        output_formatted=output_formatted,
        summary_line=summary_line,
        table_rows=table_rows,
    )
