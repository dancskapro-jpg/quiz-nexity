import re, json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
W = '/home/claude/hs-work'
exec(open(f'{W}/langs23.py', encoding='utf8').read())
s = open(f'{W}/build/index.html', encoding='utf8').read()
d = re.sub(r'\\x([0-9A-Fa-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
d = re.sub(r'\\u([0-9A-Fa-f]{4})', lambda m: chr(int(m.group(1), 16)), d)
blk = d[d.index('var Ua={classique:`') + len('var Ua={classique:`'):]
blk = blk[:blk.index('`')]
keep = set(re.findall(r'"(classique-\d+)"', d[d.index('HS_KEEP=new Set(['):d.index('])', d.index('HS_KEEP=new Set(['))]))
TYPE = dict(re.findall(r'(\w+):r\("([^"]+)"\)', d[d.rindex('{', 0, d.index('film:r("Film / série")')):d.index('reponse:r("Réponse")})') + 30]))
META = {}; theme = None
for line in blk.split('\n'):
    line = line.strip()
    if not line: continue
    if line.startswith('#'):
        theme = line[1:].strip(); continue
    q = line.split('|')
    META[q[3].replace("’", "'")] = (q[0].replace('*', ''), theme)
FR = []; EN = {}; RA = {}
for line in open(f'{W}/tr13/in/cl.txt', encoding='utf8'):
    q = line.rstrip('\n').split('|')
    if q[0] == 'P':
        ty, th = META.get(q[2].replace("’", "'"), ('', ''))
        FR.append([q[1], ty, q[2], q[3], th]); EN[q[1]] = (q[4], q[5])
    if q[0] == 'R': RA[q[1]] = (q[2], q[3])
FRA = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'^(classique-\d+)\|([^|\n]*;[^|\n]*)\|([^|\n]*)$', s, re.M)}
THEMES = {}
for line in open(f'{W}/tr13/in/cl.txt', encoding='utf8'):
    q = line.rstrip('\n').split('|')
    if q[0] == 'T': THEMES[q[1]] = q[2]
print(len(FR), len(EN), len(RA), len(FRA), THEMES)
F = 'Arial'; HDR = PatternFill('solid', fgColor='2B2345'); IN = PatternFill('solid', fgColor='FFF7D6')
H = ['ID', 'Pack', 'Type de réponse', 'Question A (majorité)', 'Question B (intrus)', 'Univers', 'Disponibilité', 'Pack parent', 'Adaptation culturelle', 'Exemples de réponses A', 'Exemples de réponses B', 'Thème']
WID = [14, 12, 16, 60, 60, 12, 12, 12, 24, 40, 40, 14]
def head(ws, h=H):
    for j, x in enumerate(h, 1):
        c = ws.cell(row=1, column=j, value=x); c.font = Font(name=F, bold=True, color='FFFFFF', size=10); c.fill = HDR
        ws.column_dimensions[get_column_letter(j)].width = WID[j - 1]
    ws.freeze_panes = 'B2'
wb = Workbook(); ws = wb.active; ws.title = "Mode d'emploi"; ws.column_dimensions['A'].width = 120; ws.sheet_view.showGridLines = False
txt = [('HORS SUJET — Pack Classique à traduire', 16),
 (f'Le pack Classique est le pack gratuit du jeu : {len(FR)} paires de questions. Il existe en français et dans les 19 premières langues, mais pas encore dans les 23 langues ajoutées avec la V19.', None),
 ('Onglet « Banque complète » : les questions en français, mêmes colonnes que la V19, plus les exemples de réponses (séparés par « ; ») et le thème.', None),
 ('Onglet « EN » : la version anglaise déjà dans le jeu, pour t’aider.', None),
 ('Un onglet par nouvelle langue (CA, RO, CS…) : l’ID est déjà rempli. Remplis les cases jaunes : Question A, Question B, et si possible les exemples de réponses (même nombre d’exemples, séparés par « ; »).', None),
 ('Garde les ID tels quels et n’utilise pas le caractère « | ». Comme dans la V19, adapte ce qui est trop français (heures, monnaie, plats) et note-le dans « Adaptation culturelle ».', None),
 ('Renvoie-moi le fichier rempli (même partiellement) : chaque langue remplie passe dans le jeu, et le pack Classique y devient jouable.', None)]
for i, (t, sz) in enumerate(txt, 1):
    c = ws.cell(row=i, column=1, value=t); c.font = Font(name=F, size=sz or 10, bold=bool(sz), color='4B2BB5' if sz else '2B2345'); c.alignment = Alignment(wrap_text=True, vertical='top')
def tl(k): return TYPE.get(k, k)
b = wb.create_sheet('Banque complète'); head(b)
for i, (rid, ty, qa, qb, th) in enumerate(FR, 2):
    fa, fb = FRA.get(rid, ('', ''))
    for j, v in enumerate([rid, 'Classique', tl(ty), qa, qb, 'Classique', 'Disponible', None, None, fa, fb, th], 1):
        b.cell(row=i, column=j, value=v)
e = wb.create_sheet('EN'); head(e)
for i, (rid, ty, qa, qb, th) in enumerate(FR, 2):
    ea, eb = EN[rid]; ra, rb = RA.get(rid, ('', ''))
    for j, v in enumerate([rid, 'Classic', ty, ea, eb, 'Classic', 'Disponible', None, None, ra, rb, THEMES.get(th, th)], 1):
        e.cell(row=i, column=j, value=v)
for l, name, _lc, tab in L23:
    t = wb.create_sheet(tab); head(t)
    t.cell(row=1, column=4).value = f'Question A (majorité) — {name}'
    t.cell(row=1, column=5).value = f'Question B (intrus) — {name}'
    for i, (rid, ty, qa, qb, th) in enumerate(FR, 2):
        t.cell(row=i, column=1, value=rid); t.cell(row=i, column=2, value='Classique'); t.cell(row=i, column=12, value=th)
        for j in (4, 5, 10, 11): t.cell(row=i, column=j).fill = IN
wb.save(sys.argv[1])
