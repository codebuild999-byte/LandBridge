#!/usr/bin/env python3
"""Scanne le dossier ebooks/ et écrit ebooks/config.js (la navigation de l'aperçu).
Usage : python3 build_ebooks.py   (à lancer dans le dossier apercu/)

Structure : ebooks/<Version>/<Niveau>/<Section>/...
  - Section avec des images directement dedans  -> galerie simple
  - Section avec des sous-dossiers d'images      -> une étape par sous-dossier
Les noms de dossiers sont les noms affichés. Un préfixe "01_" sert à l'ordre
et n'est pas affiché. "(texte)" à la fin du nom devient une petite indication.
Les dossiers/fichiers commençant par . ou _ sont ignorés. Les dossiers sans image sont ignorés."""
import os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(BASE, 'ebooks')
IMG = ('.png', '.jpg', '.jpeg', '.webp')

def nat(s): return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]
def entries(p): return sorted((e for e in os.listdir(p) if not e.startswith(('.', '_'))), key=nat)
def isdir(*p): return os.path.isdir(os.path.join(*p))
def label(name):
    n = re.sub(r'^\d+[_\-. ]+', '', name).strip()
    m = re.match(r'^(.*?)\s*\((.*)\)\s*$', n)
    return (m.group(1).strip(), m.group(2).strip()) if m else (n, '')
def named(name, **kw):
    l, h = label(name); d = {'label': l}
    if h: d['hint'] = h
    d.update(kw); return d
def imgs(p, rel):
    return [rel + '/' + f for f in entries(p) if os.path.isfile(os.path.join(p, f)) and f.lower().endswith(IMG)]

def section(p, rel, name):
    steps = []
    for d in entries(p):
        if isdir(p, d):
            im = imgs(os.path.join(p, d), rel + '/' + d)
            if im: steps.append({'label': label(d)[0], 'images': im})
    loose = imgs(p, rel)
    if steps:
        if loose: print('Attention : images ignorées (à côté de sous-dossiers) dans', rel)
        return {'label': label(name)[0], 'steps': steps}
    if loose: return {'label': label(name)[0], 'images': loose}
    return None

data = []
if os.path.isdir(ROOT):
    for v in entries(ROOT):
        if not isdir(ROOT, v): continue
        levels = []
        for l in entries(os.path.join(ROOT, v)):
            if not isdir(ROOT, v, l): continue
            secs = []
            for s in entries(os.path.join(ROOT, v, l)):
                if isdir(ROOT, v, l, s):
                    sec = section(os.path.join(ROOT, v, l, s), f'ebooks/{v}/{l}/{s}', s)
                    if sec: secs.append(sec)
            if secs: levels.append(named(l, sections=secs))
        if levels: data.append(named(v, levels=levels))

with open(os.path.join(ROOT, 'config.js'), 'w', encoding='utf-8') as f:
    f.write('window.EBOOKS=' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
n = sum(len(st.get('images', [])) if 'images' in st else sum(len(x['images']) for x in st['steps'])
        for v in data for l in v['levels'] for st in l['sections'])
print(f"config.js écrit : {len(data)} version(s), {n} image(s).")
