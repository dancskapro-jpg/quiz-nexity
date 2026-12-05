"""Classeur des textes à traduire pour les 23 langues de la V19 (interface + pack Classique)."""
import json, re, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
W = '/home/claude/hs-work'
OUT = sys.argv[1]
exec(open(f'{W}/langs23.py', encoding='utf8').read())
V19 = json.load(open(f'{W}/v19/new.json', encoding='utf8'))
en = open(f'{W}/build/lang/en.js', encoding='utf8').read()
EN = json.loads(en[en.index(',') + 1:en.rindex(')')])
src = open(f'{W}/build/index.html', encoding='utf8').read()
FR_ANS = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'^(classique-\d+)\|([^|\n]*;[^|\n]*)\|([^|\n]*)$', src, re.M)}
gl = set()
for g in V19['gloss'].values():
    gl |= set(g['packs']) | set(g['univers'])
ui = [(k, v) for k, v in EN['ui'].items() if k not in gl and not re.fullmatch(r'[\d\s.,:%+\-–/]*', k)]
cl = []
for line in open(f'{W}/tr13/in/cl.txt', encoding='utf8'):
    q = line.rstrip('\n').split('|')
    if q[0] == 'P':
        cl.append(('Classique : question A', q[1], q[2], q[4]))
        cl.append(('Classique : question B', q[1], q[3], q[5]))
    elif q[0] == 'R':
        fa, fb = FR_ANS.get(q[1], ('', ''))
        cl.append(('Classique : réponses A', q[1], fa, q[2]))
        cl.append(('Classique : réponses B', q[1], fb, q[3]))
    elif q[0] == 'T':
        cl.append(('Classique : thème', q[1], q[1], q[2]))
F = 'Arial'
HDR = PatternFill('solid', fgColor='2B2345'); IN = PatternFill('solid', fgColor='FFF7D6')
wb = Workbook(); ws = wb.active; ws.title = "Mode d'emploi"
ws.sheet_view.showGridLines = False; ws.column_dimensions['A'].width = 120
rows = [
    ('HORS SUJET — Textes à traduire pour les 23 nouvelles langues', 16),
    ('Les questions des 23 langues (onglets de la V19) sont déjà dans le jeu. Il manque deux choses, listées ici pour chaque langue :', None),
    (f'• Interface ({len(ui)} textes) : boutons, règles, boutique, modes, rôles… En attendant, le jeu les affiche en anglais.', None),
    (f'• Pack Classique (244 paires, leurs exemples de réponses et 5 thèmes, {len(cl)} lignes) : c’est le pack gratuit. Sans lui, il est indiqué « bientôt dans cette langue » et seuls les packs achetés ou de saison se jouent.', None),
    ('Les noms des packs et des univers sont déjà traduits (repris de la V19).', None),
    ('', None),
    ('Comment remplir', 13),
    ('1. Un onglet par langue, mêmes lignes partout. Remplis uniquement la colonne jaune « Traduction ». Ne change pas les colonnes Partie et Clé : elles servent à remettre chaque texte à sa place.', None),
    ('2. Garde à l’identique les variables entre accolades ({n}, {name}, {round}…) et les balises HTML (<strong>, <br>…).', None),
    ('3. N’utilise pas le caractère « | ». « HORS SUJET » (nom du jeu) ne se traduit pas.', None),
    ('4. Réponses du Classique : exemples séparés par « ; », garde le même nombre d’exemples que dans la colonne Anglais.', None),
    ('5. Comme pour les questions, adapte ce qui est trop français (monnaie, plats, horaires) au pays de la langue.', None),
    ('Une langue à moitié remplie fonctionne : chaque texte traduit remplace l’anglais, le reste reste en anglais.', None),
]
for i, (t, sz) in enumerate(rows, 1):
    c = ws.cell(row=i, column=1, value=t)
    c.font = Font(name=F, size=sz or 10, bold=bool(sz), color='4B2BB5' if sz == 16 else '2B2345')
    c.alignment = Alignment(wrap_text=True, vertical='top')
s = wb.create_sheet('Synthèse')
for j, (h, w) in enumerate([('Langue', 22), ('Onglet', 9), ('Questions (V19)', 16), ('Textes d’interface', 18), ('Lignes Classique', 16), ('Traduites', 12), ('Reste', 10)], 1):
    c = s.cell(row=1, column=j, value=h); c.font = Font(name=F, bold=True, color='FFFFFF', size=10); c.fill = HDR
    s.column_dimensions[get_column_letter(j)].width = w
N = len(ui) + len(cl)
for i, (l, name, _lc, tab) in enumerate(L23, 2):
    vals = [name, tab, len(V19['tabs'][tab]), len(ui), len(cl), f"=COUNTA('{tab}'!E2:E{N + 1})", f'=D{i}+E{i}-F{i}']
    for j, v in enumerate(vals, 1):
        s.cell(row=i, column=j, value=v).font = Font(name=F, size=10)
HEAD = [('Partie', 22), ('Clé', 18), ('Français', 60), ('Anglais (aide)', 60), ('Traduction', 60)]
for l, name, _lc, tab in L23:
    t = wb.create_sheet(tab)
    for j, (h, w) in enumerate(HEAD, 1):
        c = t.cell(row=1, column=j, value=h if h != 'Traduction' else f'Traduction ({name})')
        c.font = Font(name=F, bold=True, color='FFFFFF', size=10); c.fill = HDR
        t.column_dimensions[get_column_letter(j)].width = w
    t.freeze_panes = 'C2'
    r = 2
    for n, (k, v) in enumerate(ui, 1):
        for j, val in enumerate(['Interface', f'UI-{n:04d}', k, v], 1):
            t.cell(row=r, column=j, value=val)
        t.cell(row=r, column=5).fill = IN
        r += 1
    for part, key, fr, e in cl:
        for j, val in enumerate([part, key, fr, e], 1):
            t.cell(row=r, column=j, value=val)
        t.cell(row=r, column=5).fill = IN
        r += 1
    t.auto_filter.ref = f'A1:E{r - 1}'
    if l in RTL:
        t.sheet_view.rightToLeft = False
wb.save(OUT)
json.dump({'ui': ui, 'cl': cl}, open(f'{W}/v19/missing_keys.json', 'w', encoding='utf8'), ensure_ascii=False)
print('interface', len(ui), 'classique', len(cl), 'lignes par langue', N)
