#!/usr/bin/env python3
"""Baut words.js aus den Wortlisten in data/*.txt.
Format: '# id|Name' (Kategorie), '@Unterkategorie', '1: a, b, c' (1=einfach, 2=mittel, 3=schwer).
Prüft: Duplikate (normalisiert), Sperrliste, Zeichensatz, Länge."""
import glob, json, re, sys, unicodedata, os

HERE = os.path.dirname(os.path.abspath(__file__))
# Begriffe, die selbst ein Komma enthalten
COMMA = ["Papers, Please", "Gute Zeiten, schlechte Zeiten", "Ich sehe was, was du nicht siehst",
         "Hör mal, wer da hämmert", "Wetten, dass..?"]

def norm(t):
    t = t.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', t)

block = set()
bp = os.path.join(HERE, 'data', 'sperrliste.txt')
if os.path.exists(bp):
    for l in open(bp, encoding='utf-8'):
        l = l.strip()
        if l and not l.startswith('#'):
            block.add(l)

VALID = re.compile(r"^[\w][\w .,'’&/+!?:…–\-]*$", re.U)
cats, order, seen, issues = {}, [], {}, []
total = 0
for f in sorted(glob.glob(os.path.join(HERE, 'data', '*.txt'))):
    if f.endswith('sperrliste.txt'):
        continue
    cat = sub = None
    for ln, line in enumerate(open(f, encoding='utf-8'), 1):
        line = line.rstrip('\n').strip()
        if not line:
            continue
        if line.startswith('# '):
            cid, name = line[2:].split('|')
            cat = cid
            if cid not in cats:
                cats[cid] = {'n': name, 'subs': {}}
                order.append(cid)
            continue
        if line.startswith('@'):
            sub = line[1:].strip()
            cats[cat]['subs'].setdefault(sub, [[], [], []])
            continue
        m = re.match(r'^([123]):\s*(.*)$', line)
        if not m:
            issues.append(f'{f}:{ln} unbekannte Zeile'); continue
        d = int(m.group(1)); body = m.group(2)
        keep = {}
        for i, c in enumerate(COMMA):
            if c in body:
                body = body.replace(c, f'@@{i}@@')
        for raw in body.split(','):
            t = raw.strip()
            t = re.sub(r'@@(\d+)@@', lambda mm: COMMA[int(mm.group(1))], t)
            if not t:
                continue
            total += 1
            if t in block:
                continue
            if '(' in t or ')' in t:
                issues.append(f'Klammer entfernt: {t}'); continue
            if len(t) < 2 or len(t) > 48 or not VALID.match(t):
                issues.append(f'ungültig: {t}'); continue
            k = norm(t)
            if k in seen:
                continue
            seen[k] = (cat, sub)
            cats[cat]['subs'][sub][d - 1].append(t)

# Obergrenze je Kategorie: überzählige Begriffe werden zuerst bei 'schwer' von hinten gekürzt,
# damit die Kategorien ausgewogen bleiben (Gesamtziel ca. 10.000).
MAX_PER_CAT = 425
for cid in order:
    subs = cats[cid]['subs']
    n = sum(len(x) for l in subs.values() for x in l)
    lvl = 2
    while n > MAX_PER_CAT and lvl >= 1:
        cand = [s for s in subs if len(subs[s][lvl]) > 0]
        if not cand:
            lvl -= 1; continue
        big = max(cand, key=lambda s: len(subs[s][lvl]))
        if lvl == 1 and len(subs[big][lvl]) <= 8:
            break
        subs[big][lvl].pop(); n -= 1

out = []
count = 0
per = {}
for cid in order:
    c = cats[cid]
    subs = {}
    for s, lists in c['subs'].items():
        if any(lists):
            subs[s] = ['|'.join(x) for x in lists]
            per[cid] = per.get(cid, 0) + sum(len(x) for x in lists)
    count += per.get(cid, 0)
    out.append([cid, c['n'], subs])

js = '/* Automatisch erzeugt mit build.py – nicht von Hand bearbeiten. */\n'
js += f'window.IMPOSTER_WORDS={json.dumps(out, ensure_ascii=False, separators=(",", ":"))};\n'
open(os.path.join(HERE, 'words.js'), 'w', encoding='utf-8').write(js)
print('Rohbegriffe:', total, '| Endgültig:', count)
for k, v in per.items():
    print(f'  {k:12s} {v}')
if '-v' in sys.argv:
    for i in issues:
        print(i)
