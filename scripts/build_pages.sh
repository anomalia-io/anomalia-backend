#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

rm -rf .pages-build _site
mkdir -p .pages-build/reference/assets/images .pages-build/reference/assets/icons
cp -R docs/. .pages-build/reference/
cp frontend/assets/images/logo-email.png .pages-build/reference/assets/images/
cp frontend/assets/icons/favicon.ico .pages-build/reference/assets/icons/

mkdocs build --clean --strict -f mkdocs.yml

mkdir -p _site/guides _site/assets/videos _site/assets/images _site/assets/icons _site/js
cp -R frontend/guides/. _site/guides/
cp -R frontend/assets/videos/. _site/assets/videos/
cp frontend/assets/images/logo-email.png _site/assets/images/
cp frontend/assets/icons/favicon.ico _site/assets/icons/
cp frontend/js/i18n*.js _site/js/
cp scripts/pages-home.html _site/index.html

# En Pages no hay API de settings: fijar español para las guías copiadas.
python3 - <<'PY'
from pathlib import Path

for path in Path("_site/guides").glob("*.html"):
    text = path.read_text(encoding="utf-8")
    marker = '<script type="module">'
    if marker in text and "ANOMALIA_UI_LANGUAGE" not in text:
        text = text.replace(
            marker,
            '<script>window.ANOMALIA_UI_LANGUAGE = "es";</script>\n' + marker,
            1,
        )
        path.write_text(text, encoding="utf-8")
PY

printf 'Pages built at %s\n' "$ROOT/_site"
