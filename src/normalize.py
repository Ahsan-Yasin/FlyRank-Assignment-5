"""Stage 4: raw strings -> clean values."""
import re

_PRICE_RE = re.compile(r"\d+\.?\d*")


def parse_price_gbp(price_text: str) -> float:
    """'£51.77' -> 51.77. Raises ValueError if no number is found."""
    if not price_text:
        raise ValueError("empty price_text")
    match = _PRICE_RE.search(price_text)
    if not match:
        raise ValueError(f"could not find a number in price_text: {price_text!r}")
    return float(match.group())


def parse_in_stock(availability_text: str) -> bool:
    """'In stock (22 available)' -> True. Purely additive, not required by the spec,
    but the raw availability_text is always kept alongside it either way."""
    if not availability_text:
        return False
    return "in stock" in availability_text.lower()
