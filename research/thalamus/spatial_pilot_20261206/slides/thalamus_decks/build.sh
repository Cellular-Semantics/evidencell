#!/bin/bash
# usage: build.sh deck.js out.pptx
set -e
cd "$(dirname "$0")"
SK=/Users/do12/.claude/skills/synced/fa0629fa-ddca-403f-8e46-0ef6afa8e118_e9a0416e-746c-450b-bd8e-b75dee467c16/pptx
NM=/private/tmp/claude-503/-Users-do12-Documents-GitHub-evidencell-wt-evidencell-main/13ef863c-6ddb-4e9a-a71f-5e74fc6400df/scratchpad/slides/node_modules
NODE_PATH=$NM node "$1"
uv run -q --with lxml --with defusedxml --with python-pptx --with Pillow python $SK/scripts/office/validate.py "$2"
/Users/do12/Applications/Libre_Office/LibreOffice.app/Contents/MacOS/soffice --headless --convert-to pdf "$2" >/dev/null 2>&1
P=${2%.pptx}
rm -f "$P"-*.jpg
pdftoppm -jpeg -r 90 "$P.pdf" "$P"
python3 -c "
from PIL import Image; import glob,sys
for f in sorted(glob.glob('$P-*.jpg')):
    Image.open(f).verify(); print(f)"
