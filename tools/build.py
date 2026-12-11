#!/usr/bin/env python3
"""Baut die verschlüsselten Inhalte der IKM-App.
Aufruf: IKM_PW=... python3 tools/build.py export.json bilder_ordner .
bilder_ordner enthält die Originale unter ihrem Pfad (notes/..., notizen/LFx/..., _blob/<id>).
Bestehende o/*.enc im Ziel bleiben erhalten; der Salt aus ziel/key.json wird wiederverwendet,
solange sich das Passwort nicht ändert."""
import base64, hashlib, json, os, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 600_000
src, imgdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
pw = os.environ['IKM_PW'].encode()
os.makedirs(os.path.join(out, 'o'), exist_ok=True)

keyfile = os.path.join(out, 'key.json')
meta = json.load(open(keyfile)) if os.path.exists(keyfile) else None
salt = base64.b64decode(meta['salt']) if meta else os.urandom(16)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw)
g = AESGCM(key)
enc = lambda b: (lambda iv: iv + g.encrypt(iv, b, None))(os.urandom(12))

# Prüfen, ob das Passwort zum bestehenden Salt/Check passt; sonst alles neu verschlüsseln
fresh = True
if meta:
    c = base64.b64decode(meta['check'])
    try:
        g.decrypt(c[:12], c[12:], None); fresh = False
    except Exception:
        fresh = True
if fresh and meta:  # Passwort geändert: neuen Salt, alte Originale verwerfen
    salt = os.urandom(16)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw)
    g = AESGCM(key)
    for f in os.listdir(os.path.join(out, 'o')):
        os.remove(os.path.join(out, 'o', f))
json.dump({'salt': base64.b64encode(salt).decode(), 'iter': ITER,
           'check': base64.b64encode(enc(b'ikm')).decode()}, open(keyfile, 'w'))

data = json.load(open(src))
orig = {}
# bisherige Originale übernehmen (aus der alten data.enc), damit nicht jedes Mal alle Bilder nötig sind
old_enc = os.path.join(out, 'data.enc')
if not fresh and os.path.exists(old_enc):
    try:
        b = open(old_enc, 'rb').read()
        prev = json.loads(g.decrypt(b[:12], b[12:], None))
        orig.update({k: v for k, v in prev.get('orig', {}).items() if os.path.exists(os.path.join(out, v))})
    except Exception as e:
        print('Hinweis: alte Inhalte nicht lesbar:', e)
for root, _, files in os.walk(imgdir):
    for f in files:
        full = os.path.join(root, f)
        rel = os.path.relpath(full, imgdir).replace(os.sep, '/')
        path = '/' + rel if rel.startswith('_blob/') else rel
        name = hashlib.sha256(salt + path.encode()).hexdigest()[:20] + '.enc'
        dst = os.path.join(out, 'o', name)
        if not os.path.exists(dst):
            open(dst, 'wb').write(enc(open(full, 'rb').read()))
        orig[path] = 'o/' + name

app = {'at': data.get('at'), 'cards': data.get('cards', []), 'tasks': data.get('tasks', []),
       'news': [{k: n.get(k) for k in ('id', 'title', 'text', 'type', 'at')} for n in data.get('news', [])], 'notes': data.get('notes', []), 'pmap': data.get('pmap', {}),
       'orig': orig}
for c in app['cards']:  # nur Felder, die die App braucht
    for k in list(c):
        if k not in ('id', 't', 's', 'e', 'f', 'k', 'img', 'c', 'u'):
            del c[k]
open(os.path.join(out, 'data.enc'), 'wb').write(enc(json.dumps(app, ensure_ascii=False).encode()))
print(f"{len(app['cards'])} Karten, {len(app['tasks'])} Aufgaben, {len(app['news'])} Neuigkeiten, {len(orig)} Originale")
