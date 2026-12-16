from app.core.security.sanitize import sanitize_html


def test_sanitize_removes_html_but_keeps_text():
    assert sanitize_html("<b>Привет</b><script>alert(1)</script>") == "Приветalert(1)"
