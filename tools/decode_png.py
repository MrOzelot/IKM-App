#!/usr/bin/env python3
"""Entpackt die Karten-Daten aus dem PNG, das der Knopf „Für die App bereitstellen“ hochlädt.
Aufruf: python3 tools/decode_png.py export.png export.json"""
import gzip, json, struct, sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
b = im.tobytes()
n = struct.unpack('>I', b[:4])[0]
d = json.loads(gzip.decompress(b[4:4 + n]))
json.dump(d, open(sys.argv[2], 'w'), ensure_ascii=False)
print('at', d['at'], '|', len(d['cards']), 'Karten,', len(d['tasks']), 'Aufgaben,', len(d['news']), 'Neuigkeiten')
