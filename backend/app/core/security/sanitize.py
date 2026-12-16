import bleach


def sanitize_html(value: str) -> str:
    return bleach.clean(value, tags=[], attributes={}, strip=True)
