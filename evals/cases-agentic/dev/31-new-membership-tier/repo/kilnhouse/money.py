def format_amount(cents: int) -> str:
    """Format cents with two decimals, e.g. 4200 as "42.00"."""
    sign = "-" if cents < 0 else ""
    units, rest = divmod(abs(cents), 100)
    return f"{sign}{units}.{rest:02d}"
