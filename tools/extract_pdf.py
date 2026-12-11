#!/usr/bin/env python3
"""Holt die Original-Bilder aus einem Export-PDF und legt sie unter ihrem Pfad ab.
Aufruf: python3 tools/extract_pdf.py datei.pdf export.json <pdf-asset-id> bilder_ordner"""
import json, os, shutil, subprocess, sys, tempfile
pdf, exp, pid, out = sys.argv[1:5]
paths = next(p['paths'] for p in json.load(open(exp))['pdfs'] if p['id'] == pid)
tmp = tempfile.mkdtemp()
subprocess.run(['pdfimages', '-j', pdf, os.path.join(tmp, 'i')], check=True)
files = sorted(os.listdir(tmp))
assert len(files) == len(paths), f'{len(files)} Bilder im PDF, aber {len(paths)} Pfade'
for f, p in zip(files, paths):
    dst = os.path.join(out, p.lstrip('/'))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(os.path.join(tmp, f), dst)
print(len(paths), 'Bilder aus', pid)
