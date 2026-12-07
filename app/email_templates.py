import html
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from .i18n import t

LOGO_CID = "anomalia-logo"

_BG = "#0f172a"
_CARD = "#1e293b"
_BORDER = "#334155"
_TEXT = "#f1f5f9"
_MUTED = "#94a3b8"
_ACCENT = "#0891b2"
_ACCENT_LIGHT = "#06b6d4"

_SEVERITY_COLORS = {
    "critical": "#ef4444",
    "high": "#f97316",
    "medium": "#eab308",
    "low": "#22c55e",
    "info": _ACCENT,
}


def _esc(value: Any) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def _safe_url(value: Any) -> str:
    url = str(value or "")
    parsed = urlparse(url)
    return url if parsed.scheme in ("http", "https") and parsed.netloc else ""


def _paragraph(text: Any, size: int = 15, color: str = _TEXT) -> str:
    return (
        f'<p style="margin:0 0 12px;font-size:{size}px;line-height:1.55;'
        f'color:{color};">{_esc(text)}</p>'
    )


def _section(label: str, content: str) -> str:
    return (
        '<tr><td style="padding:0 0 18px;">'
        f'<p style="margin:0 0 6px;font-size:11px;letter-spacing:1.2px;'
        f'text-transform:uppercase;color:{_MUTED};font-weight:bold;">{_esc(label)}</p>'
        f'{content}'
        '</td></tr>'
    )


def _wrap(title: str, body_rows: str, language: str, preheader: Optional[str] = None) -> str:
    preheader_text = _esc(preheader or title)
    return f"""<!DOCTYPE html>
<html lang="{_esc(language)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_esc(title)}</title>
</head>
<body style="margin:0;padding:0;background-color:{_BG};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{preheader_text}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{_BG};padding:32px 12px;">
<tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;background-color:{_CARD};border:1px solid {_BORDER};border-radius:12px;">
<tr><td style="padding:28px 32px 12px;text-align:center;border-bottom:1px solid {_BORDER};">
<img src="cid:{LOGO_CID}" alt="Anomalia" width="180" style="display:inline-block;max-width:180px;height:auto;border:0;">
<p style="margin:10px 0 0;font-size:12px;letter-spacing:1.5px;text-transform:uppercase;color:{_MUTED};">{_esc(title)}</p>
</td></tr>
<tr><td style="padding:24px 32px 8px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{body_rows}
</table>
</td></tr>
<tr><td style="padding:16px 32px 28px;border-top:1px solid {_BORDER};">
<p style="margin:0;font-size:12px;color:{_MUTED};text-align:center;">{_esc(t('email.alert.footer', language))}</p>
</td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""


def plain_to_html(subject: str, body: str, language: str) -> str:
    paragraphs = "".join(
        _paragraph(line) if line.strip() else '<div style="height:8px;"></div>'
        for line in str(body or "").splitlines()
    )
    rows = f'<tr><td style="padding:0 0 4px;">{paragraphs}</td></tr>'
    return _wrap(subject, rows, language, preheader=body[:120])


def alert_html(
    alert: Dict[str, Any],
    analysis: Dict[str, Any],
    language: str,
    title: str,
) -> str:
    severity = str(analysis.get("severity") or alert.get("severity") or "info").lower()
    color = _SEVERITY_COLORS.get(severity, _ACCENT)
    alert_name = alert.get("alertname") or "Alerta"

    badge = (
        f'<span style="display:inline-block;padding:4px 12px;border-radius:12px;'
        f'background-color:{color};color:#ffffff;font-size:11px;font-weight:bold;'
        f'letter-spacing:1px;text-transform:uppercase;">{_esc(severity)}</span>'
    )
    heading = (
        f'<p style="margin:12px 0 20px;font-size:22px;line-height:1.3;'
        f'font-weight:bold;color:{_TEXT};">{_esc(alert_name)}</p>'
    )

    rows = f'<tr><td style="padding:0 0 8px;">{badge}{heading}</td></tr>'

    summary = analysis.get("summary") or alert.get("summary") or ""
    if summary:
        rows += _section(t("email.alert.summary", language), _paragraph(summary, 16))

    root_cause = analysis.get("root_cause") or ""
    if root_cause:
        rows += _section(
            t("email.alert.root_cause", language),
            _paragraph(root_cause),
        )

    checks_raw = analysis.get("checks") or []
    checks: List[Any] = (
        list(checks_raw) if isinstance(checks_raw, (list, tuple, set)) else [checks_raw]
    )
    if checks:
        items = "".join(
            f'<li style="margin:0 0 6px;color:{_TEXT};font-size:15px;line-height:1.5;">{_esc(check)}</li>'
            for check in checks
        )
        rows += _section(
            t("email.alert.checks", language),
            f'<ol style="margin:0;padding-left:20px;">{items}</ol>',
        )

    source = _safe_url(alert.get("generator_url"))
    if source:
        link = (
            f'<a href="{_esc(source)}" style="display:inline-block;padding:10px 18px;'
            f'background-color:{_ACCENT};color:#ffffff;text-decoration:none;'
            f'border-radius:8px;font-size:14px;font-weight:bold;">'
            f'{_esc(t("email.alert.view_source", language))}</a>'
        )
        rows += _section(t("email.alert.source", language), link)

    return _wrap(t("email.alert.title", language), rows, language, preheader=summary[:120])
