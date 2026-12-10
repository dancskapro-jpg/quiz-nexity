"""Vérifie tr23/out/<groupe>_cNN.txt : blocs '@xx' puis lignes 'n|texte'. Usage : python3 check.py [fichier...]"""
import re, sys, json, glob
SRC = json.load(open('/home/claude/hs-work/tr23/src.json', encoding='utf8'))
VAR = re.compile(r'\{[a-zA-Z_]+\}|<[^>]+>')
def parse(path):
    out = {}; cur = None
    for line in open(path, encoding='utf8'):
        line = line.rstrip('\n')
        if not line.strip(): continue
        if line.startswith('@'):
            cur = line[1:].strip(); out.setdefault(cur, {}); continue
        n, _, t = line.partition('|')
        out[cur][int(n)] = t.strip()
    return out
def load_all():
    R = {}
    for f in sorted(glob.glob('/home/claude/hs-work/tr23/out/*.txt')):
        for l, d in parse(f).items():
            R.setdefault(l, {}).update(d)
    for d in R.values():  # espaces de bord du texte source (ex. « et ») conservés
        for n, t in d.items():
            src = SRC[n - 1][0]
            if src[:1] == ' ' and t[:1] != ' ': t = ' ' + t
            if src[-1:] == ' ' and t[-1:] != ' ': t = t + ' '
            d[n] = t
    return R
if __name__ == '__main__':
    files = sys.argv[1:]
    bad = 0
    for f in files:
        m = re.search(r'c(\d+)', f); c = int(m.group(1)); lo, hi = (c - 1) * 100 + 1, min(c * 100, len(SRC))
        for l, d in parse(f).items():
            miss = [n for n in range(lo, hi + 1) if n not in d]
            if miss: print(f, l, 'manque', miss[:10]); bad += 1
            for n, t in d.items():
                fr, en = SRC[n - 1]
                if sorted(VAR.findall(fr)) != sorted(VAR.findall(t)) and sorted(VAR.findall(en)) != sorted(VAR.findall(t)):
                    print(f, l, n, 'variables', VAR.findall(en), '→', t[:80]); bad += 1
                if not t: print(f, l, n, 'vide'); bad += 1
    R = load_all()
    print('OK' if not bad else f'{bad} problèmes', '| couverture', {l: len(d) for l, d in R.items()})
