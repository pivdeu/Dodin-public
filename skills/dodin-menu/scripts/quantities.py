# Ported verbatim from backend/utils/quantities.py (keep in sync).
"""
Deterministic post-processing to prettify ingredient quantities.

Claude picks the right unit system (metric / imperial); this module
cleans up the numbers so they look cook-friendly — no "0.99 lb" or
"247 ml".  Pure Python, zero LLM tokens.
"""

import re
import math
from fractions import Fraction

# ---------------------------------------------------------------------------
# Fraction helpers
# ---------------------------------------------------------------------------

# Common cooking fractions and their decimal equivalents
_COOK_FRACTIONS: list[tuple[float, str]] = [
    (0.125, "1/8"),
    (0.25,  "1/4"),
    (1 / 3, "1/3"),
    (0.375, "3/8"),
    (0.5,   "1/2"),
    (2 / 3, "2/3"),
    (0.75,  "3/4"),
]

_FRACTION_TOLERANCE = 0.06  # how close a decimal must be to snap to a fraction


def _decimal_to_cook_fraction(value: float) -> str | None:
    """
    If *value* (0 < value < 1) is close to a common cooking fraction,
    return the fraction string.  Otherwise return None.
    """
    for target, label in _COOK_FRACTIONS:
        if abs(value - target) <= _FRACTION_TOLERANCE:
            return label
    return None


# ---------------------------------------------------------------------------
# Snapping / rounding helpers
# ---------------------------------------------------------------------------

def _snap_to_shelf(value: float) -> float:
    """
    Round a number to the nearest "shelf-friendly" value based on its
    magnitude:
        < 5      → round to nearest 0.25
        5–20     → round to nearest 1
        20–100   → round to nearest 5
        100–500  → round to nearest 25
        500–2000 → round to nearest 50
        > 2000   → round to nearest 100
    """
    if value <= 0:
        return value

    if value < 5:
        return round(value * 4) / 4  # nearest 0.25
    if value < 20:
        return round(value)
    if value < 100:
        return round(value / 5) * 5
    if value < 500:
        return round(value / 25) * 25
    if value < 2000:
        return round(value / 50) * 50
    return round(value / 100) * 100


def _snap_temperature(value: float) -> int:
    """Snap a temperature to the nearest 5 (°C or °F)."""
    return round(value / 5) * 5


# ---------------------------------------------------------------------------
# Quantity string parsing
# ---------------------------------------------------------------------------

# Matches an optional leading number (integer, decimal, fraction, or mixed)
_NUM_RE = re.compile(
    r"""
    ^
    \s*
    (?:
        (\d+\s+\d+/\d+)        # mixed: "1 1/2"
      | (\d+/\d+)               # fraction: "1/2"
      | (\d+(?:[.,]\d+)?)       # decimal or integer: "2.5", "250", "2,5"
    )
    \s*
    """,
    re.VERBOSE,
)


def _parse_leading_number(text: str) -> tuple[float | None, str]:
    """
    Extract the leading numeric value from *text*.

    Returns (number, remainder) where remainder is the rest of the string
    after the number.  If no leading number is found, returns (None, text).
    """
    m = _NUM_RE.match(text)
    if not m:
        return None, text

    if m.group(1):  # mixed fraction "1 1/2"
        parts = m.group(1).split()
        whole = int(parts[0])
        frac = Fraction(parts[1])
        return float(whole + frac), text[m.end():]

    if m.group(2):  # fraction "1/2"
        return float(Fraction(m.group(2))), text[m.end():]

    if m.group(3):  # decimal / integer
        num_str = m.group(3).replace(",", ".")
        return float(num_str), text[m.end():]

    return None, text


# ---------------------------------------------------------------------------
# Temperature detection
# ---------------------------------------------------------------------------

_TEMP_RE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*°\s*(C|F)|(\d+(?:[.,]\d+)?)\s+(celsius|fahrenheit)\b",
    re.IGNORECASE,
)


def _prettify_temperatures(text: str) -> str:
    """Snap temperatures in *text* to the nearest 5."""

    def _repl(m: re.Match) -> str:
        # Handle both patterns: "number°C/F" or "number celsius/fahrenheit"
        if m.group(1):  # Pattern with ° symbol
            raw = float(m.group(1).replace(",", "."))
            unit = m.group(2)
        else:  # Pattern with full word
            raw = float(m.group(3).replace(",", "."))
            unit = m.group(4)
        
        snapped = _snap_temperature(raw)
        # Normalize to °C or °F
        if unit.upper() in ("C", "CELSIUS"):
            return f"{snapped}°C"
        return f"{snapped}°F"

    return _TEMP_RE.sub(_repl, text)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def prettify_quantity(quantity: str) -> str:
    """
    Clean up a single quantity string.

    Examples:
        "0.99"   → "1"
        "0.33"   → "1/3"
        "247"    → "250"
        "1.98"   → "2"
        "453.6"  → "450"
        "1 1/2"  → "1 1/2"  (already clean)
        "to taste" → "to taste"  (non-numeric, unchanged)
    """
    num, remainder = _parse_leading_number(quantity.strip())

    if num is None:
        # Non-numeric quantity ("to taste", "a pinch") — leave as-is
        return quantity

    snapped = _snap_to_shelf(num)

    # Determine if we should use a fraction representation
    whole = int(snapped)
    frac_part = snapped - whole

    if abs(frac_part) < 0.01:
        # Integer result
        formatted = str(whole)
    else:
        frac_str = _decimal_to_cook_fraction(frac_part)
        if frac_str:
            formatted = f"{whole} {frac_str}" if whole > 0 else frac_str
        else:
            # Fall back to a clean decimal
            if snapped == int(snapped):
                formatted = str(int(snapped))
            else:
                # At most 1 decimal place
                formatted = f"{snapped:.1f}".rstrip("0").rstrip(".")
        
    return (formatted + remainder).strip()


def prettify_grocery_item(item: str) -> str:
    """
    Prettify a grocery list string like "453.6g chicken thighs".
    Handles the leading quantity and leaves the rest alone.
    Also snaps any temperatures found in the string.
    """
    item = _prettify_temperatures(item)

    num, remainder = _parse_leading_number(item.strip())
    if num is None:
        return item

    snapped = _snap_to_shelf(num)

    whole = int(snapped)
    frac_part = snapped - whole

    if abs(frac_part) < 0.01:
        formatted = str(whole)
    else:
        frac_str = _decimal_to_cook_fraction(frac_part)
        if frac_str:
            formatted = f"{whole} {frac_str}" if whole > 0 else frac_str
        else:
            if snapped == int(snapped):
                formatted = str(int(snapped))
            else:
                formatted = f"{snapped:.1f}".rstrip("0").rstrip(".")

    # Ensure proper spacing: add space if remainder doesn't start with a unit
    if remainder and not remainder[0].isspace():
        # Common units that should be adjacent to the number (no space)
        common_units = ['g', 'kg', 'ml', 'l', 'lb', 'oz', 'tsp', 'tbsp', 'cup']
        # Check if remainder starts with a common unit
        starts_with_unit = any(remainder.lower().startswith(unit) for unit in common_units)
        if not starts_with_unit:
            remainder = ' ' + remainder
    
    return (formatted + remainder).strip()


def prettify_instruction(text: str) -> str:
    """Snap temperatures in an instruction string."""
    return _prettify_temperatures(text)
