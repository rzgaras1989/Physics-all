#!/bin/bash
cd /home/claude/export
export PA_KEY=$(cat /home/claude/.pa_key)
unset DOCX_ONLY
for g in 10 11; do
  python3 build_dl.py $g > /tmp/dl$g.log 2>&1
  python3 build_pdf.py $g --out dl/g$g.pdf > /tmp/book$g.log 2>&1
  python3 docx_book.py $g dl/g$g.docx > /tmp/bookdocx$g.log 2>&1
done
echo ALLDONE > /tmp/all.done
