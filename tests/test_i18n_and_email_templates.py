from app import i18n
from app.email_templates import LOGO_CID, alert_html, plain_to_html
from app.mailer import _build_message


def test_normalize_language_defaults_to_english():
    assert i18n.normalize_language("es") == "es"
    assert i18n.normalize_language("ES") == "es"
    assert i18n.normalize_language("fr") == "en"
    assert i18n.normalize_language(None) == "en"


def test_t_uses_requested_language_and_formats_params():
    assert i18n.t("job.done.title", "en", job_type="backup_import") == (
        "Job completed: backup_import"
    )
    assert i18n.t("job.done.title", "es", job_type="backup_import") == (
        "Trabajo completado: backup_import"
    )


def test_get_ui_language_falls_back_when_database_fails(monkeypatch):
    def _fail():
        raise RuntimeError("db down")

    monkeypatch.setattr(i18n, "get_db_connection", _fail)
    assert i18n.get_ui_language() == "en"


def test_plain_to_html_embeds_logo_and_escapes_text():
    html = plain_to_html("S & <T>", "linea <b>", "en")
    assert f"cid:{LOGO_CID}" in html
    assert "&lt;b&gt;" in html
    assert "<b>" not in html
    assert "linea" in html
    assert "S &amp; &lt;T&gt;" in html


def test_alert_html_is_localized_and_filters_unsafe_urls():
    html = alert_html(
        {
            "alertname": "CPU Alta",
            "severity": "critical",
            "generator_url": "javascript:alert(1)",
        },
        {
            "summary": "Saturacion",
            "root_cause": "Carga excesiva",
            "checks": ["Revisar workers"],
        },
        "es",
        "[CRITICAL] CPU Alta",
    )
    assert "Qué está pasando" in html
    assert "Causa raíz" in html
    assert "Qué revisar" in html
    assert "CPU Alta" in html
    assert "javascript:" not in html


def test_mailer_builds_related_multipart_with_logo():
    msg = _build_message(
        "dest@example.com",
        "Asunto",
        "Cuerpo",
        {"from_addr": "from@example.com"},
        None,
        "en",
    )
    assert msg.get_content_type() == "multipart/related"
    parts = msg.get_payload()
    assert [part.get_content_type() for part in parts] == [
        "multipart/alternative",
        "image/png",
    ]
    assert parts[1].get("Content-ID") == f"<{LOGO_CID}>"
    alternatives = parts[0].get_payload()
    assert [part.get_content_type() for part in alternatives] == [
        "text/plain",
        "text/html",
    ]
