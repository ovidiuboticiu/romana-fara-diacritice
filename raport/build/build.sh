#!/bin/sh
# Construiește raportul IEAB v7. Utilizare: sh build.sh ../raport_<nume>.md  (din raport/build/ al experimentului)
set -e
cd "$(dirname "$0")"
SRC="${1:?da calea sursei .md}"
NUME=$(basename "$SRC" .md)
pandoc "$SRC" -f markdown+autolink_bare_uris+raw_tex --shift-heading-level-by=-1 --template=template.tex -o report.tex
xelatex -interaction=nonstopmode report.tex >/dev/null 2>&1 || true
xelatex -interaction=nonstopmode report.tex >/dev/null 2>&1 || true
xelatex -interaction=nonstopmode report.tex > build.log 2>&1 || true
grep -E "Overfull|Error|Missing character|Undefined" report.log | head -20 || true
pdfinfo report.pdf | grep -E "Pages|Page size"
cp report.pdf "../$NUME.pdf"
