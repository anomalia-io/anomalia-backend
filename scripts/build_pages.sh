#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

rm -rf .pages-build _site
mkdir -p .pages-build/reference
cp -R docs/. .pages-build/reference/

mkdocs build --clean --strict -f mkdocs.yml

mkdir -p _site/guides _site/assets/videos _site/js
cp -R frontend/guides/. _site/guides/
cp -R frontend/assets/videos/. _site/assets/videos/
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
