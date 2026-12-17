"""Construit la V6.5 de HORS SUJET à partir du build V6.4 (v64/) :
- ne garde que les paires choisies par Dan (final_fr.json), avec ses corrections FR et 5 nouvelles paires ;
- traductions revues (out/<lang>.<n>.txt si présent, sinon traduction actuelle) ;
- sélecteur de langue en haut à droite de l'accueil ;
- icône « changer de question » en jeu.
Usage : python3 patch.py <dossier de sortie>
"""
import glob, json, os, re, subprocess, sys

W = '/home/claude/hs-work'
OUT = sys.argv[1]
LANGS = ['en', 'es', 'it', 'de', 'pt', 'nl']
fr = json.load(open(f'{W}/final_fr.json', encoding='utf8'))
# Banque V14 (28/11/2026) : remplace toutes les paires, sauf le pack gratuit Classique
fr = [o for o in fr if o['pack'] == 'classique']
keep = [o['id'] for o in fr if o['status'] != 'new']
fr_over = {o['id']: [o['a'], o['b']] for o in fr if o['status'] == 'edited'}
NEW_THEME = {'bouffe-681': 'plats', 'boulot-613': 'vie étudiante', 'boulot-614': 'vie de bureau',
             'boulot-615': 'travail et études', 'soiree-593': 'célébrités'}
new = [dict(id=o['id'], a=o['a'], b=o['b'], pack=o['pack'], difficulty=2, theme=NEW_THEME[o['id']],
            answerType=o['type'], mirror=False, tags=[o['type'], NEW_THEME[o['id']]], compat=4)
       for o in fr if o['status'] == 'new']

# Banque du 12/11/2026 : les 9 000 nouvelles paires (les anciennes sont déjà dans fr)
TYPE_MAP = [
    (('joueur présent', 'joueur', 'sportif', 'artiste', 'personnage', 'célébrité', 'pilote'), 'personne'),
    (('film', 'série', 'anime', 'manga', 'dessin animé'), 'film'),
    (('marque',), 'marque'),
    (('métier',), 'metier'),
    (('couleur',), 'couleur'),
    (('application',), 'application'),
    (('animal',), 'animal'),
    (('pays',), 'pays'),
    (('montant', 'budget', 'euros', 'prix'), 'prix'),
    (('minutes',), 'minutes'),
    (('jours', 'heure', 'heures', 'durée'), 'heures'),
    (('fréquence', 'nombre'), 'nombre'),
    (('moment', 'mois'), 'moment'),
    (('personne', 'surnom'), 'personne'),
    (('ville',), 'ville'),
    (('mot / objet / lieu', 'mot / adjectif', 'réplique', 'réaction', 'conseil', 'excuse', 'phrase', 'question',
      'compliment', 'message', 'secret', 'vérité', 'mot'), 'expression'),
    (('lieu', 'enseigne', 'site', 'pièce'), 'lieu'),
    (('plat', 'boisson'), 'aliment'),
    (('chanson', 'danse'), 'musique'),
    (('vêtement', 'accessoire'), 'vetement'),
    (('objet', 'outil', 'cadeau', 'photo', 'emoji'), 'objet'),
    (('activité',), 'activite'),
]


def map_type(t):
    t = (t or '').strip().lower()
    for keys, v in TYPE_MAP:
        words = set(re.findall(r'\w+', t))
        if any(k == t or (' ' in k and k in t) or k in words for k in keys):
            return v
    return 'reponse'


V14 = json.load(open(f'{W}/v14/fr_fixed.json', encoding='utf8'))
V14_TABS = json.load(open(f'{W}/v14/v14.json', encoding='utf8'))
N2I = json.load(open(f'{W}/v14/name2id.json', encoding='utf8'))
BANK = {}
for rid, pk, ty, a, b in V14['rows']:
    BANK.setdefault(pk, []).append([rid, map_type(ty), a.strip(), b.strip()])
bank_new = V14['rows']
V14_PACK = {r[0]: r[1] for r in V14['rows']}
NEW_PACKS = json.load(open(f'{W}/new_packs.json', encoding='utf8'))
MERGE = json.load(open(f'{W}/merge.json', encoding='utf8'))
final_pack = lambda pk: MERGE['map'].get(pk, pk)
# Nouveaux thèmes (sans questions pour l'instant) et sous-thèmes
THEMES = json.load(open(f'{W}/themes.json', encoding='utf8'))
ONLINE_TR = json.load(open(f'{W}/online_tr.json', encoding='utf8')) if os.path.exists(f'{W}/online_tr.json') else {}
MERGE['order'] = THEMES['order']
MERGE['map'] = {}  # les packs de la V14 sont déjà les packs du jeu
MERGE['cats'].update({o['id']: o['cat'] for o in THEMES['packs']})
# Relecture : paires retirées et paires « adultes » (seulement les parties qui passent rev-check)
REMOVED, ADULT, REMOVED_WHY = set(), set(), {}
for _n in range(1, 18):
    _f = f'{W}/rev/out/{_n}.txt'
    if not os.path.exists(_f) or subprocess.run(['node', f'{W}/rev-check.mjs', str(_n)], capture_output=True).returncode:
        continue
    for _line in open(_f, encoding='utf8'):
        _p = [x.strip() for x in _line.rstrip('\n').split('|')]
        if len(_p) == 4:
            if _p[1] == 'R':
                REMOVED.add(_p[0]); REMOVED_WHY[_p[0]] = _p[3]
            if _p[2] == 'A':
                ADULT.add(_p[0])
print('relecture : retirées', len(REMOVED), 'adultes', len(ADULT))
# Les paires retirées ne sont plus du tout embarquées (page plus légère)
for _pk in BANK:
    BANK[_pk] = [r for r in BANK[_pk] if r[0] not in REMOVED]
ADULT = {i for i in ADULT if i not in REMOVED} | set(V14['adult'])
# Classique : on garde aussi ses 16 paires de la banque du 12/11 (244 paires en tout)
OLD_CLASSIQUE = [r for r in json.load(open(f'{W}/banque.json', encoding='utf8')) if r[5] == 'Création nouvelle' and r[0].startswith('classique-') and r[0] not in REMOVED]
BANK['classique'] = [[r[0], map_type(r[4]), r[2].strip(), r[3].strip()] for r in OLD_CLASSIQUE]
OLD_CLASSIQUE_IDS = {r[0] for r in OLD_CLASSIQUE}
# v10.6 : audit éditorial — 160 paires remplacées (même id, même pack ; type mis à jour)
AUDIT = {r['id']: r for r in json.load(open(f'{W}/audit160/fr.json', encoding='utf8'))}
_seen = set()
for _pk, _rows in BANK.items():
    for _r in _rows:
        if _r[0] in AUDIT:
            _o = AUDIT[_r[0]]
            assert _o['pack'] == _pk, (_r[0], _pk)
            _r[1], _r[2], _r[3] = _o['type'], _o['a'], _o['b']
            _seen.add(_r[0])
assert len(_seen) == len(AUDIT) == 160, ('audit', len(_seen))
print('audit : 160 paires remplacées en FR')
# … et leurs traductions (audit160/out/{langue}.txt : n|A|B, n = rang dans audit160/src.txt)
_AUD_IDS = [ln.split('|')[1] for ln in open(f'{W}/audit160/src.txt', encoding='utf8').read().splitlines()]
AUDIT_TR = {}
for _f in glob.glob(f'{W}/audit160/out/*.txt'):
    _l = os.path.basename(_f)[:-4]
    AUDIT_TR[_l] = {}
    for _ln in open(_f, encoding='utf8').read().splitlines():
        _n, _a, _b = _ln.split('|')
        AUDIT_TR[_l][_AUD_IDS[int(_n) - 1]] = (_a.strip(), _b.strip())
    assert len(AUDIT_TR[_l]) == 160, _l

# v10.6 : textes des nouvelles fonctionnalités (feat106/out/{langue}.txt : n|texte, n = rang dans feat106/todo.txt)
_FEAT_SRC = [ln.split('|', 1)[1] for ln in open(f'{W}/feat106/todo.txt', encoding='utf8').read().splitlines()]
V11_TR = json.load(open(f'{W}/v11_tr.json', encoding='utf8'))
FEAT_TR = {}
for _f in glob.glob(f'{W}/feat106/out/*.txt'):
    _l = os.path.basename(_f)[:-4]
    FEAT_TR[_l] = {}
    for _ln in open(_f, encoding='utf8').read().strip().splitlines():
        _n, _x = _ln.split('|', 1)
        FEAT_TR[_l][_FEAT_SRC[int(_n) - 1]] = _x.strip()
def apply_feat(l, ui):
    for k, v in FEAT_TR.get(l, {}).items():
        ui[k] = v
    for k, v in V11_TR.items():
        if l in v:
            ui[k] = v[l]
AUDIT_DONE = {}
def apply_audit(l, packs):
    """Remplace dans packs (pack -> ['id|A|B']) les 160 paires auditées par leur nouvelle traduction.
    Une paire absente n'est ajoutée que si son pack existe déjà dans la langue (pas de pack créé)."""
    T = AUDIT_TR[l]
    done = set()
    for pk, rows in packs.items():
        for k, row in enumerate(rows):
            i = row.split('|', 1)[0]
            if i in T:
                rows[k] = f'{i}|{T[i][0]}|{T[i][1]}'
                done.add(i)
    for i, (a, b) in T.items():
        if i not in done and AUDIT[i]['pack'] in packs:
            packs[AUDIT[i]['pack']].append(f'{i}|{a}|{b}')
            done.add(i)
    AUDIT_DONE[l] = done
    return packs

src = open(f'{W}/v64/index.html', encoding='utf8').read()


def sub(old, new_, count=1):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit(f'ancre trouvée {n} fois (attendu {count}) : {old[:90]!r}')
    src = src.replace(old, new_)


# 1. Données : liste blanche + corrections + nouvelles paires, packs vides retirés
data = ('var HS_KEEP=new Set(' + json.dumps(keep, ensure_ascii=False) + '),HS_FR=' + json.dumps(fr_over, ensure_ascii=False)
        + ',HS_NEW=' + json.dumps(new, ensure_ascii=False)
        + ',HS_BANK={' + ',\n'.join(json.dumps(k) + ':' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in BANK.items()) + '}'
        + ',HS_PACKS=' + json.dumps([{k: o[k] for k in ('id', 'accent', 'title', 'description')} for o in NEW_PACKS if o['id'] in MERGE['order']] + [{k: o[k] for k in ('id', 'accent', 'title', 'description')} for o in THEMES['packs']], ensure_ascii=False, separators=(',', ':'))
        + ',HS_XP=new Set(' + json.dumps([o['id'] for o in THEMES['packs']], separators=(',', ':')) + ')'
        + ',HS_PARENT=' + json.dumps({o['id']: o['parent'] for o in THEMES['packs'] if o['parent']}, separators=(',', ':'))
        + ',HS_LOTACC=' + json.dumps(THEMES['lot_accent'], separators=(',', ':'))
        + ',HS_COLL=' + json.dumps([{'id': c['id'], 'cat': c['cat'], 'title': c['title'], 'packs': c['packs']} for c in THEMES['collections']], ensure_ascii=False, separators=(',', ':'))
        + ',HS_OPEN={},HS_LANG_URL=null'
        + ',HS_MERGE=' + json.dumps(MERGE['map'], separators=(',', ':'))
        + ',HS_ORDER=' + json.dumps(MERGE['order'], separators=(',', ':'))
        + ',HS_ESS=' + json.dumps(MERGE['essentiels'], separators=(',', ':'))
        + ',HS_RENAME=' + json.dumps({k: v['fr'] for k, v in MERGE['titles'].items()}, ensure_ascii=False, separators=(',', ':'))
        + ',HS_CAT=' + json.dumps(MERGE['cats'], separators=(',', ':'))
        + ',HS_LOTS=' + json.dumps([{'id': o['id'], 'cat': o['cat'], 'price': o['price'], 'title': o['fr'][0], 'description': o['fr'][1]} for o in MERGE['lots']], ensure_ascii=False, separators=(',', ':'))
        + ',HS_REMOVED=new Set(' + json.dumps(sorted(i for i in REMOVED if i in set(keep)), separators=(',', ':')) + ')'
        + ',HS_ADULT=new Set(' + json.dumps(sorted(ADULT), separators=(',', ':')) + ');')
sub('"use strict";(()=>{', '"use strict";(()=>{' + data)
LIBS = '/tmp/claude-0/-home-claude/dc4dd740-f8ae-5fd2-a05b-bf1a959759fb/scratchpad/libs/node_modules'
_peer = open(f'{LIBS}/peerjs/dist/peerjs.min.js', encoding='utf8').read().replace('//# sourceMappingURL=peerjs.min.js.map', '')
_qr = open(f'{LIBS}/qrcode-generator/qrcode.js', encoding='utf8').read()
assert '</script' not in _peer + _qr
sub('</noscript>', '</noscript><script>' + _peer + '</script><script>' + _qr + '</script>')
sub('return u?{...e,answersA:u[0],answersB:u[1]}:e});function nu(',
    'return u?{...e,answersA:u[0],answersB:u[1]}:e}).filter(e=>HS_KEEP.has(e.id)).map(e=>{let o=HS_FR[e.id];return o?{...e,a:Ga(o[0]),b:Ga(o[1])}:e}).concat(HS_NEW.map(e=>({...e,a:Ga(e.a),b:Ga(e.b)}))).concat(hsBank()).filter(e=>!HS_REMOVED.has(e.id)).map(hsRemap);hsAddPacks();hsPrune();function nu(')
# Moins de 18 ans : packs adultes et questions adultes masqués
sub('function Lu(e){return e==="perso"?wn():Ke(e)?nu().filter(u=>u.pack===e):[]}function Dn(e){return e==="perso"?wn().length:nu().filter(u=>u.pack===e).length}',
    'function Lu(e){return e==="perso"?wn():Ke(e)&&!hsBlocked(e)?nu().filter(u=>(u.pack===e||HS_PARENT[u.pack]===e)&&hsOkPair(u)):[]}function Dn(e){return e==="perso"?wn().length:nu().filter(u=>(u.pack===e||HS_PARENT[u.pack]===e)&&hsOkPair(u)).length}')
sub('function ye(e){return mi(Q.data.entitlements,e,Va())}', 'function ye(e){return mi(Q.data.entitlements,e,Va())||!!HS_PARENT[e]&&mi(Q.data.entitlements,HS_PARENT[e],Va())}')
sub('<h2 class="h-sec">${t("Collections saisonni\\xE8res")}</h2>', '<h2 class="h-sec hs-anchor" id="hs-sec-saisons">${t("Collections saisonni\\xE8res")}</h2>')
sub('function Jr(e){let u=pa([...nu(),...wn()],{packs:e.packs,unlocked:n=>ye(n)&&Ke(n),',
    'function Jr(e){let u=pa([...nu().filter(hsOkPair),...wn()],{packs:hsExpand(e.packs),unlocked:n=>ye(n)&&Ke(n)&&!hsBlocked(n),')
sub('o=b=>{let f=ye(b.id),h=Ke(b.id),C=Lu(b.id).length', 'o=b=>{let f=ye(b.id),h=Ke(b.id)&&!hsBlocked(b.id)&&!hsSoon(b.id),C=Lu(b.id).length')
sub('t("Bient\\xF4t dans cette langue"):t("Verrouill\\xE9")', '(hsBlocked(b.id)?t("R\\xE9serv\\xE9 aux adultes"):t("Bient\\xF4t dans cette langue")):t("Verrouill\\xE9")')
sub('d=b=>ye(b)&&Ke(b),l=s.filter', 'd=b=>ye(b)&&Ke(b)&&!hsBlocked(b)&&!hsSoon(b),l=s.filter')
sub('<div class="pack-grid">${s.filter(b=>d(b.id)).map(o).join("")}</div>', '${hsPickAll(s,o,e.packs,d)}')
sub('l=s.filter(b=>!d(b.id))', 'l=s.filter(b=>!d(b.id)&&!hsPickShown(b))')
sub('<div class="pack-grid">${h.map(o).join("")}</div>', '${b==="saisons"||b==="perso"?`<div class="pack-grid">${h.map(o).join("")}</div>`:hsPickGroups(h,o,[],!0)}')
# thèmes sans questions : « Questions bientôt », sous-thème annoncé par son parent
sub('${f&&!h?"soon":""}', '${(f||hsSoon(b.id))&&!h?"soon":""}')
sub('<span class="pack-sub">${f?', '<span class="pack-sub">${hsSoon(b.id)?t("Questions bient\\xF4t"):f?')
sub('A(f?"clock":"lock")', 'A(f||hsSoon(b.id)?"clock":"lock")')
sub('${Ge(b.id,b.accent)}<span class="pack-title">', '${Ge(b.id,b.accent)}${hsKicker(b.id)}<span class="pack-title">')
sub('m?t("{n} de plus",{n:l.length}):t("{n} \\xE0 d\\xE9bloquer",{n:l.length})', '(L=>L?m?t("{n} de plus",{n:L}):t("{n} \\xE0 d\\xE9bloquer",{n:L}):t("Th\\xE8mes \\xE0 venir"))(l.filter(b=>!hsSoon(b.id)).length)')
sub('pack:b=>{let f=b.dataset.arg;if(!ye(f)){', 'pack:b=>{let f=b.dataset.arg;if(hsSoon(f)){P(t("Les questions de ce th\\xE8me arrivent bient\\xF4t."));return}if(!ye(f)){')
# boutique : visuels des lots, nombre de paires des lots
sub('${l?Ge(l.id,l.accent,"shop-art"):', '${l?Ge(l.id,l.accent,"shop-art"):HS_LOTACC[a]?Ge(a,HS_LOTACC[a],"shop-art"):')
sub('m=d&&d!=="perso"?Dn(d):null', 'm=d&&d!=="perso"?Dn(d):HS_LOTACC[a]&&i?i.grants.reduce((S,g)=>S+(g.startsWith("pack:")?Dn(g.slice(5)):0),0):null')
# compteurs de packs (réglages, à propos) sans les thèmes vides
_i = src.find('let n=Se.filter(s=>Ke(s.id)).length;')
_j = src.find('{done:n,total:Se.length})', _i) + len('{done:n,total:Se.length})')
_old = src[_i:_j]
sub(_old, _old.replace('let n=Se.filter(s=>Ke(s.id)).length;', 'let S=Se.filter(s=>!hsSoon(s.id)),n=S.filter(s=>Ke(s.id)).length;').replace('Se.length', 'S.length'))
sub('pairs:nu().length,packs:Se.length', 'pairs:nu().length,packs:Se.filter(x=>!hsSoon(x.id)).length')
sub('<p class="muted small">${t("Touchez un pack pour le cocher. Les questions sont tir\\xE9es dans les packs coch\\xE9s.")}</p>',
    '${hsAgeToggle()}<p class="muted small">${t("Touchez un pack pour le cocher. Les questions sont tir\\xE9es dans les packs coch\\xE9s.")}</p>')
# Catégories par public dans le choix des packs et dans la boutique
sub('[["essentiels",r("Essentiels")],["thematiques",r("Th\\xE9matiques")],["saisons",r("Collections saisonni\\xE8res")],["perso",r("Personnel")]]',
    '[["famille",r("En famille")],["potes",r("Entre potes")],["adultes",r("Adultes (18+)")],["saisons",r("Collections saisonni\\xE8res")],["perso",r("Personnel")]]')
sub('<h2 class="h-sec">${t("Packs essentiels")}</h2>\n      <div class="shop-list">${Se.filter(a=>{var i;return!a.free&&((i=a.category)!=null?i:"essentiels")==="essentiels"}).map(a=>n(a.productId)).join("")}</div>\n      <h2 class="h-sec">${t("Packs th\\xE9matiques")}</h2>\n      <div class="shop-list">${Se.filter(a=>a.category==="thematiques").map(a=>n(a.productId)).join("")}</div>',
    '${hsShop(n)}')
# Visuels des nouveaux packs
sub('return s+((o=i[e])!=null?o:i.classique)+"</svg>"}', 'return s+((o=hsArt(e,u,a))!=null?o:(o=i[e])!=null?o:i.classique)+"</svg>"}')
# Nouveau type de réponse générique (« une réponse courte »)
sub('moment:r("Moment")});var Ua=', 'moment:r("Moment"),reponse:r("R\\xE9ponse")});var Ua=')
# Hors français : une paire pas encore traduite est retirée (au lieu d'être montrée en français)
sub('if(s&&s.length===e.length)return s;', 'if(s&&s.__n===e.length)return s;')
sub('if(!l)return d;let m=i.get(d.id)', 'if(!l)return d.pack==="perso"?d:null;let m=i.get(d.id)')
sub('{}}});return bn.set(u,o),o}', '{}}}).filter(Boolean);o.__n=e.length;return bn.set(u,o),o}')

# 2. Icône « changer de question » à gauche de la barre du jeu (à la place de l'espace vide)
sub(""":'<span class="icon-spacer"></span>'}
    <div class="topbar-mid">""", """:hsLeft(e)}
    <div class="topbar-mid">""")

# 3. Sélecteur de langue en haut à droite de l'accueil
sub("""<main class="page home-page">""", """<main class="page home-page">${hsLangPill()}${hsMBanner()}""")

helpers = r'''
function hsBank(){let out=[];for(let[pk,rows]of Object.entries(HS_BANK))for(let[id,ty,a,b]of rows){let m=pk==="miroir";out.push({id,a:Ga(a),b:Ga(b),pack:pk,difficulty:m?3:2,theme:pk,answerType:ty,mirror:m,tags:[ty,pk,...m?["miroir"]:[]],compat:4})}return out}
function hsMinors(){return!!(Q.data.settings&&Q.data.settings.hsMinors)}
function hsBlocked(pk){return hsMinors()&&HS_CAT[pk]==="adultes"}
function hsOkPair(p){return!hsMinors()||!(HS_ADULT.has(p.id)||HS_CAT[p.pack]==="adultes")}
function hsAgeToggle(){let m=hsMinors();return`<div class="hs-age"><span class="hs-age-q">${t("Des moins de 18 ans jouent ?")}</span><span class="hs-seg" role="group"><button class="${m?"on":""}" data-hs="minors" data-arg="1" aria-pressed="${m}">${t("Oui")}</button><button class="${m?"":"on"}" data-hs="minors" data-arg="0" aria-pressed="${!m}">${t("Non")}</button></span><span class="muted small hs-age-hint">${m?t("Packs et questions pour adultes masqu\xE9s."):t("Toutes les questions sont disponibles.")}</span></div>`}
function hsPx(s){let m=String(s||"").replace(/\s/g,"").match(/(\d+)(?:[.,](\d+))?/);return m?parseFloat(m[1]+"."+(m[2]||"0")):0}
function hsMoney(x){return x.toFixed(2).replace(".",",")+"\xA0€"}
function hsOwned(pid){return _u(Q.data.entitlements,pid)}
function hsBuyBtn(pid,price,cls){return hsOwned(pid)?`<span class="owned-tag">${A("check")} ${t("D\xE9bloqu\xE9")}</span>`:`<button class="btn primary sm ${cls||""}" data-act="buy" data-arg="${pid}" data-guard data-sfx="tap" aria-label="${c(t("D\xE9bloquer"))} \xB7 ${c(price)}">${c(price)}</button>`}
function hsTile(a,mini){let i=su.find(x=>x.id===a.productId);if(!i)return"";let o=ye(a.id);return`<article class="hs-tile ${mini?"mini":""} ${o?"owned":""}">${Ge(a.id,a.accent,"shop-art")}<h3>${c(a.title)}</h3><span class="hs-meta">${g(Dn(a.id),"{n} paire","{n} paires")}</span>${o&&!hsOwned(a.productId)?`<span class="owned-tag">${A("check")} ${t("D\xE9bloqu\xE9")}</span>`:hsBuyBtn(a.productId,i.referencePrice,"hs-price")}</article>`}
function hsGroup(a,kids){let i=su.find(x=>x.id===a.productId),o=ye(a.id);return`<section class="hs-group" style="--acc:${a.accent}"><div class="hs-group-head ${o?"owned":""}">${Ge(a.id,a.accent,"shop-art")}<div class="hs-group-body"><h3>${c(a.title)}</h3><p class="muted small">${c(a.description)}</p><span class="hs-meta">${g(Dn(a.id),"{n} paire","{n} paires")}</span></div>${i?hsBuyBtn(a.productId,i.referencePrice):""}</div><p class="hs-group-cap">${c(t("Inclus avec le pack {p}",{p:a.title}))}</p><div class="hs-grid three">${kids.map(k=>hsTile(k,!0)).join("")}</div></section>`}
function hsColl(C,items,inner){let key="shop:"+C.id,open=HS_OPEN[key]===!0,kids=Se.filter(x=>items.some(a=>HS_PARENT[x.id]===a.id)),n=items.length+kids.length,pairs=items.reduce((S,a)=>S+Dn(a.id),0),acc=(items[0]||{}).accent||"#7548EF",B=hsCollOffer(C),pill=B?B.all?`<span class="hs-cpill owned">${A("check")}<span>${t("D\xE9bloqu\xE9")}</span></span>`:`<span class="hs-cpill"><small>${t("La collection")}</small><b>${c(B.price)}</b>${B.pct>0?`<em>−${B.pct}\xA0%</em>`:""}</span>`:"";return`<details class="hs-coll hs-collf ${B?"has-b":""}" id="hs-coll-${C.id}" data-coll="${key}" style="--acc:${acc}" ${open?"open":""}><summary><span class="hs-coll-arts">${items.slice(0,3).map(a=>Ge(a.id,a.accent,"hs-coll-art")).join("")}</span><span class="hs-coll-txt"><span class="hs-coll-title">${c(t(C.title))}</span><span class="hs-meta">${g(n,"{n} pack","{n} packs")} \xB7 ${g(pairs,"{n} paire","{n} paires")}</span>${pill}</span><svg class="hs-coll-chev" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></summary><div class="hs-coll-body">${B?`<div class="hs-cframe ${B.all?"owned":""}">${hsCollBuy(C)}<p class="hs-cframe-h"><span>${B.all?t("Inclus dans ta collection"):t("Inclus dans la collection, ou \xE0 l’unit\xE9")}</span></p>${inner}</div>`:inner}</div></details>`}
function hsCollOffer(C){let i=typeof su!="undefined"&&su.find(x=>x.id==="coll:"+C.id);if(!i)return null;let ps=i.grants.map(g2=>g2.slice(5)),full=ps.reduce((S,id)=>S+hsPx((su.find(x=>x.id==="pack:"+id)||{}).referencePrice),0);return{i,ps,full,price:i.referencePrice,all:ps.every(id=>ye(id)),pct:full>0?Math.round(100*(1-hsPx(i.referencePrice)/full)):0}}
var HS_NAV_IC={lots:'<rect x="4" y="4" width="16" height="6" rx="2"/><rect x="4" y="14" width="16" height="6" rx="2"/>',famille:'<path d="M4 11l8-7 8 7"/><path d="M6 10v10h12V10"/><path d="M10 20v-5h4v5"/>',potes:'<circle cx="8.5" cy="8" r="3"/><circle cx="16" cy="9" r="2.5"/><path d="M3 20c0-3.3 2.5-6 5.5-6s5.5 2.7 5.5 6"/><path d="M14.5 14.4c.5-.2 1-.4 1.5-.4 2.5 0 4.5 2.4 4.5 5.5"/>',adultes:'<circle cx="12" cy="12" r="9"/><path d="M7.5 9.5v5M10 9.5h1.6a1.2 1.2 0 0 1 0 2.5H10.5a1.2 1.2 0 0 0 0 2.5H12M14.5 12h3M16 10.5v3"/>',saisons:'<path d="M12 3v18M4.2 7.5l15.6 9M4.2 16.5l15.6-9"/><path d="M9.5 4.5L12 7l2.5-2.5M9.5 19.5L12 17l2.5 2.5"/>'};
function hsNavIc(k){return`<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${HS_NAV_IC[k]||""}</svg>`}
function hsCollShort(k){let cs=HS_COLL.filter(C=>C.cat===k&&Se.some(a=>C.packs.includes(a.id)&&!a.free&&!HS_PARENT[a.id]));if(cs.length<2)return"";return`<div class="hs-cshort" role="list">${cs.map(C=>{let items=Se.filter(a=>C.packs.includes(a.id)&&!HS_PARENT[a.id]),B=hsCollOffer(C),acc=(items[0]||{}).accent||"#7548EF";return`<button class="hs-cs" role="listitem" data-hs="jump-coll" data-arg="${C.id}" style="--acc:${acc}"><span class="hs-cs-arts">${items.slice(0,3).map(a=>Ge(a.id,a.accent,"hs-cs-art")).join("")}</span><span class="hs-cs-n">${c(t(C.title))}</span><span class="hs-cs-m">${B?B.all?`${A("check")} ${t("D\xE9bloqu\xE9")}`:`<b>${c(B.price)}</b>${B.pct>0?` <em>−${B.pct}\xA0%</em>`:""}`:g(items.length,"{n} pack","{n} packs")}</span></button>`}).join("")}</div>`}
function hsJumpColl(id){let key="shop:"+id,d=document.getElementById("hs-coll-"+id);HS_OPEN[key]=!0;if(!d)return;d.open=!0;let y=d.getBoundingClientRect().top+window.scrollY-70;window.scrollTo({top:Math.max(0,y),behavior:document.documentElement.classList.contains("reduce-motion")?"auto":"smooth"});d.classList.remove("hs-flash"),void d.offsetWidth,d.classList.add("hs-flash")}
function hsNavSpy(){let nav=document.querySelector(".hs-shop-nav");if(!nav)return;let cur=null;document.querySelectorAll(".hs-anchor").forEach(h=>{h.getBoundingClientRect().top<130&&(cur=h.id)});cur||(cur="hs-sec-lots");nav.querySelectorAll(".hs-chip").forEach(b=>{let on=b.dataset.arg===cur;b.classList.toggle("on",on),b.setAttribute("aria-current",on?"true":"false");on&&b.dataset.spy!==cur&&(b.dataset.spy=cur,b.scrollIntoView({block:"nearest",inline:"center"}))})}
window.addEventListener("scroll",()=>{hsNavSpy.r||(hsNavSpy.r=requestAnimationFrame(()=>{hsNavSpy.r=0,hsNavSpy()}))},{passive:!0});
function hsPickShown(b){return!0}
function hsPickColl(key,title,items,o,packs,d){let on=items.filter(b=>packs.includes(b.id)&&d(b.id)).length,avail=items.filter(b=>d(b.id)).length,open=HS_OPEN[key]!=null?HS_OPEN[key]:on>0,tops=items.filter(b=>!HS_PARENT[b.id]),pairs=tops.reduce((S,b)=>S+Dn(b.id),0);return`<details class="hs-coll hs-pick-coll" data-coll="${key}" ${open?"open":""}><summary><span class="hs-coll-arts">${tops.slice(0,3).map(b=>Ge(b.id,b.accent,"hs-coll-art")).join("")}</span><span class="hs-coll-txt"><span class="hs-coll-title">${c(t(title))}</span><span class="hs-meta">${g(items.length,"{n} pack","{n} packs")} \xB7 ${g(pairs,"{n} paire","{n} paires")}</span></span>${avail?`<span class="hs-pcount ${on?"on":""}">${on}/${avail}</span>`:`<span class="hs-pcount">${A("lock")}</span>`}<svg class="hs-coll-chev" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></summary><div class="pack-grid">${items.map(o).join("")}</div></details>`}
function hsPickAll(s,o,packs,d){let top=s.filter(b=>b.id==="classique"||b.id==="perso"),out=`<div class="pack-grid">${top.map(o).join("")}</div>`;for(let[k,lab]of[["famille",r("En famille")],["potes",r("Entre potes")],["adultes",r("Adultes (18+)")]]){let cs=HS_COLL.filter(C=>C.cat===k).map(C=>[C,s.filter(b=>hsCollOf(b.id)===C.id)]).filter(x=>x[1].length);if(!cs.length)continue;out+=`<p class="pack-section-title hs-pick-sec">${t(lab)}</p>`+cs.map(([C,items])=>hsPickColl("pick:"+C.id,C.title,items,o,packs,d)).join("")}let rest=s.filter(b=>!top.includes(b)&&!hsCollOf(b.id)&&b.category!=="saisons");rest.length&&(out+=`<div class="pack-grid">${rest.map(o).join("")}</div>`);let sea=s.filter(b=>b.category==="saisons");sea.length&&(out+=`<p class="pack-section-title hs-pick-sec">${t("Collections saisonni\xE8res")}</p>`+hsPickColl("pick:saisons",r("Collections saisonni\xE8res"),sea,o,packs,d));return out}
function hsCollOf(id){let p=HS_PARENT[id]||id,C=HS_COLL.find(C=>C.packs.includes(p));return C?C.id:null}
function hsPickGroups(list,o,packs,flat){let sea=flat?[]:list.filter(b=>b.category==="saisons"),loose=list.filter(b=>!hsCollOf(b.id)&&!sea.includes(b)),out=loose.length?`<div class="pack-grid">${loose.map(o).join("")}</div>`:"";for(let C of HS_COLL){let items=list.filter(b=>hsCollOf(b.id)===C.id);if(!items.length)continue;if(flat){out+=`<p class="hs-coll-h">${c(t(C.title))}</p><div class="pack-grid">${items.map(o).join("")}</div>`;continue}let key="pick:"+C.id,on=items.filter(b=>packs.includes(b.id)).length,open=HS_OPEN[key]!=null?HS_OPEN[key]:on>0;out+=`<details class="hs-pcoll" data-coll="${key}" ${open?"open":""}><summary><span class="hs-coll-title">${c(t(C.title))}</span><span class="hs-pcount ${on?"on":""}">${on}/${items.length}</span><svg class="hs-coll-chev" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></summary><div class="pack-grid">${items.map(o).join("")}</div></details>`}if(sea.length){let key="pick:saisons",on=sea.filter(b=>packs.includes(b.id)).length,open=HS_OPEN[key]!=null?HS_OPEN[key]:on>0;out+=`<details class="hs-pcoll" data-coll="${key}" ${open?"open":""}><summary><span class="hs-coll-title">${c(t("Collections saisonni\xE8res"))}</span><span class="hs-pcount ${on?"on":""}">${on}/${sea.length}</span><svg class="hs-coll-chev" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></summary><div class="pack-grid">${sea.map(o).join("")}</div></details>`}return out}
document.addEventListener("toggle",ev=>{let d=ev.target;d&&d.dataset&&d.dataset.coll&&(HS_OPEN[d.dataset.coll]=d.open)},!0);
function hsShop(n){
let cats=[["famille",r("En famille")],["potes",r("Entre potes")],["adultes",r("Adultes (18+)")]];
let lots=hsLots();
let sec=cats.map(([k,lab])=>{let list=Se.filter(a=>a.category===k&&!a.free&&!HS_PARENT[a.id]),out="",body=items=>{let o2="",grid=[],flush=()=>{grid.length&&(o2+=`<div class="hs-grid">${grid.join("")}</div>`),grid=[]};for(let a of items){if(hsSoon(a.id)){grid.push(hsSoonCard(a));continue}let kids=Se.filter(x=>HS_PARENT[x.id]===a.id&&!hsSoon(x.id));if(kids.length){flush();o2+=hsGroup(a,kids)}else grid.push(hsTile(a))}flush();return o2};
for(let C of HS_COLL.filter(C=>C.cat===k)){let items=list.filter(a=>C.packs.includes(a.id));items.length&&(out+=hsColl(C,items,body(items)+(C.id==="formats"?hsUpInColl():"")))}let rest=list.filter(a=>!HS_COLL.some(C=>C.packs.includes(a.id)));rest.length&&(out+=body(rest));
let soonKids=Se.filter(a=>a.category===k&&HS_PARENT[a.id]&&hsSoon(a.id));soonKids.length&&(out+=`<p class="pack-section-title hs-soon-h">${t("Th\xE8mes \xE0 venir")}</p><div class="shop-list">${soonKids.map(hsSoonCard).join("")}</div>`);
return out?`<h2 class="h-sec hs-anchor" id="hs-sec-${k}">${t(lab)}</h2>${out}`:""}).join("");
return`<h2 class="h-sec hs-anchor" id="hs-sec-lots">${t("Lots par public")}</h2><p class="muted small">${t("Tous les packs d’un m\xEAme public, moins cher qu’\xE0 l’unit\xE9.")}</p>${lots}`+sec}
function hsSoon(p){if(!HS_XP.has(p))return!1;let c=hsSoon.c||(hsSoon.c=new Set(Ss.map(x=>x.pack)));return!c.has(p)&&!Object.keys(HS_PARENT).some(k=>HS_PARENT[k]===p&&c.has(k))}
function hsExpand(ps){return[...ps,...Object.keys(HS_PARENT).filter(k=>ps.includes(HS_PARENT[k])&&!ps.includes(k))]}
function hsParent(id){let p=HS_PARENT[id];return p&&Se.find(x=>x.id===p)}
function hsKicker(id){let P=hsParent(id);return P?`<span class="hs-kicker">${c(P.title)}</span>`:""}
function hsIncCard(a){let P=hsParent(a.id),o=ye(a.id);return`<article class="shop-card hs-inc-card ${o?"owned":""}">${Ge(a.id,a.accent,"shop-art")}<div class="shop-body"><h3>${c(a.title)}</h3><p class="muted small">${c(a.description)}</p><span class="shop-meta">${g(Dn(a.id),"{n} paire","{n} paires")}${P?` \xB7 ${c(t("Inclus avec le pack {p}",{p:P.title}))}`:""}</span></div>${o?`<span class="owned-tag">${A("check")} ${t("D\xE9bloqu\xE9")}</span>`:""}</article>`}
function hsSoonCard(a){let P=hsParent(a.id);return`<article class="shop-card hs-soon-card">${Ge(a.id,a.accent,"shop-art")}<div class="shop-body"><h3>${c(a.title)}</h3><p class="muted small">${c(a.description)}</p>${P?`<span class="shop-meta">${c(t("Inclus avec le pack {p}",{p:P.title}))}</span>`:""}</div><span class="hs-soon-tag">${A("clock")} ${t("Bient\xF4t")}</span></article>`}
function hsRemap(e){let m=HS_MERGE[e.pack];return m?{...e,pack:m,theme:e.theme===e.pack?m:e.theme}:e}
function hsHeart(x,y,s){return`M${x} ${y+s*.9} C${x-s*1.4} ${y+s*.1} ${x-s*.9} ${y-s*.9} ${x} ${y-s*.25} C${x+s*.9} ${y-s*.9} ${x+s*1.4} ${y+s*.1} ${x} ${y+s*.9} Z`}
function hsArt(e,u,a){switch(e){
case"argent-shopping":return`<path d="M28 34 L76 34 L80 72 L24 72 Z" fill="#fff"/><path d="M40 36 C40 16 64 16 64 36" stroke="${a}" stroke-width="3.6" fill="none" stroke-linecap="round"/><circle cx="40" cy="38" r="2.6" fill="${a}"/><circle cx="64" cy="38" r="2.6" fill="${a}"/><text x="52" y="61" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="16" fill="${a}">€</text><g stroke="${a}" stroke-width="2"><ellipse cx="98" cy="68" rx="13" ry="4.6" fill="${v.gold}"/><ellipse cx="98" cy="61" rx="13" ry="4.6" fill="${v.gold}"/><ellipse cx="98" cy="54" rx="13" ry="4.6" fill="${v.gold}"/></g><g transform="rotate(-14 98 24)"><rect x="83" y="15" width="30" height="17" rx="3" fill="#fff" stroke="${a}" stroke-width="2"/><circle cx="98" cy="23.5" r="4.2" fill="none" stroke="${a}" stroke-width="2"/></g>`+oe(16,20,4,"#fff")+oe(14,58,3,"#fff",.8)
case"amour-couple":return`<path d="${hsHeart(48,38,22)}" fill="#fff"/><path d="${hsHeart(76,46,18)}" fill="${a}"/><path d="${hsHeart(100,18,7)}" fill="${v.rose}" stroke="#fff" stroke-width="1.6"/>`+oe(20,20,4,"#fff")+oe(104,62,3.5,"#fff",.8)
case"psychologie-personnalite":return`<path d="M38 76 L38 63 C26 57 23 41 29 28 C37 11 65 9 76 23 C80 29 80 35 82 40 L89 49 L82 51 L82 58 C82 62 78 64 72 63 L66 62 L66 76 Z" fill="${a}"/><path d="M54 36 m-2 0 a2 2 0 1 1 4 0 a5 5 0 1 1 -10 0 a8 8 0 1 1 16 0 a11 11 0 1 1 -22 0" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round"/><text x="101" y="32" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="22" fill="#fff">?</text><text x="106" y="64" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="16" fill="${v.gold}">!</text>`+oe(14,18,3.5,"#fff",.8)
case"beaute-apparence":return`<ellipse cx="48" cy="36" rx="20" ry="25" fill="#fff" stroke="${a}" stroke-width="3"/><ellipse cx="48" cy="36" rx="14" ry="19" fill="${v.lilac}" opacity=".45"/><path d="M41 23 Q45 19 50 21" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round"/><rect x="45" y="60" width="6" height="16" rx="3" fill="${a}"/><rect x="84" y="46" width="15" height="26" rx="3" fill="${a}"/><rect x="84" y="42" width="15" height="6" rx="1.5" fill="${v.gold}"/><path d="M86 42 L86 30 Q91 24 97 28 L97 42 Z" fill="${v.rose}" stroke="${a}" stroke-width="2"/>`+oe(18,18,4,"#fff")+oe(104,18,3,"#fff",.8)
case"spicy":return`<path d="M30 30 C46 25 70 33 84 51 C92 61 93 72 86 72 C76 60 54 48 34 44 C25 42 23 32 30 30 Z" fill="#B0102C" stroke="${a}" stroke-width="2.4"/><path d="M31 31 C27 24 29 17 36 14" stroke="${v.mint}" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="31" cy="34" rx="6" ry="4.4" fill="${v.mint}" stroke="${a}" stroke-width="2"/><path d="M38 34 C52 33 66 40 76 50" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/><path d="M100 10 C109 21 111 30 105 38 C101 42 92 42 90 36 C88 30 94 28 94 21 C98 25 99 28 99 31 C103 24 103 17 100 10 Z" fill="${v.gold}" stroke="${a}" stroke-width="2"/><circle cx="99" cy="59" r="13" fill="${a}"/><text x="99" y="62.5" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="9" fill="#fff">18+</text>`+oe(16,62,3.5,"#fff",.8)
case"football":return`<path d="M80 70 H116" stroke="#fff" stroke-width="2" opacity=".5" stroke-linecap="round"/><path d="M86 66 L86 26 L112 26 L112 66" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M92 26 V66 M99 26 V66 M106 26 V66 M86 36 H112 M86 46 H112 M86 56 H112" stroke="#fff" stroke-width="1.2" opacity=".55"/><circle cx="48" cy="42" r="24" fill="#fff" stroke="${a}" stroke-width="3"/><path d="M48 32 L57 38.5 L53.5 49 L42.5 49 L39 38.5 Z" fill="${a}"/><path d="M48 32 V19 M57 38.5 L69 34 M53.5 49 L61 60 M42.5 49 L35 60 M39 38.5 L27 34" stroke="${a}" stroke-width="2.4"/>`+oe(16,16,4,"#fff")+oe(74,14,3,"#fff",.8)
case"basket":return`<circle cx="44" cy="46" r="22" fill="#FF8A3D" stroke="${a}" stroke-width="3"/><path d="M44 24 V68 M22 46 H66 M29 30 Q40 46 29 62 M59 30 Q48 46 59 62" stroke="${a}" stroke-width="2.4" fill="none"/><path d="M36 32 Q40 29 45 29" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".7"/><rect x="82" y="8" width="30" height="22" rx="3" fill="#fff" stroke="${a}" stroke-width="2"/><rect x="91" y="15" width="12" height="9" fill="none" stroke="${v.rose}" stroke-width="1.8"/><path d="M88 32 L91 48 L103 48 L106 32 M94 32 L95.5 48 M100 32 L98.5 48 M89.5 40 H104.5" stroke="#fff" stroke-width="1.5" fill="none"/><ellipse cx="97" cy="32" rx="10" ry="2.6" fill="none" stroke="${v.rose}" stroke-width="3"/>`+oe(14,16,4,"#fff")+oe(76,64,3,"#fff",.8)
case"tennis":return`<defs><clipPath id="hs-cp-tennis"><ellipse cx="50" cy="28" rx="15" ry="19"/></clipPath></defs><g transform="rotate(-35 50 42)"><ellipse cx="50" cy="28" rx="15" ry="19" fill="#fff"/><g clip-path="url(#hs-cp-tennis)" stroke="${a}" stroke-width="1.3" opacity=".55"><path d="M40 6 V50 M45 6 V50 M50 6 V50 M55 6 V50 M60 6 V50 M32 14 H68 M32 20 H68 M32 26 H68 M32 32 H68 M32 38 H68 M32 44 H68"/></g><ellipse cx="50" cy="28" rx="17" ry="21" fill="none" stroke="${a}" stroke-width="4"/><path d="M44 47 L50 58 L56 47" fill="none" stroke="${a}" stroke-width="3.4" stroke-linejoin="round"/><rect x="47" y="56" width="6" height="20" rx="3" fill="${a}"/></g><circle cx="94" cy="52" r="12" fill="#D7F24A" stroke="${a}" stroke-width="2"/><path d="M84 46 Q93 52 85 60 M104 44 Q95 52 103 60" stroke="#fff" stroke-width="2" fill="none"/>`+oe(100,18,4,"#fff")+oe(16,64,3,"#fff",.8)
case"formule1":return`<path d="M4 34 H20 M2 42 H14 M6 50 H16" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".6"/><path d="M98 8 V32" stroke="${a}" stroke-width="2.4" stroke-linecap="round"/><rect x="98" y="8" width="18" height="12" fill="#fff" stroke="${a}" stroke-width="1.6"/><path d="M98 8 h6 v6 h-6 Z M110 8 h6 v6 h-6 Z M104 14 h6 v6 h-6 Z" fill="${a}"/><ellipse cx="62" cy="66" rx="48" ry="3" fill="${a}" opacity=".25"/><rect x="10" y="38" width="13" height="5" rx="1.5" fill="${a}"/><path d="M17 43 L19 52" stroke="${a}" stroke-width="3"/><path d="M16 56 L30 48 L50 46 L57 38 L69 38 L73 46 L98 48 L108 56 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><circle cx="63" cy="40" r="4" fill="${v.gold}" stroke="${a}" stroke-width="1.6"/><path d="M36 52 H90" stroke="${u}" stroke-width="3" stroke-linecap="round"/><rect x="100" y="55" width="14" height="4" rx="1.5" fill="${a}"/><circle cx="34" cy="58" r="9" fill="${a}"/><circle cx="34" cy="58" r="3.4" fill="#fff"/><circle cx="90" cy="58" r="9" fill="${a}"/><circle cx="90" cy="58" r="3.4" fill="#fff"/>`+oe(80,16,4,"#fff")
case"musculation":return`<rect x="28" y="37" width="64" height="6" rx="3" fill="${a}"/><rect x="22" y="22" width="11" height="36" rx="3" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="13" y="28" width="9" height="24" rx="2.5" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="87" y="22" width="11" height="36" rx="3" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="98" y="28" width="9" height="24" rx="2.5" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="44" y="33" width="32" height="14" rx="7" fill="${v.gold}" stroke="${a}" stroke-width="2"/><path d="M60 10 Q64 16 60 19 Q56 16 60 10 Z M72 6 Q75 11 72 13 Q69 11 72 6 Z" fill="#8FD3FF"/>`+oe(16,14,4,"#fff")+oe(104,68,3.5,"#fff",.8)
case"technologie":return`<rect x="24" y="10" width="32" height="60" rx="6" fill="${a}"/><rect x="28" y="17" width="24" height="44" rx="2" fill="#fff"/><rect x="36" y="12.5" width="8" height="2" rx="1" fill="#fff" opacity=".5"/><rect x="31" y="21" width="8" height="8" rx="2" fill="${v.violet}"/><rect x="41" y="21" width="8" height="8" rx="2" fill="${v.mint}"/><rect x="31" y="31" width="8" height="8" rx="2" fill="${v.gold}"/><rect x="41" y="31" width="8" height="8" rx="2" fill="${v.rose}"/><rect x="31" y="45" width="18" height="3" rx="1.5" fill="${a}" opacity=".25"/><rect x="31" y="51" width="12" height="3" rx="1.5" fill="${a}" opacity=".25"/><path d="M78 24 V18 M86 24 V18 M94 24 V18 M78 62 V56 M86 62 V56 M94 62 V56 M70 32 H64 M70 40 H64 M70 48 H64 M102 32 H108 M102 40 H108 M102 48 H108" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/><rect x="70" y="24" width="32" height="32" rx="4" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="79" y="33" width="14" height="14" rx="2" fill="${a}"/>`+oe(110,12,3.5,"#fff",.8)
case"ia":return`<path d="M58 22 V12" stroke="${a}" stroke-width="3" stroke-linecap="round"/><circle cx="58" cy="10" r="4.4" fill="${v.gold}" stroke="${a}" stroke-width="2"/><rect x="26" y="34" width="7" height="16" rx="2.5" fill="${a}"/><rect x="83" y="34" width="7" height="16" rx="2.5" fill="${a}"/><rect x="32" y="22" width="52" height="42" rx="11" fill="#fff" stroke="${a}" stroke-width="3"/><circle cx="47" cy="40" r="6.4" fill="${v.mint}" stroke="${a}" stroke-width="2.2"/><circle cx="69" cy="40" r="6.4" fill="${v.mint}" stroke="${a}" stroke-width="2.2"/><circle cx="48.5" cy="38.5" r="1.8" fill="#fff"/><circle cx="70.5" cy="38.5" r="1.8" fill="#fff"/><rect x="46" y="52" width="24" height="5" rx="2.5" fill="${a}"/><path d="M94 58 H104 V68 M104 68 H112" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round" opacity=".7"/><circle cx="112" cy="68" r="2.6" fill="#fff"/>`+oe(104,22,6,"#fff")+oe(16,16,3.5,"#fff",.8)
case"luxe":return`<path d="M40 30 L52 16 L76 16 L88 30 Z" fill="#fff"/><path d="M40 30 L88 30 L64 68 Z" fill="#ECE6FF"/><path d="M40 30 L52 16 L76 16 L88 30 L64 68 Z M40 30 H88 M52 16 L58 30 L64 16 L70 30 L76 16 M58 30 L64 68 L70 30" fill="none" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M47 33 L58 52" stroke="#fff" stroke-width="2.6" stroke-linecap="round" opacity=".9"/>`+oe(100,22,6,"#fff")+oe(22,56,4,"#fff")+oe(104,60,3,"#fff",.8)
case"millionnaire":return`<g stroke="${a}" stroke-width="2"><rect x="14" y="48" width="50" height="22" rx="3" fill="${v.mint}"/><rect x="18" y="40" width="50" height="22" rx="3" fill="${v.mint}"/><rect x="22" y="32" width="50" height="22" rx="3" fill="#fff"/></g><circle cx="47" cy="43" r="6" fill="none" stroke="${a}" stroke-width="2"/><path d="M28 38 H34 M60 48 H66" stroke="${a}" stroke-width="2" stroke-linecap="round"/><g stroke="${a}" stroke-width="2" stroke-linejoin="round"><path d="M76 68 L81 58 L101 58 L106 68 Z" fill="${v.gold}"/><path d="M86 58 L91 48 L107 48 L111 58 Z" fill="${v.gold}"/></g><path d="M80 18 L86 26 L92 14 L98 26 L104 18 L102 34 L82 34 Z" fill="${v.gold}" stroke="${a}" stroke-width="2" stroke-linejoin="round"/>`+oe(16,18,4,"#fff")+oe(66,14,3,"#fff",.8)
case"mode":return`<path d="M60 20 L60 15 Q60 10 64 10 Q68 10 68 14 Q68 17 64 18" stroke="${a}" stroke-width="2.6" fill="none" stroke-linecap="round"/><path d="M60 20 L32 34 H88 Z" stroke="${a}" stroke-width="3" fill="none" stroke-linejoin="round"/><path d="M51 34 H69 L66 44 L80 72 H40 L54 44 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M54 44 H66" stroke="${v.rose}" stroke-width="3"/><path d="M46 62 Q60 66 74 62" stroke="${v.lilac}" stroke-width="2" fill="none"/><g transform="rotate(18 100 54)"><path d="M92 44 H106 L110 48 V66 H92 Z" fill="${v.gold}" stroke="${a}" stroke-width="2"/><circle cx="104" cy="50" r="2" fill="${a}"/></g>`+oe(18,18,4,"#fff")+oe(18,60,3,"#fff",.8)
case"culture":return`<path d="M60 30 C48 24 32 24 22 28 V66 C32 62 48 62 60 68 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M60 30 C72 24 88 24 98 28 V66 C88 62 72 62 60 68 Z" fill="#F1EAFF" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M30 38 Q40 35 52 38 M30 46 Q40 43 52 46 M30 54 Q40 51 52 54 M68 38 Q80 35 90 38 M68 46 Q80 43 90 46" stroke="${a}" stroke-width="1.8" fill="none" opacity=".4"/><circle cx="96" cy="14" r="6" fill="${v.gold}" stroke="${a}" stroke-width="1.8"/><ellipse cx="96" cy="14" rx="11" ry="3.4" fill="none" stroke="#fff" stroke-width="1.8" transform="rotate(-18 96 14)"/>`+oe(24,14,4,"#fff")+oe(60,12,3,"#fff",.8)
case"histoire":return`<path d="M26 26 L60 10 L94 26 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><rect x="26" y="26" width="68" height="6" fill="${a}"/><g fill="#fff" stroke="${a}" stroke-width="2"><rect x="32" y="32" width="8" height="30"/><rect x="48" y="32" width="8" height="30"/><rect x="64" y="32" width="8" height="30"/><rect x="80" y="32" width="8" height="30"/></g><rect x="24" y="62" width="72" height="5" fill="${a}"/><rect x="20" y="67" width="80" height="6" rx="1.5" fill="#fff" stroke="${a}" stroke-width="2"/><circle cx="60" cy="20" r="3" fill="${v.gold}"/>`+oe(104,14,4,"#fff")+oe(12,40,3,"#fff",.8)
case"science":return`<path d="M42 12 V34 L26 64 Q24 70 30 70 H62 Q68 70 66 64 L50 34 V12 Z" fill="#fff" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><path d="M34 50 H58 L66 64 Q68 70 62 70 H30 Q24 70 26 64 Z" fill="${v.rose}"/><path d="M42 12 V34 L26 64 Q24 70 30 70 H62 Q68 70 66 64 L50 34 V12" fill="none" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><rect x="39" y="9" width="14" height="4" rx="2" fill="${a}"/><circle cx="40" cy="60" r="3" fill="#fff"/><circle cx="50" cy="56" r="2" fill="#fff"/><circle cx="54" cy="63" r="2.4" fill="#fff"/><g fill="none" stroke="#fff" stroke-width="2"><ellipse cx="94" cy="32" rx="17" ry="6"/><ellipse cx="94" cy="32" rx="17" ry="6" transform="rotate(60 94 32)"/><ellipse cx="94" cy="32" rx="17" ry="6" transform="rotate(120 94 32)"/></g><circle cx="94" cy="32" r="3.6" fill="${v.gold}"/>`+oe(98,66,4,"#fff")+oe(14,18,3,"#fff",.8)
case"espace":return`<circle cx="24" cy="58" r="11" fill="${v.gold}" stroke="${a}" stroke-width="2"/><ellipse cx="24" cy="58" rx="19" ry="5" fill="none" stroke="#fff" stroke-width="2.2" transform="rotate(-16 24 58)"/><g transform="rotate(32 66 40)"><path d="M58 50 Q66 70 74 50 Z" fill="${v.gold}"/><path d="M66 6 C76 16 78 32 74 50 H58 C54 32 56 16 66 6 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><circle cx="66" cy="26" r="5" fill="${v.lilac}" stroke="${a}" stroke-width="2"/><path d="M58 38 L50 54 L58 50 Z M74 38 L82 54 L74 50 Z" fill="${v.rose}" stroke="${a}" stroke-width="2" stroke-linejoin="round"/></g>`+oe(100,14,4,"#fff")+oe(18,18,3,"#fff",.9)+oe(104,62,2.6,"#fff",.7)+oe(44,12,2.4,"#fff",.7)
case"generations":return`<rect x="10" y="24" width="52" height="34" rx="4" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="16" y="29" width="40" height="9" rx="2" fill="${v.rose}"/><rect x="20" y="42" width="32" height="10" rx="5" fill="none" stroke="${a}" stroke-width="2"/><circle cx="27" cy="47" r="3" fill="${a}"/><circle cx="45" cy="47" r="3" fill="${a}"/><path d="M66 41 H78 M73 36 L78 41 L73 46" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="84" y="14" width="26" height="50" rx="5" fill="${a}"/><rect x="87" y="19" width="20" height="38" rx="2" fill="#fff"/><path d="${hsHeart(97,36,6)}" fill="${v.rose}"/>`+oe(18,12,4,"#fff")+oe(70,66,3,"#fff",.8)
case"annees80":return`<rect x="20" y="14" width="80" height="52" rx="6" fill="${a}"/><rect x="28" y="20" width="64" height="18" rx="3" fill="#fff"/><path d="M28 32 H92" stroke="${v.rose}" stroke-width="3"/><path d="M28 35.5 H92" stroke="${v.gold}" stroke-width="2"/><text x="60" y="30" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="9" fill="${a}">80</text><rect x="38" y="42" width="44" height="14" rx="7" fill="#fff"/><circle cx="48" cy="49" r="4.4" fill="none" stroke="${a}" stroke-width="2.4"/><circle cx="72" cy="49" r="4.4" fill="none" stroke="${a}" stroke-width="2.4"/><path d="M54 49 H66" stroke="${a}" stroke-width="1.4" opacity=".4"/><path d="M36 66 L42 59 H78 L84 66" fill="#fff" opacity=".25"/>`+oe(10,16,4,"#fff")+oe(110,62,3,"#fff",.8)
case"annees90":return`<circle cx="46" cy="40" r="27" fill="#EDEBFF" stroke="${a}" stroke-width="2.4"/><path d="M28 24 A24 24 0 0 1 52 16" stroke="${v.rose}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/><path d="M66 52 A24 24 0 0 1 50 63" stroke="${v.mint}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/><path d="M24 46 A22 22 0 0 0 30 56" stroke="${v.gold}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/><circle cx="46" cy="40" r="10" fill="#fff" stroke="${a}" stroke-width="2"/><circle cx="46" cy="40" r="4.4" fill="${u}" stroke="${a}" stroke-width="2"/><circle cx="98" cy="22" r="14" fill="${a}"/><text x="98" y="26.5" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="12" fill="#fff">90</text>`+oe(96,60,4,"#fff")+oe(12,70,3,"#fff",.8)
case"annees2000":return`<path d="M60 10 V3" stroke="${a}" stroke-width="2.6" stroke-linecap="round"/><rect x="38" y="8" width="30" height="31" rx="6" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="43" y="13" width="20" height="19" rx="2" fill="${v.mint}"/><path d="M46 26 L51 20 L55 24 L58 21 L61 26" stroke="${a}" stroke-width="1.6" fill="none" opacity=".5"/><rect x="38" y="38" width="30" height="4" rx="2" fill="${a}"/><rect x="38" y="42" width="30" height="30" rx="6" fill="#fff" stroke="${a}" stroke-width="2.4"/><g fill="${a}"><circle cx="46" cy="51" r="1.9"/><circle cx="53" cy="51" r="1.9"/><circle cx="60" cy="51" r="1.9"/><circle cx="46" cy="58" r="1.9"/><circle cx="53" cy="58" r="1.9"/><circle cx="60" cy="58" r="1.9"/><circle cx="46" cy="65" r="1.9"/><circle cx="53" cy="65" r="1.9"/><circle cx="60" cy="65" r="1.9"/></g><circle cx="98" cy="22" r="14" fill="${a}"/><text x="98" y="26.5" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="12" fill="#fff">00</text>`+oe(96,60,4,"#fff")+oe(16,58,3,"#fff",.8)
case"annees2010":return`<path d="M28 52 C28 18 84 18 84 52" stroke="${a}" stroke-width="5" fill="none" stroke-linecap="round"/><rect x="20" y="44" width="16" height="26" rx="7" fill="#fff" stroke="${a}" stroke-width="2.6"/><rect x="76" y="44" width="16" height="26" rx="7" fill="#fff" stroke="${a}" stroke-width="2.6"/><rect x="24" y="50" width="8" height="14" rx="4" fill="${v.rose}"/><rect x="80" y="50" width="8" height="14" rx="4" fill="${v.rose}"/><circle cx="52" cy="60" r="4" fill="#fff"/><path d="M56 60 V44 L66 46 V52" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="104" cy="18" r="13" fill="${a}"/><text x="104" y="22.5" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="12" fill="#fff">10</text>`+oe(14,18,4,"#fff")+oe(106,62,3,"#fff",.8)
case"genz":return`<rect x="40" y="8" width="34" height="64" rx="7" fill="${a}"/><rect x="44" y="14" width="26" height="52" rx="3" fill="#fff"/><circle cx="50" cy="21" r="3.6" fill="none" stroke="${v.rose}" stroke-width="1.8"/><circle cx="57" cy="21" r="3.6" fill="none" stroke="${v.gold}" stroke-width="1.8"/><circle cx="64" cy="21" r="3.6" fill="none" stroke="${v.violet}" stroke-width="1.8"/><rect x="47" y="29" width="20" height="18" rx="2" fill="${v.lilac}" opacity=".6"/><rect x="47" y="51" width="14" height="3" rx="1.5" fill="${a}" opacity=".3"/><rect x="47" y="57" width="18" height="3" rx="1.5" fill="${a}" opacity=".3"/><circle cx="74" cy="10" r="6" fill="${v.rose}" stroke="#fff" stroke-width="1.6"/><path d="${hsHeart(94,48,8)}" fill="${v.rose}" stroke="#fff" stroke-width="1.6"/><path d="${hsHeart(104,28,5)}" fill="#fff"/><circle cx="22" cy="26" r="13" fill="#fff"/><text x="22" y="31" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="14" fill="${a}">Z</text>`+oe(18,62,4,"#fff")
case"gen-enfance":return`<rect x="18" y="46" width="24" height="24" rx="3" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="44" y="46" width="24" height="24" rx="3" fill="${v.gold}" stroke="${a}" stroke-width="2.4"/><rect x="31" y="21" width="24" height="24" rx="3" fill="${v.mint}" stroke="${a}" stroke-width="2.4" transform="rotate(-6 43 33)"/><g font-family="Unbounded,sans-serif" font-weight="800" font-size="13" text-anchor="middle" fill="${a}"><text x="30" y="63">A</text><text x="56" y="63">B</text><text x="43" y="38" transform="rotate(-6 43 33)">C</text></g><path d="M92 40 Q88 52 94 62 Q98 70 92 76" stroke="#fff" stroke-width="1.8" fill="none"/><ellipse cx="92" cy="26" rx="12" ry="14" fill="${v.rose}" stroke="${a}" stroke-width="2"/><path d="M89 40 L92 37 L95 40 Z" fill="${v.rose}" stroke="${a}" stroke-width="1.6"/><path d="M86 18 Q88 14 92 14" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round" opacity=".8"/>`+oe(16,16,4,"#fff")+oe(110,56,3,"#fff",.8)
case"politesse":return`<path d="M46 30 Q42 24 46 18 M56 30 Q52 24 56 18" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".8"/><ellipse cx="52" cy="66" rx="30" ry="5" fill="#fff" stroke="${a}" stroke-width="2.4"/><path d="M72 42 Q86 42 82 52 Q79 57 70 56" stroke="${a}" stroke-width="3" fill="none"/><path d="M32 36 H72 L68 58 Q66 64 60 64 H44 Q38 64 36 58 Z" fill="#fff" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><path d="M36 44 H70" stroke="${v.lilac}" stroke-width="3"/><path d="M84 18 L99 25 L84 32 Z M114 18 L99 25 L114 32 Z" fill="${v.gold}" stroke="${a}" stroke-width="2" stroke-linejoin="round"/><circle cx="99" cy="25" r="3.4" fill="${a}"/>`+oe(16,16,4,"#fff")+oe(104,60,3.5,"#fff",.8)
case"infractions":return`<rect x="35" y="66" width="6" height="12" fill="${a}"/><rect x="26" y="6" width="24" height="62" rx="8" fill="${a}"/><circle cx="38" cy="19" r="7" fill="#FF4D4D"/><circle cx="38" cy="37" r="7" fill="${v.gold}" opacity=".35"/><circle cx="38" cy="55" r="7" fill="${v.mint}" opacity=".35"/><circle cx="36" cy="17" r="2" fill="#fff" opacity=".8"/><g transform="rotate(8 86 44)"><rect x="68" y="20" width="36" height="46" rx="3" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="68" y="20" width="36" height="9" rx="3" fill="${v.rose}"/><path d="M74 36 H98 M74 43 H94 M74 50 H98" stroke="${a}" stroke-width="2" stroke-linecap="round" opacity=".45"/><circle cx="94" cy="58" r="4.4" fill="none" stroke="${a}" stroke-width="2"/></g>`+oe(108,12,4,"#fff")+oe(12,40,3,"#fff",.8)
case"mangas":return`<rect x="14" y="10" width="48" height="60" rx="3" fill="#fff" stroke="${a}" stroke-width="2.4"/><path d="M14 34 H62 M40 10 V34 M34 34 L28 70" stroke="${a}" stroke-width="2.4"/><path d="M44 40 L58 38 M44 46 L60 50 M44 52 L56 60 M46 58 L52 66" stroke="${a}" stroke-width="1.4" opacity=".5"/><path d="M20 16 L34 28 M22 26 L30 18" stroke="${v.rose}" stroke-width="2.4" stroke-linecap="round"/><circle cx="51" cy="22" r="6" fill="${v.gold}"/><path d="M92 12 L96 22 L106 16 L104 27 L116 30 L106 36 L112 46 L100 43 L98 54 L90 45 L80 50 L82 39 L72 34 L82 29 L78 18 L88 22 Z" fill="#fff" stroke="${a}" stroke-width="2.2" stroke-linejoin="round"/><text x="94" y="38" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="12" fill="${a}">!?</text>`+oe(104,64,4,"#fff")+oe(74,66,2.6,"#fff",.8)
case"business":return`<path d="M16 66 H66" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".6"/><rect x="20" y="50" width="9" height="16" rx="2" fill="#fff"/><rect x="34" y="42" width="9" height="24" rx="2" fill="#fff"/><rect x="48" y="32" width="9" height="34" rx="2" fill="#fff"/><path d="M16 44 L30 32 L42 36 L60 16" stroke="${v.gold}" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M52 15 L61 15 L61 24" stroke="${v.gold}" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M86 36 V30 Q86 27 89 27 H97 Q100 27 100 30 V36" stroke="${a}" stroke-width="3" fill="none"/><rect x="74" y="36" width="38" height="30" rx="4" fill="${a}"/><path d="M74 48 H112" stroke="#fff" stroke-width="1.6" opacity=".35"/><rect x="90" y="44" width="6" height="8" rx="1.5" fill="${v.gold}"/>`+oe(104,14,4,"#fff")
case"inacceptable":return`<circle cx="50" cy="40" r="25" fill="${v.gold}" stroke="${a}" stroke-width="2.6"/><circle cx="41" cy="34" r="5" fill="#fff" stroke="${a}" stroke-width="2"/><circle cx="59" cy="34" r="5" fill="#fff" stroke="${a}" stroke-width="2"/><circle cx="41" cy="34" r="2" fill="${a}"/><circle cx="59" cy="34" r="2" fill="${a}"/><path d="M34 26 L44 24 M66 26 L56 24" stroke="${a}" stroke-width="2.4" stroke-linecap="round"/><rect x="38" y="46" width="24" height="9" rx="3" fill="#fff" stroke="${a}" stroke-width="2"/><path d="M44 46 V55 M50 46 V55 M56 46 V55 M38 50.5 H62" stroke="${a}" stroke-width="1.4"/><path d="M76 16 Q81 25 76 28 Q71 25 76 16 Z" fill="#8FD3FF" stroke="${a}" stroke-width="1.4"/><circle cx="98" cy="54" r="14" fill="#fff" stroke="#E5484D" stroke-width="4.4"/><path d="M88 44 L108 64" stroke="#E5484D" stroke-width="4.4"/>`+oe(104,16,4,"#fff")+oe(14,66,3,"#fff",.8)
case"quel-prix":return`<g transform="rotate(-12 58 40)"><path d="M26 22 H72 L92 40 L72 58 H26 Q22 58 22 54 V26 Q22 22 26 22 Z" fill="#fff" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><circle cx="78" cy="40" r="4" fill="${u}" stroke="${a}" stroke-width="2"/><text x="48" y="50" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="26" fill="${a}">?</text></g><path d="M80 34 Q96 22 102 8" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/><g stroke="${a}" stroke-width="2"><ellipse cx="98" cy="68" rx="12" ry="4.4" fill="${v.gold}"/><ellipse cx="98" cy="61" rx="12" ry="4.4" fill="${v.gold}"/></g>`+oe(14,66,4,"#fff")+oe(110,32,3,"#fff",.8)
case"annulation":return`<rect x="16" y="34" width="12" height="14" rx="2" fill="${a}"/><path d="M28 34 L62 20 V62 L28 48 Z" fill="#fff" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><path d="M34 48 L38 64 H46 L42 50" fill="${a}"/><path d="M70 30 Q76 41 70 52 M78 24 Q88 41 78 58" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/><rect x="86" y="8" width="28" height="18" rx="9" fill="${v.rose}" stroke="${a}" stroke-width="2"/><text x="100" y="21.5" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="11" fill="#fff">!?</text><rect x="88" y="56" width="24" height="16" rx="8" fill="#fff" stroke="${a}" stroke-width="2"/><path d="M96 60 L104 68 M104 60 L96 68" stroke="#E5484D" stroke-width="2.6" stroke-linecap="round"/>`+oe(14,14,4,"#fff")
case"quotidien":return`<path d="M22 70 H100" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".45"/><path d="M28 20 H48 L54 36 H22 Z" fill="${v.gold}" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M38 36 V66" stroke="${a}" stroke-width="3"/><ellipse cx="38" cy="68" rx="10" ry="3" fill="${a}"/><path d="M64 34 C56 26 56 16 62 10 C68 18 68 26 64 34 Z M66 38 C70 28 80 24 88 26 C84 34 76 38 66 38 Z M62 40 C54 36 48 30 48 22 C56 24 62 30 62 40 Z" fill="${v.mint}" stroke="${a}" stroke-width="2" stroke-linejoin="round"/><path d="M54 44 H76 L72 68 H58 Z" fill="${v.rose}" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M98 10 L94 52" stroke="${a}" stroke-width="3" stroke-linecap="round"/><path d="M86 52 H102 L106 68 H82 Z" fill="#fff" stroke="${a}" stroke-width="2.2" stroke-linejoin="round"/><path d="M88 58 L86 68 M94 58 V68 M100 58 L102 68" stroke="${a}" stroke-width="1.4" opacity=".5"/>`+oe(14,16,4,"#fff")+oe(112,24,3,"#fff",.8)
case"marques":return`<path d="M12 18 H24 L32 52 H82 L90 28 H28" stroke="${a}" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M28 28 H90 L82 52 H32 Z" fill="#fff"/><path d="M28 28 H90 L82 52 H32 Z M44 28 L46 52 M60 28 V52 M76 28 L72 52 M30 40 H86" stroke="${a}" stroke-width="2" fill="none" stroke-linejoin="round"/><path d="M32 52 L30 60 H84" stroke="${a}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="38" cy="66" r="5" fill="${a}"/><circle cx="76" cy="66" r="5" fill="${a}"/><rect x="40" y="16" width="14" height="14" rx="2" fill="${v.gold}" stroke="${a}" stroke-width="2" transform="rotate(-10 47 23)"/><rect x="58" y="12" width="12" height="18" rx="2" fill="${v.rose}" stroke="${a}" stroke-width="2"/><g transform="rotate(12 104 46)"><rect x="94" y="34" width="22" height="26" rx="3" fill="#fff" stroke="${a}" stroke-width="2"/><path d="M98 40 V54 M101 40 V54 M103 40 V54 M107 40 V54 M109 40 V54 M112 40 V54" stroke="${a}" stroke-width="1.4"/></g>`+oe(104,14,4,"#fff")
case"sorties":return`<path d="M8 64 C22 64 26 20 42 20 C58 20 56 52 72 52 C86 52 90 30 112 30" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round"/><path d="M8 70 C22 70 26 26 42 26 C58 26 56 58 72 58 C86 58 90 36 112 36" stroke="#fff" stroke-width="2" fill="none" opacity=".5"/><path d="M42 26 V74 M72 58 V74 M22 52 V74 M96 38 V74" stroke="#fff" stroke-width="2" opacity=".45"/><g transform="rotate(-24 32 30)"><rect x="24" y="22" width="16" height="9" rx="3" fill="${v.gold}" stroke="${a}" stroke-width="2"/><circle cx="32" cy="20" r="3.4" fill="${v.rose}" stroke="${a}" stroke-width="1.6"/></g><g transform="rotate(-10 90 60)"><path d="M72 50 H108 V56 A4 4 0 0 0 108 64 V70 H72 V64 A4 4 0 0 0 72 56 Z" fill="${v.rose}" stroke="${a}" stroke-width="2.2" stroke-linejoin="round"/><path d="M84 50 V70" stroke="${a}" stroke-width="1.6" stroke-dasharray="2.4 2.4"/><path d="M96 54 L97.8 58 L102 58.4 L98.8 61 L99.8 65 L96 62.8 L92.2 65 L93.2 61 L90 58.4 L94.2 58 Z" fill="#fff"/></g>`+oe(70,12,4,"#fff")+oe(104,14,3,"#fff",.8)
case"qui-piece":return`<ellipse cx="44" cy="20" rx="11" ry="9" fill="#fff" stroke="${a}" stroke-width="2.2"/><ellipse cx="70" cy="20" rx="11" ry="9" fill="#fff" stroke="${a}" stroke-width="2.2"/><circle cx="49" cy="21" r="4.4" fill="${a}"/><circle cx="75" cy="21" r="4.4" fill="${a}"/><circle cx="50.5" cy="19.5" r="1.4" fill="#fff"/><circle cx="76.5" cy="19.5" r="1.4" fill="#fff"/><g stroke="${a}" stroke-width="2"><circle cx="26" cy="46" r="7" fill="#fff"/><path d="M14 72 C14 60 38 60 38 72 Z" fill="#fff"/><circle cx="94" cy="46" r="7" fill="#fff"/><path d="M82 72 C82 60 106 60 106 72 Z" fill="#fff"/><circle cx="60" cy="44" r="8" fill="${v.gold}"/><path d="M46 72 C46 58 74 58 74 72 Z" fill="${v.gold}"/></g>`+oe(104,14,4,"#fff")+oe(14,18,3,"#fff",.8)
case"mauvaise-reponse":return`<rect x="16" y="12" width="56" height="58" rx="5" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="24" y="22" width="9" height="9" rx="2" fill="none" stroke="${a}" stroke-width="2"/><rect x="24" y="37" width="9" height="9" rx="2" fill="none" stroke="${a}" stroke-width="2"/><rect x="24" y="52" width="9" height="9" rx="2" fill="none" stroke="${a}" stroke-width="2"/><path d="M38 26.5 H64 M38 41.5 H60 M38 56.5 H64" stroke="${a}" stroke-width="2.4" stroke-linecap="round" opacity=".35"/><path d="M25 39 L32 45 M32 39 L25 45" stroke="#E5484D" stroke-width="2.6" stroke-linecap="round"/><path d="M38 41.5 H60" stroke="#E5484D" stroke-width="2.4" stroke-linecap="round"/><g transform="rotate(-14 94 40)"><circle cx="94" cy="40" r="17" fill="none" stroke="#fff" stroke-width="3.4"/><path d="M86 32 L102 48 M102 32 L86 48" stroke="#fff" stroke-width="4.4" stroke-linecap="round"/></g>`+oe(108,66,4,"#fff")+oe(84,10,3,"#fff",.8)
case"hors-contexte":return`<rect x="16" y="14" width="62" height="46" rx="4" fill="none" stroke="#fff" stroke-width="2.4" stroke-dasharray="6 4"/><path d="M24 22 H72 V52 H44 L34 62 V52 H24 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><text x="48" y="45" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="26" fill="${u}">“ ”</text><g stroke="${a}" stroke-width="2.4" fill="#fff"><circle cx="92" cy="60" r="6"/><circle cx="106" cy="54" r="6"/></g><path d="M96 56 L112 20 M101 51 L84 22" stroke="${a}" stroke-width="3" stroke-linecap="round"/><path d="M96 56 L112 20 M101 51 L84 22" stroke="${v.gold}" stroke-width="1.2" stroke-linecap="round"/>`+oe(108,10,3.5,"#fff")+oe(12,70,3,"#fff",.8)
case"mensonges-excuses":return`<path d="M22 18 L30 12 M58 18 L50 12" stroke="${a}" stroke-width="3.4" stroke-linecap="round"/><circle cx="40" cy="42" r="24" fill="#fff" stroke="${a}" stroke-width="3"/><path d="M40 42 V28 M40 42 L50 48" stroke="${a}" stroke-width="3" stroke-linecap="round"/><circle cx="40" cy="42" r="2.6" fill="${v.rose}"/><path d="M26 66 L22 72 M54 66 L58 72" stroke="${a}" stroke-width="3" stroke-linecap="round"/><path d="M74 14 H112 Q116 14 116 18 V40 Q116 44 112 44 H90 L82 52 V44 H74 Q70 44 70 40 V18 Q70 14 74 14 Z" fill="${v.gold}" stroke="${a}" stroke-width="2.2" stroke-linejoin="round"/><circle cx="83" cy="29" r="2.6" fill="${a}"/><circle cx="93" cy="29" r="2.6" fill="${a}"/><circle cx="103" cy="29" r="2.6" fill="${a}"/><path d="M98 58 Q102 66 98 68 Q94 66 98 58 Z" fill="#8FD3FF" stroke="${a}" stroke-width="1.4"/>`+oe(108,64,3,"#fff",.8)
case"experiences":return`<rect x="14" y="12" width="60" height="38" rx="5" fill="#fff" stroke="${a}" stroke-width="2.4"/><g stroke="${a}" stroke-width="1.6" stroke-linejoin="round"><path d="M24 22 L25.8 26 L30 26.4 L26.8 29 L27.8 33 L24 30.8 L20.2 33 L21.2 29 L18 26.4 L22.2 26 Z" fill="${v.gold}"/><path d="M36 22 L37.8 26 L42 26.4 L38.8 29 L39.8 33 L36 30.8 L32.2 33 L33.2 29 L30 26.4 L34.2 26 Z" fill="none"/><path d="M48 22 L49.8 26 L54 26.4 L50.8 29 L51.8 33 L48 30.8 L44.2 33 L45.2 29 L42 26.4 L46.2 26 Z" fill="none"/><path d="M60 22 L61.8 26 L66 26.4 L62.8 29 L63.8 33 L60 30.8 L56.2 33 L57.2 29 L54 26.4 L58.2 26 Z" fill="none"/></g><path d="M22 40 H58 M22 45 H46" stroke="${a}" stroke-width="2" stroke-linecap="round" opacity=".35"/><path d="M70 68 H112" stroke="${a}" stroke-width="4" stroke-linecap="round"/><path d="M74 64 C74 46 108 46 108 64 Z" fill="${v.gold}" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M91 50 V44 M87 44 H95" stroke="${a}" stroke-width="2.6" stroke-linecap="round"/><path d="M80 58 Q82 52 88 50" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round" opacity=".8"/>`+oe(104,20,4,"#fff")+oe(18,66,3,"#fff",.8)
case"societe":return`<path d="M60 14 V68" stroke="${a}" stroke-width="3.4" stroke-linecap="round"/><path d="M44 70 H76" stroke="${a}" stroke-width="4" stroke-linecap="round"/><path d="M28 24 H92" stroke="${a}" stroke-width="3" stroke-linecap="round"/><circle cx="60" cy="14" r="4" fill="${v.gold}" stroke="${a}" stroke-width="2"/><path d="M28 24 L18 48 M28 24 L38 48 M92 24 L82 48 M92 24 L102 48" stroke="#fff" stroke-width="1.6"/><path d="M14 48 H42 Q40 58 28 58 Q16 58 14 48 Z" fill="#fff" stroke="${a}" stroke-width="2.2" stroke-linejoin="round"/><path d="M78 48 H106 Q104 58 92 58 Q80 58 78 48 Z" fill="#fff" stroke="${a}" stroke-width="2.2" stroke-linejoin="round"/><rect x="21" y="38" width="14" height="10" rx="5" fill="${v.rose}" stroke="${a}" stroke-width="1.6"/><rect x="85" y="38" width="14" height="10" rx="5" fill="${v.mint}" stroke="${a}" stroke-width="1.6"/>`+oe(104,12,4,"#fff")+oe(14,14,3,"#fff",.8)
case"commerce":return`<path d="M18 70 H102" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".45"/><rect x="22" y="34" width="62" height="36" fill="#fff" stroke="${a}" stroke-width="2.4"/><path d="M18 22 H88 L86 34 H20 Z" fill="${a}"/><path d="M20 34 Q24 42 29 34 Q33 42 38 34 Q42 42 47 34 Q51 42 56 34 Q60 42 65 34 Q69 42 74 34 Q78 42 83 34" fill="${v.rose}" stroke="${a}" stroke-width="2" stroke-linejoin="round"/><rect x="30" y="46" width="22" height="16" rx="1.5" fill="${v.lilac}" opacity=".6" stroke="${a}" stroke-width="2"/><rect x="60" y="46" width="16" height="24" rx="1.5" fill="${v.gold}" stroke="${a}" stroke-width="2"/><circle cx="72" cy="58" r="1.6" fill="${a}"/><g transform="rotate(14 102 32)"><path d="M92 18 H108 L114 24 V46 H92 Z" fill="${v.gold}" stroke="${a}" stroke-width="2" stroke-linejoin="round"/><circle cx="108" cy="24" r="2" fill="${a}"/><text x="102" y="41" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="11" fill="${a}">%</text></g>`+oe(14,14,4,"#fff")+oe(108,64,3,"#fff",.8)
case"rencontres":return`<g stroke="${a}" stroke-width="2.2"><circle cx="30" cy="44" r="9" fill="#fff"/><path d="M14 74 C14 58 46 58 46 74 Z" fill="#fff"/><circle cx="90" cy="44" r="9" fill="${v.gold}"/><path d="M74 74 C74 58 106 58 106 74 Z" fill="${v.gold}"/></g><path d="M36 12 H62 Q66 12 66 16 V26 Q66 30 62 30 H46 L40 36 V30 H36 Q32 30 32 26 V16 Q32 12 36 12 Z" fill="#fff" stroke="${a}" stroke-width="2" stroke-linejoin="round"/><path d="M58 22 H84 Q88 22 88 26 V36 Q88 40 84 40 H80 V46 L74 40 H58 Q54 40 54 36 V26 Q54 22 58 22 Z" fill="${v.rose}" stroke="${a}" stroke-width="2" stroke-linejoin="round"/><path d="M39 21 H58 M62 31 H80" stroke="${a}" stroke-width="2" stroke-linecap="round" opacity=".45"/>`+oe(104,14,4,"#fff")+oe(12,16,3,"#fff",.8)
case"lot:famille":return`<rect x="8" y="14" width="34" height="50" rx="6" fill="#fff" opacity=".22" transform="rotate(-10 25 39)"/><rect x="78" y="14" width="34" height="50" rx="6" fill="#fff" opacity=".22" transform="rotate(10 95 39)"/><path d="M28 40 L60 14 L92 40 Z" fill="${a}" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><rect x="76" y="18" width="7" height="14" fill="${a}"/><rect x="34" y="40" width="52" height="32" rx="2" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="54" y="52" width="12" height="20" rx="2" fill="${v.gold}" stroke="${a}" stroke-width="2"/><rect x="39" y="46" width="10" height="10" rx="1.5" fill="${v.lilac}" stroke="${a}" stroke-width="1.6"/><rect x="71" y="46" width="10" height="10" rx="1.5" fill="${v.lilac}" stroke="${a}" stroke-width="1.6"/><path d="${hsHeart(60,29,6)}" fill="${v.rose}"/>`+oe(14,70,3,"#fff",.8)+oe(108,8,3.5,"#fff")
case"lot:potes":return`<rect x="8" y="14" width="34" height="50" rx="6" fill="#fff" opacity=".2" transform="rotate(-10 25 39)"/><rect x="78" y="14" width="34" height="50" rx="6" fill="#fff" opacity=".2" transform="rotate(10 95 39)"/><g transform="rotate(-14 46 48)"><path d="M33 26 H57 L53 70 H37 Z" fill="#fff" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><path d="M35 40 H55 L53 70 H37 Z" fill="${v.gold}"/><path d="M33 26 H57 L53 70 H37 Z" fill="none" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><circle cx="42" cy="52" r="1.8" fill="#fff"/><circle cx="48" cy="60" r="1.5" fill="#fff"/></g><g transform="rotate(14 74 48)"><path d="M61 26 H85 L81 70 H65 Z" fill="#fff" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><path d="M63 40 H83 L81 70 H65 Z" fill="${v.rose}"/><path d="M61 26 H85 L81 70 H65 Z" fill="none" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><circle cx="72" cy="54" r="1.8" fill="#fff"/><circle cx="76" cy="62" r="1.5" fill="#fff"/></g><path d="M60 16 V8 M52 18 L47 12 M68 18 L73 12" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>`+oe(16,70,3,"#fff",.8)+oe(106,70,3,"#fff",.8)
case"lot:adultes":return`<rect x="8" y="14" width="34" height="50" rx="6" fill="#fff" opacity=".2" transform="rotate(-10 25 39)"/><path d="M42 14 H66 Q68 36 54 42 Q40 36 42 14 Z" fill="#fff" stroke="${a}" stroke-width="2.6" stroke-linejoin="round"/><path d="M43 24 H65 Q64 36 54 40 Q44 36 43 24 Z" fill="#B0102C"/><path d="M54 42 V64" stroke="${a}" stroke-width="3"/><ellipse cx="54" cy="66" rx="11" ry="3.2" fill="${a}"/><path d="M104 10 A11 11 0 1 0 112 28 A9 9 0 1 1 104 10 Z" fill="${v.gold}"/><circle cx="92" cy="52" r="16" fill="${a}"/><text x="92" y="56" text-anchor="middle" font-family="Unbounded,sans-serif" font-weight="800" font-size="11" fill="#fff">18+</text>`+oe(80,18,3,"#fff",.8)+oe(18,70,3,"#fff",.8)
case"nouvel-an":return`<g transform="rotate(10 34 66)"><path d="M26 12 H42 L40 40 Q34 48 28 40 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M27.5 23 H40.5 L39.6 39 Q34 45 28.4 39 Z" fill="${v.gold}"/><circle cx="32" cy="31" r="1.5" fill="#fff"/><circle cx="36.5" cy="36" r="1.1" fill="#fff"/><path d="M34 45 V64" stroke="${a}" stroke-width="2.6"/><ellipse cx="34" cy="65" rx="8" ry="2.6" fill="#fff" stroke="${a}" stroke-width="2.2"/></g><g transform="rotate(-10 64 66)"><path d="M56 12 H72 L70 40 Q64 48 58 40 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M57.5 23 H70.5 L69.6 39 Q64 45 58.4 39 Z" fill="${v.gold}"/><circle cx="62" cy="33" r="1.5" fill="#fff"/><circle cx="66" cy="28" r="1.1" fill="#fff"/><path d="M64 45 V64" stroke="${a}" stroke-width="2.6"/><ellipse cx="64" cy="65" rx="8" ry="2.6" fill="#fff" stroke="${a}" stroke-width="2.2"/></g><g stroke="#fff" stroke-width="2.6" stroke-linecap="round"><path d="M49 7 V2 M42 9 L39 5 M56 9 L59 5"/></g><path d="M80 62 V38 L88 48 L96 32 L104 48 L112 38 V62 Z" fill="${v.gold}" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><rect x="79" y="58" width="34" height="9" rx="2.5" fill="${v.gold}" stroke="${a}" stroke-width="2.4"/><circle cx="96" cy="52" r="3.2" fill="${v.rose}" stroke="${a}" stroke-width="1.6"/><g fill="#fff"><circle cx="80" cy="36" r="2.4"/><circle cx="96" cy="30" r="2.6"/><circle cx="112" cy="36" r="2.4"/></g><g fill="#fff" opacity=".9"><rect x="14" y="58" width="5" height="3" rx="1" transform="rotate(30 16 60)"/><rect x="74" y="14" width="5" height="3" rx="1" transform="rotate(-25 76 16)"/><rect x="104" y="12" width="5" height="3" rx="1" transform="rotate(50 106 14)"/></g>`+oe(14,20,4.5,"#fff")+oe(76,74,3,"#fff",.8)
case"saint-valentin":return`<rect x="16" y="26" width="58" height="42" rx="4" fill="#fff" stroke="${a}" stroke-width="2.4"/><path d="M16 68 L38 48 M74 68 L52 48" stroke="${a}" stroke-width="2" opacity=".3"/><path d="M17 28 L45 50 L73 28" fill="#FFE4EA" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="${hsHeart(45,49,9)}" fill="${v.rose}" stroke="${a}" stroke-width="2"/><path d="${hsHeart(94,30,13)}" fill="#fff" stroke="${a}" stroke-width="2.4"/><path d="${hsHeart(104,60,7)}" fill="${a}"/><path d="${hsHeart(84,62,4.5)}" fill="#fff"/><path d="M82 16 Q86 10 92 13" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round"/>`+oe(14,14,4.5,"#fff")+oe(112,12,3.5,"#fff",.85)
case"ski":return`<path d="M6 70 L44 18 L82 70 Z" fill="#1D4ED8" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M44 18 L33 33 L39 31 L44 36 L50 31 L55 33 Z" fill="#fff" stroke="${a}" stroke-width="2" stroke-linejoin="round"/><path d="M58 70 L86 32 L114 70 Z" fill="#2B62E3" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M86 32 L78 43 L83 41 L87 45 L91 41 L94 43 Z" fill="#fff" stroke="${a}" stroke-width="2" stroke-linejoin="round"/><path d="M0 68 Q30 62 60 68 T120 68 V80 H0 Z" fill="#fff"/><path d="M20 66 V52 H44 V66 Z" fill="#D88A3A" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M15 54 L32 40 L49 54 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><rect x="27" y="56" width="9" height="7" rx="1" fill="${v.gold}" stroke="${a}" stroke-width="1.8"/><path d="M40 44 V36 H45 V48" fill="${a}"/><g stroke="${a}" stroke-width="3" stroke-linecap="round"><path d="M68 76 L100 62 M74 78 L106 64"/></g><g fill="#fff"><circle cx="100" cy="14" r="2"/><circle cx="64" cy="10" r="1.6"/><circle cx="16" cy="30" r="1.8"/><circle cx="110" cy="28" r="1.4"/></g>`+oe(24,12,4,"#fff")+oe(112,48,3,"#fff",.8)
case"paques":return`<path d="M0 66 Q30 58 60 66 T120 66 V80 H0 Z" fill="#86EFAC"/><g stroke="#2F9E62" stroke-width="2.4" stroke-linecap="round"><path d="M10 66 L8 58 M16 64 L18 56 M104 66 L106 58 M112 66 L110 57"/></g><ellipse cx="38" cy="46" rx="15" ry="19" fill="#fff" stroke="${a}" stroke-width="2.4"/><path d="M24 42 L30 37 L36 42 L42 37 L48 42 L52 39" stroke="${v.lilac}" stroke-width="3" fill="none" stroke-linejoin="round"/><path d="M23.5 52 H52.5" stroke="${v.rose}" stroke-width="3"/><g fill="${v.gold}"><circle cx="32" cy="58" r="1.8"/><circle cx="38" cy="59" r="1.8"/><circle cx="44" cy="58" r="1.8"/></g><ellipse cx="62" cy="56" rx="11" ry="14" fill="${v.gold}" stroke="${a}" stroke-width="2.4"/><path d="M51.5 52 Q62 48 72.5 52 M51.5 60 Q62 56 72.5 60" stroke="#fff" stroke-width="2.6" fill="none"/><path d="M80 48 C80 28 85 18 94 18 C103 18 108 28 108 48 L112 52 H76 Z" fill="${v.gold}" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M86 30 C87 25 90 22 93 22" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round"/><circle cx="94" cy="56" r="3.6" fill="${a}"/><path d="M94 17 C85 8 80 17 94 17 C108 8 103 17 94 17 Z" fill="${v.rose}" stroke="${a}" stroke-width="2.2" stroke-linejoin="round"/><path d="M94 17 L88 28 M94 17 L100 28" stroke="${v.rose}" stroke-width="3" stroke-linecap="round"/>`+oe(16,16,4.5,"#fff")+oe(66,14,3.5,"#fff",.85)
case"fetes-famille":return`<g stroke="#2F9E62" stroke-width="2.6" stroke-linecap="round" fill="none"><path d="M30 62 Q26 44 20 30 M30 62 L31 26 M30 62 Q35 44 42 32"/></g><path d="M14 30 C14 20 17 18 20 22 C23 18 26 20 26 30 C26 37 14 37 14 30 Z" fill="${v.rose}" stroke="${a}" stroke-width="2.2"/><path d="M25 26 C25 16 28 14 31 18 C34 14 37 16 37 26 C37 33 25 33 25 26 Z" fill="#fff" stroke="${a}" stroke-width="2.2"/><path d="M36 32 C36 22 39 20 42 24 C45 20 48 22 48 32 C48 39 36 39 36 32 Z" fill="${v.lilac}" stroke="${a}" stroke-width="2.2"/><path d="M16 50 H44 L37 74 H23 Z" fill="#fff" stroke="${a}" stroke-width="2.4" stroke-linejoin="round"/><path d="M22 56 L30 62 L38 56" stroke="${v.rose}" stroke-width="2.6" fill="none" stroke-linecap="round"/><rect x="58" y="42" width="38" height="30" rx="3" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="55" y="34" width="44" height="10" rx="2.5" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="74" y="34" width="6" height="38" fill="${v.mint}"/><path d="M77 34 C68 22 62 30 74 34 M77 34 C86 22 92 30 80 34" fill="none" stroke="${v.mint}" stroke-width="3.6" stroke-linecap="round"/><path d="${hsHeart(106,20,8)}" fill="#fff" stroke="${a}" stroke-width="2"/>`+oe(54,14,4,"#fff")+oe(110,62,3.5,"#fff",.85)
case"sans-pub":return`<rect x="34" y="8" width="40" height="66" rx="8" fill="#fff" stroke="${a}" stroke-width="2.4"/><rect x="39" y="16" width="30" height="46" rx="3" fill="#E9F5FF"/><rect x="39" y="44" width="30" height="18" fill="${v.gold}" stroke="${a}" stroke-width="2"/><path d="M43 50 H61 M43 56 H55" stroke="${a}" stroke-width="2.2" stroke-linecap="round" opacity=".55"/><path d="M43 22 H65 M43 28 H60 M43 34 H63" stroke="${a}" stroke-width="2.2" stroke-linecap="round" opacity=".3"/><circle cx="54" cy="69" r="1.8" fill="${a}"/><circle cx="78" cy="44" r="17" fill="#fff" stroke="${a}" stroke-width="2.4"/><circle cx="78" cy="44" r="12" fill="none" stroke="${v.rose}" stroke-width="4.5"/><path d="M69.5 52.5 L86.5 35.5" stroke="${v.rose}" stroke-width="4.5" stroke-linecap="round"/>`+oe(18,18,4.5,"#fff")+oe(104,66,3.5,"#fff",.85)+oe(102,14,3,"#fff",.7)
}return null}
function hsFlag(c){let F={fr:'<rect width="10" height="20" fill="#0055A4"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#EF4135"/>',en:'<rect width="30" height="20" fill="#012169"/><path d="M0 0 L30 20 M30 0 L0 20" stroke="#fff" stroke-width="4"/><path d="M0 0 L30 20 M30 0 L0 20" stroke="#C8102E" stroke-width="1.4"/><path d="M15 0 V20 M0 10 H30" stroke="#fff" stroke-width="6.4"/><path d="M15 0 V20 M0 10 H30" stroke="#C8102E" stroke-width="3.6"/>',es:'<rect width="30" height="20" fill="#AA151B"/><rect y="5" width="30" height="10" fill="#F1BF00"/>',it:'<rect width="10" height="20" fill="#009246"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#CE2B37"/>',de:'<rect width="30" height="7" fill="#000"/><rect y="6.6" width="30" height="7" fill="#DD0000"/><rect y="13.3" width="30" height="6.7" fill="#FFCE00"/>',pt:'<rect width="30" height="20" fill="#009C3B"/><path d="M15 2.6 L27.4 10 L15 17.4 L2.6 10 Z" fill="#FFDF00"/><circle cx="15" cy="10" r="4.7" fill="#002776"/><path d="M10.5 9.2 Q15 7.9 19.6 10.8" stroke="#fff" stroke-width="1" fill="none"/>',nl:'<rect width="30" height="7" fill="#AE1C28"/><rect y="6.6" width="30" height="7" fill="#fff"/><rect y="13.3" width="30" height="6.7" fill="#21468B"/>',"ar":"<rect width=\"30\" height=\"20\" fill=\"#007A3D\"/><text x=\"15\" y=\"15\" text-anchor=\"middle\" font-size=\"13\" font-weight=\"700\" fill=\"#fff\" font-family=\"sans-serif\">ع</text>","ja":"<rect width=\"30\" height=\"20\" fill=\"#fff\"/><circle cx=\"15\" cy=\"10\" r=\"6\" fill=\"#BC002D\"/>","ko":"<rect width=\"30\" height=\"20\" fill=\"#fff\"/><path d=\"M10 10 A5 5 0 0 1 20 10 Z\" fill=\"#CD2E3A\"/><path d=\"M10 10 A5 5 0 0 0 20 10 Z\" fill=\"#0047A0\"/><path d=\"M10 10 A2.5 2.5 0 0 0 15 10 A2.5 2.5 0 0 1 20 10\" fill=\"#CD2E3A\"/><path d=\"M10 10 A2.5 2.5 0 0 0 15 10 Z\" fill=\"#0047A0\"/><g stroke=\"#000\" stroke-width=\"1\"><path d=\"M4 4 L7 2 M4.6 5 L7.6 3 M5.2 6 L8.2 4\"/><path d=\"M22 2 L25 4 M22.6 3 L25.6 5 M23.2 4 L26.2 6\"/><path d=\"M4 16 L7 18 M4.6 15 L7.6 17 M5.2 14 L8.2 16\"/><path d=\"M22 18 L25 16 M22.6 17 L25.6 15 M23.2 16 L26.2 14\"/></g>","tr":"<rect width=\"30\" height=\"20\" fill=\"#E30A17\"/><circle cx=\"11.5\" cy=\"10\" r=\"5\" fill=\"#fff\"/><circle cx=\"12.8\" cy=\"10\" r=\"4\" fill=\"#E30A17\"/><polygon points=\"16.20,10.00 17.86,9.46 17.86,7.72 18.88,9.13 20.54,8.59 19.52,10.00 20.54,11.41 18.88,10.87 17.86,12.28 17.86,10.54\" fill=\"#fff\"/>","zh":"<rect width=\"30\" height=\"20\" fill=\"#EE1C25\"/><polygon points=\"5.50,2.30 6.22,4.51 8.54,4.51 6.66,5.88 7.38,8.09 5.50,6.72 3.62,8.09 4.34,5.88 2.46,4.51 4.78,4.51\" fill=\"#FFFF00\"/><polygon points=\"10.50,1.15 10.74,1.88 11.50,1.88 10.88,2.32 11.12,3.05 10.50,2.60 9.88,3.05 10.12,2.32 9.50,1.88 10.26,1.88\" fill=\"#FFFF00\"/><polygon points=\"12.30,3.15 12.54,3.88 13.30,3.88 12.68,4.32 12.92,5.05 12.30,4.60 11.68,5.05 11.92,4.32 11.30,3.88 12.06,3.88\" fill=\"#FFFF00\"/><polygon points=\"12.30,5.95 12.54,6.68 13.30,6.68 12.68,7.12 12.92,7.85 12.30,7.40 11.68,7.85 11.92,7.12 11.30,6.68 12.06,6.68\" fill=\"#FFFF00\"/><polygon points=\"10.50,7.95 10.74,8.68 11.50,8.68 10.88,9.12 11.12,9.85 10.50,9.40 9.88,9.85 10.12,9.12 9.50,8.68 10.26,8.68\" fill=\"#FFFF00\"/>","zh-TW":"<rect width=\"30\" height=\"20\" fill=\"#B22234\"/><text x=\"15\" y=\"15\" text-anchor=\"middle\" font-size=\"12\" font-weight=\"700\" fill=\"#fff\" font-family=\"sans-serif\">繁</text>","id":"<rect width=\"30\" height=\"10\" fill=\"#CE1126\"/><rect y=\"10\" width=\"30\" height=\"10\" fill=\"#fff\"/>","hi":"<rect width=\"30\" height=\"7\" fill=\"#FF9933\"/><rect y=\"6.6\" width=\"30\" height=\"7\" fill=\"#fff\"/><rect y=\"13.3\" width=\"30\" height=\"6.7\" fill=\"#138808\"/><circle cx=\"15\" cy=\"10\" r=\"2.6\" fill=\"none\" stroke=\"#000080\" stroke-width=\".8\"/><circle cx=\"15\" cy=\"10\" r=\".7\" fill=\"#000080\"/>","ru":"<rect width=\"30\" height=\"7\" fill=\"#fff\"/><rect y=\"6.6\" width=\"30\" height=\"7\" fill=\"#0039A6\"/><rect y=\"13.3\" width=\"30\" height=\"6.7\" fill=\"#D52B1E\"/>","pl":"<rect width=\"30\" height=\"10\" fill=\"#fff\"/><rect y=\"10\" width=\"30\" height=\"10\" fill=\"#DC143C\"/>","th":"<rect width=\"30\" height=\"20\" fill=\"#A51931\"/><rect y=\"3.33\" width=\"30\" height=\"13.34\" fill=\"#F4F5F8\"/><rect y=\"6.67\" width=\"30\" height=\"6.66\" fill=\"#2D2A4A\"/>","vi":"<rect width=\"30\" height=\"20\" fill=\"#DA251D\"/><polygon points=\"15.00,4.40 16.35,8.55 20.71,8.55 17.18,11.11 18.53,15.25 15.00,12.69 11.47,15.25 12.82,11.11 9.29,8.55 13.65,8.55\" fill=\"#FFFF00\"/>","sv":"<rect width=\"30\" height=\"20\" fill=\"#006AA7\"/><rect x=\"9.4\" width=\"3.75\" height=\"20\" fill=\"#FECC00\"/><rect y=\"8\" width=\"30\" height=\"4\" fill=\"#FECC00\"/>"};return`<span class="hs-flag" aria-hidden="true"><svg viewBox="0 0 30 20" preserveAspectRatio="none">${F[c]||F.fr}</svg></span>`}
function hsPrices(){if(typeof su=="undefined"||!su)return;let E="\xA0€",F={tout:"9,99"+E,"sans-pub":"2,99"+E,"mes-questions":"1,99"+E,"lot:famille":"4,99"+E,"lot:potes":"4,99"+E,"lot:adultes":"2,99"+E},kids=new Set(Object.values(HS_PARENT));for(let x of su)F[x.id]?x.referencePrice=F[x.id]:x.id.startsWith("pack:")&&(x.referencePrice=(HS_PARENT[x.id.slice(5)]?"0,99":kids.has(x.id.slice(5))?"2,99":"1,99")+E)}
function hsTopBtns(){let own=_u(Q.data.entitlements,"sans-pub");return`<div class="hs-top">${own?`<span class="hs-top-pill hs-noads on">${A("check")}<span>${t("Sans pub")}</span></span>`:`<button class="hs-top-pill hs-noads" data-hs="noads"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="6" width="18" height="12" rx="3"/><path d="M7.5 14.5l1.6-5 1.6 5M8.1 13h2M13.5 9.5v5h1.3a2.5 2.5 0 0 0 0-5z"/><path d="M3 21L21 3"/></svg><span>${t("Sans pub")}</span></button>`}<button class="hs-top-pill hs-shop" data-hs="shop" aria-label="${t("Boutique")}">${A("shop")}<span>${t("Boutique")}</span></button></div>`}
var hsShopFrom=null;
function hsNoAdsLogo(s){return`<svg viewBox="0 0 32 32" width="${s}" height="${s}" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4.5" y="8" width="23" height="16" rx="4.5"/><path d="M9.4 20.2l2.7-8.4 2.7 8.4M10.3 17.7h3.6" stroke-width="2.2"/><path d="M17.7 11.8v8.4h2a4.2 4.2 0 0 0 0-8.4z" stroke-width="2.2"/><path d="M5.5 27.5L26.5 4.5" stroke="var(--card, #211C36)" stroke-width="6"/><path d="M5.5 27.5L26.5 4.5" stroke-width="2.6"/></svg>`}
function hsShopLogo(s){return`<svg viewBox="0 0 32 32" width="${s}" height="${s}" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11.5 11.5V9.8a4.5 4.5 0 0 1 9 0v1.7"/><path d="M6.6 11.2h18.8l-1.5 14.1a2.6 2.6 0 0 1-2.6 2.3H10.7a2.6 2.6 0 0 1-2.6-2.3z"/><path d="M16 14.8l1.2 2.5 2.7.4-2 1.9.5 2.7-2.4-1.3-2.4 1.3.5-2.7-2-1.9 2.7-.4z" fill="currentColor" stroke-width="1"/></svg>`}
function hsGameBtns(){let own=_u(Q.data.entitlements,"sans-pub");return`<span class="hs-gstack">${own?"":`<button class="hs-gtile hs-gt-noads" data-hs="noads" aria-label="${t("Retirer les pubs")}">${hsNoAdsLogo(24)}<span>${t("Sans pub")}</span></button>`}<button class="hs-gtile hs-gt-shop" data-hs="gshop" aria-label="${t("Boutique")}">${hsShopLogo(24)}<span>${t("Boutique")}</span></button></span>`}
function hsGBtns(u){return u}
function hsGShop(){hsShopFrom=Q.data.game&&Q.view&&/\bgame\b/.test(Q.view.cls||"")?Q.current:null,x(at)}
function hsHist(B){let S=B.reduce((a,b)=>a+b,0)||1,mx=Math.max(...B)||1,few=B.length<=4;return`<span class="hs-hist ${few?"":"many"}" aria-hidden="true">${B.map((w,k)=>`<span class="hs-hb">${few?`<b>${Math.round(w/S*100)}%</b>`:""}<span class="hs-bt"><span class="hs-bar" style="--h:${Math.max(6,Math.round(w/mx*100))}%"></span></span><i>${k}</i></span>`).join("")}</span>`}
function hsNoAds(){let i=su.find(x=>x.id==="sans-pub"),pr=i?i.referencePrice:"";fe(`<div class="hs-noads-modal"><div class="hs-noads-hero"><span class="hs-gtile hs-gt-noads big">${hsNoAdsLogo(54)}</span></div><h2 class="h-title sm">${t("Joue sans pub")}</h2><p class="muted">${t("Retire les publicit\xE9s de fin de partie.")}</p><div class="row gap end wrap"><button class="btn ghost" data-m="__close">${t("Plus tard")}</button><button class="btn gold" data-m="buy">${t("D\xE9bloquer")} \xB7 ${c(pr)}</button></div></div>`,{buy:()=>{let g=Q.data.game&&Q.view&&/\bgame\b/.test(Q.view.cls||"")?Q.current:null;re(),hsShopFrom=g,x(at),setTimeout(()=>{let b=document.querySelector('[data-act="buy"][data-arg="sans-pub"]');b&&b.click()},450)}})}
function hsAddPacks(){for(let p of HS_PACKS){Se.some(x=>x.id===p.id)||Se.push({id:p.id,title:r(p.title),description:r(p.description),free:!1,productId:"pack:"+p.id,accent:p.accent,category:"thematiques"});if(typeof su!="undefined"&&su&&Ss.some(x=>x.pack===p.id)&&!su.some(x=>x.id==="pack:"+p.id)){let i=su.findIndex(x=>x.id==="tout");su.splice(i<0?su.length:i,0,{id:"pack:"+p.id,title:r(p.title),description:"",referencePrice:HS_PARENT[p.id]?"1,99 \u20AC":"2,99 \u20AC",grants:["pack:"+p.id]})}}for(let x of Se){let n=HS_RENAME[x.id];n&&(x.title=r(n[0]),x.description=r(n[1]));HS_CAT[x.id]&&(x.category=HS_CAT[x.id])}if(typeof su!="undefined"&&su)for(let L of HS_LOTS)if(!su.some(x=>x.id===L.id)){let i=su.findIndex(x=>x.id==="tout");su.splice(i<0?su.length:i,0,{id:L.id,title:r(L.title),description:r(L.description),referencePrice:L.price.replace(" \u20AC","\xA0\u20AC"),grants:Object.keys(HS_CAT).filter(k=>HS_CAT[k]===L.cat&&k!=="classique"&&!HS_PARENT[k]).map(k=>"pack:"+k)})}if(typeof su!="undefined"&&su)for(let x of su){let n=x.grants&&x.grants.length===1&&HS_RENAME[x.grants[0].slice(5)];n&&(x.title=r(n[0]))}let rk=new Map(Se.map((x,i)=>[x.id,HS_ORDER.includes(x.id)?HS_ORDER.indexOf(x.id):100+i]));Se.sort((x,y)=>rk.get(x.id)-rk.get(y.id));hsPrices()}
function hsPrune(){let has=p=>Ss.some(x=>x.pack===p);for(let i=Se.length-1;i>=0;i--)has(Se[i].id)||HS_XP.has(Se[i].id)||Se.splice(i,1);for(let i=qu.length-1;i>=0;i--)has(qu[i].id)||qu.splice(i,1);if(typeof su!="undefined"&&su)for(let i=su.length-1;i>=0;i--){let g=su[i].grants||[];if(g.length===1&&g[0].startsWith("pack:")){if(!has(g[0].slice(5)))su.splice(i,1);else su[i].description=""}}}
function hsCanReroll(){let g=_();return!!g&&g.config&&g.config.mode!=="survie"&&["DISTRIBUTION","REPONSES","DEBAT","VOTE"].includes(g.phase)}
function hsLeft(e){return e.right&&String(e.right).includes('data-act="quit"')&&hsCanReroll()?`<span class="hs-lwrap"><button class="icon-btn hs-reroll" data-hs="reroll" aria-label="${t("Changer de question")}" title="${t("Changer de question")}"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 11a8 8 0 0 0-14.3-4.9L4 8"/><path d="M4 3.5V8h4.5"/><path d="M4 13a8 8 0 0 0 14.3 4.9L20 16"/><path d="M20 20.5V16h-4.5"/></svg></button>${Q.current===lu&&de.stage==="pass"?hsGameBtns():""}</span>`:'<span class="icon-spacer"></span>'}
function hsLangPill(){let cur=Q.data.settings.lang||"fr",L=pt.find(x=>x.id===cur)||pt[0];return`<details class="hs-lang"><summary aria-label="${t("Changer de langue")}">${hsFlag(cur)}<span class="hs-lang-code">${cur.toUpperCase()}</span><svg class="hs-chev" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></summary><div class="hs-lang-menu" role="menu">${pt.map(x=>`<button role="menuitemradio" aria-checked="${x.id===cur}" class="hs-lang-item ${x.id===cur?"on":""}" data-hs="lang" data-arg="${x.id}" lang="${x.id}">${hsFlag(x.id)}<span class="hs-lang-name">${x.name}</span>${x.id===cur?'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>':""}</button>`).join("")}</div></details>`}
async function hsEmbedText(e){let el=document.getElementById("hslang-"+e);if(!el)throw new Error("absent");let b=atob(el.textContent.replace(/\s+/g,"")),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);if(typeof DecompressionStream=="undefined")throw new Error("navigateur trop ancien");return await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream("gzip"))).text()}
function hsFetchLang(e){let u=HS_LANG_URL[e],emb=u.charAt(0)==="#";window.__hsLangErr="";return(emb?hsEmbedText(e):fetch(u,{credentials:"same-origin"}).then(r=>{if(!r.ok)throw new Error("HTTP "+r.status);return r.text()})).then(x=>{let i=x.indexOf(","),j=x.lastIndexOf(")");window.__hsLang(e,JSON.parse(x.slice(i+1,j)));return Jn.has(e)}).catch(err=>{window.__hsLangErr=String(err&&err.message||err).slice(0,60);return emb?!1:new Promise(s=>{let a=document.createElement("script");a.src=u,a.async=!0,a.onload=()=>s(Jn.has(e)),a.onerror=()=>s(!1),document.head.appendChild(a)})}).then(ok=>(ok||Un.delete(e),ok))}
function hsPhoto(e){try{let P=Q.data.settings.hsPhotos;return P&&P[e]||null}catch{return null}}
function hsPhotoRow(i){let cur=Le&&Le.players[i]&&Le.players[i].avatar;return`<div class="hs-photo">${cur>=1e3&&hsPhoto(cur)?`<span class="hs-photo-cur">${R(cur,"av")}</span>`:""}<label class="btn ghost hs-photo-btn"><input type="file" accept="image/*" data-hsfile="${i}" hidden><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/></svg><span>${t("Choisir une photo")}</span></label><label class="btn ghost hs-photo-btn"><input type="file" accept="image/*" capture="user" data-hsfile="${i}" hidden><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg><span>${t("Prendre un selfie")}</span></label></div><p class="muted small hs-photo-note">${t("La photo reste sur ce t\xE9l\xE9phone.")}</p>`}
function hsPhotoPick(inp){let f=inp.files&&inp.files[0],i=Number(inp.dataset.hsfile);if(!f||!Le||!Le.players[i])return;let url=URL.createObjectURL(f),img=new Image;img.onload=()=>{try{let S=200,cv=document.createElement("canvas");cv.width=cv.height=S;let x=cv.getContext("2d"),w=img.naturalWidth,h=img.naturalHeight,m=Math.min(w,h);x.drawImage(img,(w-m)/2,(h-m)/2,m,m,0,0,S,S);let d=cv.toDataURL("image/jpeg",.82),st=Q.data.settings,P=st.hsPhotos||(st.hsPhotos={}),id=1e3+(st.hsPhotoSeq=(st.hsPhotoSeq||0)+1);P[id]=d;let used=new Set([...Le.players,...Q.data.roster||[],...Object.values(Q.data.stats&&Q.data.stats.players||{})].map(o=>o&&o.avatar));used.add(id);let ks=Object.keys(P).map(Number).sort((a,b)=>a-b);for(let k of ks)ks.length>40&&!used.has(k)&&(delete P[k],ks.length--);Le.players[i].avatar=id,T(!0),re(),j()}catch{P(t("Impossible d’utiliser cette photo."),"error")}finally{URL.revokeObjectURL(url)}};img.onerror=()=>{URL.revokeObjectURL(url);P(t("Impossible d’utiliser cette photo."),"error")};img.src=url}
document.addEventListener("change",ev=>{let x=ev.target;if(!x||!x.dataset||x.dataset.hsfile==null)return;if(x.dataset.hsfile==="c"){let f=x.files&&x.files[0];f&&hsPhotoData(f,d=>{d?(HSC.photo=d,hsCSave(),hsCRender()):P(t("Impossible d\u2019utiliser cette photo."),"error")});return}hsPhotoPick(x)},!0);
async function hsSetLang(s){let cur=Q.data.settings.lang||"fr";if(s===cur||!pt.some(x=>x.id===s))return;try{ut()}catch{}if(s!=="fr"&&!await Nt(s)){P(t("Impossible de charger cette langue pour le moment.")+(window.__hsLangErr?" ("+window.__hsLangErr+")":""),"error");return}ct(s),Q.data.settings.lang=s,T(),zu(),j()}
async function hsReroll(){if(!hsCanReroll())return;let g=_();if(!await te({title:t("Changer de question ?"),text:t("Tout le monde re\xE7oit une nouvelle question. M\xEAmes joueurs, m\xEAmes r\xE8gles : on repasse juste le t\xE9l\xE9phone."),ok:t("Nouvelle question")}))return;try{ut()}catch{}try{ie==null||ie.stop()}catch{}let cfg=JSON.parse(JSON.stringify(g.config));try{Q.data.game=null,Ku(cfg)}catch(err){Q.data.game=g,T(!0),P(err instanceof Error?err.message:String(err),"error");return}T(!0),ru(),x(lu,{replace:!0,anim:"fade"}),P(t("Nouvelle question ! Repassez le t\xE9l\xE9phone."),"success")}
document.addEventListener("click",ev=>{let b=ev.target.closest&&ev.target.closest("[data-hs]");document.querySelectorAll("details.hs-lang[open]").forEach(d=>{d.contains(ev.target)||d.removeAttribute("open")});if(!b)return;ev.preventDefault(),ev.stopPropagation();b.dataset.hs==="online"?hsHostStart():b.dataset.hs==="noads"?hsNoAds():b.dataset.hs==="shop"?x(at):b.dataset.hs==="gshop"?hsGShop():b.dataset.hs==="mode-help"?hsModeHelp(b.dataset.arg):b.dataset.hs==="play-local"?hsPlayLocal():b.dataset.hs==="play-friends"?hsPlayFriends():b.dataset.hs==="play-online"?hsPlayOnline():b.dataset.hs==="rules-tg"||b.dataset.hs==="coach-tg"?hsTg(b):b.dataset.hs==="demo"?hsDemoGo(b.dataset.arg||"normal"):b.dataset.hs==="cnt"?hsSetCount(Le.players.length+Number(b.dataset.arg)):b.dataset.hs==="gal-zoom"?hsGalZoom(b):b.dataset.hs==="mr-tg"?hsMRToggle(b.dataset.arg):b.dataset.hs==="mr-info"?hsMRInfo(b.dataset.arg):b.dataset.hs==="anon-all"?(Q.data.settings.hsAnonAll=!Q.data.settings.hsAnonAll,T(),j()):b.dataset.hs==="m-resume"?(HSM=null,hsMLoad()&&x(hsM,{anim:"fade"})):b.dataset.hs==="m-drop"?hsMDrop():b.dataset.hs==="here"?(HSO.skip.add(b.dataset.arg),j()):b.dataset.hs==="c-av"?(HSC.avatar=Number(b.dataset.arg),HSC.photo=null,hsCSave(),hsCRender()):b.dataset.hs==="c-join"?hsCJoin():b.dataset.hs==="c-flip"?hsCFlip():/^draw-(col|undo|redo|clear|tool|filltg|brush|shape|stamp|sym)$/.test(b.dataset.hs)?hsDrawTool(b.dataset.hs,b.dataset.arg):b.dataset.hs==="draw-done"?hsDrawFinish():b.dataset.hs==="c-seen"?hsCSeen():b.dataset.hs==="c-review"?hsSend(HSC.conn,{t:"review"}):b.dataset.hs==="c-retry"?(HSC.state="form",HSC.msg="",hsCRender()):b.dataset.hs==="jump-coll"?hsJumpColl(b.dataset.arg):b.dataset.hs==="jump"?((document.getElementById(b.dataset.arg)||{scrollIntoView(){}}).scrollIntoView({behavior:"smooth",block:"start"})):b.dataset.hs==="minors"?(Q.data.settings.hsMinors=b.dataset.arg==="1",T(),j()):b.dataset.hs==="reroll"?hsReroll():b.dataset.hs==="lang"&&(b.closest("details")&&b.closest("details").removeAttribute("open"),hsSetLang(b.dataset.arg))},!0);
'''
helpers += open(f'{W}/online.js', encoding='utf8').read()
helpers += open(f'{W}/draw.js', encoding='utf8').read()
helpers += open(f'{W}/meute.js', encoding='utf8').read()
helpers += open(f'{W}/meute2.js', encoding='utf8').read()
helpers += open(f'{W}/extra95.js', encoding='utf8').read()
helpers += open(f'{W}/demo.js', encoding='utf8').read()
helpers += open(f'{W}/v106.js', encoding='utf8').read()
helpers += open(f'{W}/v107.js', encoding='utf8').read()
helpers += open(f'{W}/v11.js', encoding='utf8').read()
sub('function lr(){var s,a;let e=document.getElementById("app");', 'function lr(){var s,a;hsAddPacks();hsPrune();hsSeasonFix();hsAddColls();try{let S=Q.data.settings;S.hsVoiceOff||(S.voice=!1,S.hsVoiceOff=1,T(!0))}catch{}let e=document.getElementById("app");')
# Voix de l'animateur désactivée par défaut
sub('lang:ra(),voice:!0,voiceRate:1}', 'lang:ra(),voice:!1,voiceRate:1}')
sub('document.readyState==="loading"?document.addEventListener("DOMContentLoaded",lr):lr();})();',
    helpers + 'document.readyState==="loading"?document.addEventListener("DOMContentLoaded",lr):lr();})();')

css = '''
.hs-lang { position: absolute; top: calc(env(safe-area-inset-top, 0px) + 14px); right: 16px; z-index: 20; }
.page.home-page { position: relative; }
.hs-lang > summary { list-style: none; display: inline-flex; align-items: center; gap: 7px; height: 38px; padding: 0 12px 0 11px; border-radius: 999px; cursor: pointer; color: var(--text); font: 800 .82rem/1 var(--f-display); letter-spacing: .06em; background: color-mix(in srgb, var(--card) 70%, transparent); border: 1px solid color-mix(in srgb, var(--text) 14%, transparent); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); box-shadow: 0 6px 20px rgba(0,0,0,.18); -webkit-tap-highlight-color: transparent; }
.hs-lang > summary::-webkit-details-marker { display: none; }
.hs-lang > summary:active { transform: scale(.96); }
.hs-lang .hs-chev { opacity: .7; transition: transform .2s; }
.hs-lang[open] .hs-chev { transform: rotate(180deg); }
.hs-lang-menu { position: absolute; right: 0; top: 46px; min-width: 214px; padding: 6px; border-radius: 18px; background: var(--card); border: 1px solid color-mix(in srgb, var(--text) 12%, transparent); box-shadow: 0 18px 50px rgba(0,0,0,.35); animation: hsPop .16s ease-out; transform-origin: top right; }
@keyframes hsPop { from { opacity: 0; transform: scale(.94) translateY(-4px); } to { opacity: 1; transform: none; } }
.hs-lang-item { display: flex; align-items: center; gap: 12px; width: 100%; padding: 10px 12px; border-radius: 12px; color: var(--text); font: 600 .95rem/1.2 var(--f-body, inherit); text-align: left; background: transparent; }
.hs-lang-item:active, .hs-lang-item:hover { background: color-mix(in srgb, var(--text) 8%, transparent); }
.hs-lang-item.on { background: color-mix(in srgb, var(--accent, #A78BFA) 18%, transparent); }
.hs-lang-item svg { margin-left: auto; color: var(--accent, #A78BFA); }
.hs-lang-badge { display: inline-grid; place-items: center; min-width: 34px; height: 24px; padding: 0 6px; border-radius: 8px; font: 800 .72rem/1 var(--f-display); letter-spacing: .06em; background: color-mix(in srgb, var(--text) 10%, transparent); }
.hs-lang-item.on .hs-lang-badge { background: var(--accent, #A78BFA); color: #fff; }
.hs-flag { display: inline-block; flex: none; width: 24px; height: 16px; border-radius: 4px; overflow: hidden; box-shadow: 0 0 0 1px rgba(255,255,255,.22), 0 1px 3px rgba(0,0,0,.3); }
.hs-flag svg { display: block; width: 100%; height: 100%; }
.hs-lang-item .hs-flag { width: 30px; height: 20px; border-radius: 5px; }
.hs-lang-item .hs-flag svg { margin: 0; color: inherit; }
.hs-lang-menu { max-height: min(70vh, 520px); overflow-y: auto; overscroll-behavior: contain; }
[dir="rtl"] .hs-lang { right: auto; left: 16px; }
[dir="rtl"] .hs-lang-menu { right: auto; left: 0; transform-origin: top left; }
[dir="rtl"] .hs-lang-item { text-align: right; }
[dir="rtl"] .hs-lang-item svg { margin-left: 0; margin-right: auto; }
.hs-shop-nav { position: sticky; top: 0; z-index: 6; display: flex; gap: 8px; overflow-x: auto; margin: 0 -16px; padding: 10px 16px; background: color-mix(in srgb, var(--bg) 88%, transparent); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); scrollbar-width: none; }
.hs-shop-nav::-webkit-scrollbar { display: none; }
.hs-chip { flex: none; padding: 8px 14px; border-radius: 999px; font: 700 .82rem/1 var(--f-body, inherit); color: var(--text); background: var(--bg-2); border: 1px solid var(--line); white-space: nowrap; }
.hs-chip:active { transform: scale(.96); }
.hs-anchor { scroll-margin-top: 64px; }
.hs-perso, .hs-noad2 { display: flex; align-items: center; gap: 12px; padding: 10px 12px 10px 10px; border-radius: 20px; }
.hs-perso { background: linear-gradient(120deg, color-mix(in srgb, var(--acc) 28%, var(--bg-2)), var(--bg-2) 70%); border: 2px solid color-mix(in srgb, var(--acc) 65%, transparent); box-shadow: 0 10px 24px -16px var(--acc); }
.hs-noad2 { background: var(--bg-2); border: 1.5px solid color-mix(in srgb, var(--text) 12%, transparent); }
.hs-perso .shop-art { width: 84px; flex: none; border-radius: 14px; }
.hs-noad2 .shop-art { width: 64px; flex: none; border-radius: 12px; }
.hs-perso-b { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.hs-perso-b h3 { margin: 0; font: 800 .98rem/1.15 var(--f-display); }
.hs-perso-b p { margin: 0; }
.hs-perso .hs-opt-inc { text-align: left; font-size: .68rem; margin-top: 2px; }
.hs-perso .btn, .hs-noad2 .btn { flex: none; }
.hs-noad2-n { margin-top: -4px; }
.hs-opts { display: flex; flex-direction: column; gap: 10px; }
.hs-opt-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.hs-opt { position: relative; display: flex; flex-direction: column; gap: 6px; padding: 10px 10px 12px; border-radius: 22px; background: linear-gradient(160deg, color-mix(in srgb, var(--acc) 30%, var(--bg-2)), var(--bg-2) 72%); border: 2px solid color-mix(in srgb, var(--acc) 70%, transparent); box-shadow: 0 10px 28px -14px var(--acc); }
.hs-opt .shop-art { width: 100%; height: auto; aspect-ratio: 3 / 2; border-radius: 16px; }
.hs-opt h3 { margin: 4px 2px 0; font: 800 1rem/1.15 var(--f-display); }
.hs-opt p { margin: 0 2px; flex: 1; }
.hs-opt-buy { display: flex; flex-direction: column; align-items: stretch; gap: 6px; margin-top: 4px; }
.hs-opt-buy .btn { width: 100%; justify-content: center; }
.hs-opt-buy .owned-tag { justify-content: center; }
.hs-opt-inc { font-size: .7rem; font-weight: 700; color: var(--muted); text-align: center; }
.hs-lots2 { display: flex; flex-direction: column; gap: 12px; }
.hs-lot2 { position: relative; display: flex; flex-direction: column; border-radius: 20px; overflow: hidden; background: var(--bg-2); border: 2px solid color-mix(in srgb, var(--acc) 65%, transparent); box-shadow: 0 14px 30px -18px var(--acc); }
.hs-lot2.best { border-color: var(--gold); box-shadow: 0 0 0 3px color-mix(in srgb, var(--gold) 25%, transparent), 0 14px 30px -14px var(--gold); }
.hs-lot2-top { position: relative; height: 76px; background: radial-gradient(120% 120% at 20% 0%, color-mix(in srgb, var(--acc) 75%, #fff 0%), color-mix(in srgb, var(--acc) 35%, var(--bg-2)) 75%); overflow: hidden; }
.hs-lot2-arts { position: absolute; left: 50%; bottom: -8px; width: 168px; height: 70px; transform: translateX(-50%); }
.hs-lot2-arts .shop-art { position: absolute; bottom: 0; width: 76px; height: auto; border-radius: 10px; box-shadow: 0 8px 18px -8px rgba(0,0,0,.55); border: 2px solid rgba(255,255,255,.85); }
.hs-lot2-arts .shop-art:nth-child(1) { left: 0; transform: rotate(-12deg) translateY(10px); }
.hs-lot2-arts .shop-art:nth-child(2) { left: 46px; z-index: 2; transform: translateY(-6px); }
.hs-lot2-arts .shop-art:nth-child(3) { right: 0; transform: rotate(12deg) translateY(10px); }
.hs-lot2-pct { position: absolute; top: 8px; right: 8px; z-index: 3; padding: 4px 8px; border-radius: 11px; background: var(--gold); color: #1b1530; font: 900 .92rem/1 var(--f-display); transform: rotate(4deg); box-shadow: 0 6px 14px -6px rgba(0,0,0,.6); }
.hs-lot2-best { position: absolute; top: 8px; left: 8px; z-index: 3; display: inline-flex; align-items: center; gap: 5px; padding: 4px 8px; border-radius: 99px; background: #1b1530; color: var(--gold); font-size: .64rem; font-weight: 900; text-transform: uppercase; letter-spacing: .04em; }
.hs-lot2-best svg, .hs-lot2-best .ico { width: 14px; height: 14px; }
.hs-lot2-body { display: flex; flex-direction: column; gap: 4px; padding: 10px 12px 12px; }
.hs-lot2-body h3 { margin: 0; font: 800 1.02rem/1.15 var(--f-display); }
.hs-lot2-body p { margin: 0; }
.hs-lot2-tags { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 2px; }
.hs-lot2-tags span { padding: 2px 7px; border-radius: 99px; font-size: .64rem; font-weight: 800; background: color-mix(in srgb, var(--acc) 18%, transparent); border: 1px solid color-mix(in srgb, var(--acc) 45%, transparent); }
.hs-lot2-buy { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-top: 4px; padding-top: 8px; border-top: 1px dashed color-mix(in srgb, var(--acc) 40%, transparent); }
.hs-lot2-buy .hs-meta { font-size: .78rem; }
.hs-lot2-price { display: flex; align-items: center; gap: 8px; }
.hs-free-end { margin-top: 6px; }
.hs-up-sub { margin-top: 4px; }
.hs-up-tile .hs-up-d { margin: 0; font-size: .74rem; line-height: 1.3; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
.hs-up-tile .hs-soon-tag { align-self: stretch; justify-content: center; margin-top: auto; padding: 8px 10px; }
.hs-up-sub > span::before { content: ""; display: inline-block; width: 8px; height: 8px; margin-right: 6px; border-radius: 99px; background: var(--gold); vertical-align: 1px; }
.hs-up .hs-up-tag { color: #fff; background: rgba(21,19,38,.85); }
.hs-up-ex { display: flex; flex-direction: column; gap: 2px; margin-top: 2px !important; padding: 8px 10px; font-size: .85rem; border-radius: 14px; background: color-mix(in srgb, var(--acc) 12%, var(--bg)); border: 1px dashed color-mix(in srgb, var(--acc) 50%, transparent); font-weight: 700; color: var(--gold); }
.hs-up-ex .eyebrow { color: var(--muted); font-size: .66rem; }

.hs-lots { display: flex; flex-direction: column; gap: 12px; }
.hs-lot { position: relative; display: flex; gap: 12px; padding: 12px; border-radius: 20px; background: linear-gradient(135deg, color-mix(in srgb, var(--acc) 26%, var(--bg-2)), var(--bg-2) 70%); border: 1.5px solid color-mix(in srgb, var(--acc) 55%, transparent); }
.hs-lot .shop-art { width: 104px; align-self: flex-start; }
.hs-lot-body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.hs-lot h3, .hs-tile h3, .hs-group h3 { margin: 0; font: 800 .95rem/1.2 var(--f-display); hyphens: auto; -webkit-hyphens: auto; overflow-wrap: break-word; }
.hs-tile h3 { font-size: .86rem; }
.hs-lot p, .hs-group p { margin: 0; }
.hs-lot-buy { display: flex; align-items: center; justify-content: flex-end; gap: 10px; margin-top: 6px; flex-wrap: wrap; }
.hs-old { color: var(--muted); font-size: .85rem; }
.hs-save { position: absolute; top: -8px; left: 10px; padding: 4px 9px; border-radius: 999px; font: 800 .75rem/1 var(--f-display); color: #151326; background: var(--gold, #FFC857); box-shadow: 0 3px 10px rgba(0,0,0,.25); }
[dir="rtl"] .hs-save { left: auto; right: 10px; }
.hs-meta { font-size: .78rem; color: var(--muted); font-weight: 600; }
.hs-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-bottom: 4px; }
.hs-grid.three { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.hs-tile { display: flex; flex-direction: column; gap: 5px; padding: 8px; border-radius: 16px; background: var(--bg-2); border: 1px solid var(--line); min-width: 0; }
.hs-tile .shop-art { width: 100%; height: auto; border-radius: 10px; }
.hs-tile .hs-price, .hs-tile .owned-tag { margin-top: auto; }
.hs-tile .hs-price { width: 100%; justify-content: center; }
.hs-tile.owned { border-color: color-mix(in srgb, var(--mint) 60%, transparent); }
.hs-tile.mini { padding: 6px; gap: 4px; border-radius: 14px; }
.hs-tile.mini h3 { font-size: .78rem; }
.hs-tile.mini .hs-meta { font-size: .7rem; }
.hs-tile.mini .btn { padding: 6px 4px; font-size: .78rem; min-height: 0; }
.hs-tile.mini .owned-tag { font-size: .75rem; }
.hs-group { display: flex; flex-direction: column; gap: 10px; padding: 12px; border-radius: 20px; margin: 4px 0 10px; background: color-mix(in srgb, var(--acc) 14%, var(--bg-2)); border: 1.5px solid color-mix(in srgb, var(--acc) 45%, transparent); }
.hs-group-head { display: flex; align-items: center; gap: 12px; }
.hs-group-head .shop-art { width: 96px; flex: none; }
.hs-group-body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.hs-group-cap { margin: 2px 0 -2px; font: 800 .7rem/1.2 var(--f-display); letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
.hs-coll { margin: 0 0 10px; border-radius: 20px; background: var(--bg-2); border: 1px solid var(--line); overflow: hidden; }
.hs-coll > summary, .hs-pcoll > summary { list-style: none; display: flex; align-items: center; gap: 12px; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.hs-coll > summary::-webkit-details-marker, .hs-pcoll > summary::-webkit-details-marker { display: none; }
.hs-coll > summary { padding: 12px 14px 12px 12px; }
.hs-coll > summary:active, .hs-pcoll > summary:active { opacity: .8; }
.hs-coll-arts { position: relative; flex: none; width: 92px; height: 56px; }
.hs-coll-art { position: absolute; top: 6px; width: 60px; height: auto; border-radius: 9px; box-shadow: 0 4px 10px rgba(0,0,0,.35); }
.hs-coll-art:nth-child(1) { left: 0; transform: rotate(-9deg); }
.hs-coll-art:nth-child(2) { left: 16px; top: 2px; z-index: 1; }
.hs-coll-art:nth-child(3) { left: 32px; transform: rotate(9deg); z-index: 2; }
.hs-coll-txt { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px; }
.hs-coll-title { font: 800 1rem/1.2 var(--f-display); }
.hs-coll-chev { flex: none; opacity: .7; transition: transform .2s; }
details[open] > summary .hs-coll-chev { transform: rotate(180deg); }
.hs-coll-body { display: flex; flex-direction: column; gap: 10px; padding: 2px 10px 12px; }
.hs-pcoll { margin: 8px 0 0; padding: 10px 12px; border-radius: 16px; background: color-mix(in srgb, var(--text) 5%, transparent); border: 1px solid var(--line); }
.hs-pcoll > summary .hs-coll-title { flex: 1; font-size: .92rem; }
.hs-pcoll[open] > .pack-grid { margin-top: 10px; }
.hs-pcount { flex: none; padding: 4px 9px; border-radius: 999px; font: 800 .74rem/1 var(--f-display); color: var(--muted); background: color-mix(in srgb, var(--text) 10%, transparent); }
.hs-pcount.on { color: #fff; background: var(--accent, #7548EF); }
.hs-coll-h { margin: 12px 0 6px; font: 800 .7rem/1.2 var(--f-display); letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
@media (prefers-reduced-motion: reduce) { .hs-coll-chev { transition: none; } }
.hs-photo { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 4px 0 2px; }
.hs-photo-cur { width: 56px; height: 56px; flex: none; border-radius: 50%; box-shadow: 0 0 0 3px var(--gold); }
.hs-photo-cur .av { width: 100%; height: 100%; }
.hs-photo-btn { flex: 1 1 140px; display: inline-flex; align-items: center; justify-content: center; gap: 8px; cursor: pointer; }
.hs-photo-note { margin: 2px 0 8px; }
.hs-online-btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; width: 100%; margin-top: 4px; }
.hs-qr { width: min(62vw, 230px); margin: 4px auto 6px; padding: 8px; border-radius: 16px; background: #fff; }
.hs-qr svg { display: block; width: 100%; height: auto; }
.hs-code-big { margin: 6px 0; text-align: center; font: 800 2rem/1 var(--f-display); letter-spacing: .18em; }
.hs-link-row { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px; }
.hs-link { font-size: .78rem; color: var(--muted); word-break: break-all; }
.hs-lobby { max-height: 64vh; overflow-y: auto; }
.hs-lobby-h { margin: 14px 0 6px; font: 800 .74rem/1.2 var(--f-display); letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
.hs-lobby-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
.hs-lobby-list li { display: flex; align-items: center; gap: 10px; font-weight: 700; }
.hs-dot { margin-left: auto; width: 9px; height: 9px; border-radius: 50%; background: var(--mint); box-shadow: 0 0 0 3px color-mix(in srgb, var(--mint) 25%, transparent); }
.hs-lobby-err { color: var(--rose); font-weight: 700; }
.hs-lobby-foot { margin-top: 12px; }
.hs-join { display: flex; flex-direction: column; gap: 10px; padding-bottom: 120px; }
.hs-join-head { display: flex; flex-direction: column; align-items: center; gap: 4px; margin: 14px 0 4px; color: var(--accent, #A78BFA); }
.hs-join-grid { max-height: none; }
.hs-wait { gap: 12px; text-align: center; }
.hs-spin { width: 42px; height: 42px; border-radius: 50%; border: 4px solid color-mix(in srgb, var(--text) 18%, transparent); border-top-color: var(--accent, #A78BFA); animation: hsSpin 1s linear infinite; }
@keyframes hsSpin { to { transform: rotate(360deg); } }
.hs-remote [data-act="quit"] { visibility: hidden; }
.hs-ro .info-row button.review-btn { pointer-events: auto; }
.hs-ro button, .hs-ro input, .hs-ro textarea, .hs-ro [data-act] { pointer-events: none; }
.hs-ro .actionbar { display: none; }
.hs-rv-bar { position: fixed; left: 0; right: 0; bottom: 0; display: flex; justify-content: center; padding: 12px 16px calc(12px + env(safe-area-inset-bottom, 0px)); background: linear-gradient(transparent, var(--bg) 40%); }
.hs-rv-bar .btn { display: inline-flex; align-items: center; gap: 8px; }
.hs-ro .timer-zone, .hs-remote .hs-reroll, .hs-remote .icon-btn[data-hs] { display: none; }
.hs-remote .hs-reroll { visibility: hidden; }
.hs-pick-sec { margin: 18px 0 8px; }
.hs-pick-coll { margin: 0 0 10px; }
.hs-pick-coll > summary .hs-pcount { flex: none; }
.hs-pick-coll > summary .hs-pcount svg { width: 14px; height: 14px; display: block; }
.hs-pick-coll > .pack-grid { padding: 2px 10px 12px; }
.hs-tvbox { margin: 14px 0 4px; border: 1.5px solid color-mix(in srgb, var(--text) 14%, transparent); border-radius: 16px; padding: 0 12px; }
.hs-tvbox > summary { list-style: none; display: flex; align-items: center; gap: 10px; padding: 12px 0; font-weight: 800; cursor: pointer; }
.hs-tvbox > summary::-webkit-details-marker { display: none; }
.hs-tv-on-pill { margin-left: auto; font-size: .72rem; font-weight: 800; padding: 3px 9px; border-radius: 99px; background: color-mix(in srgb, var(--mint) 22%, transparent); color: var(--mint); }
.hs-tv-row { display: flex; gap: 12px; align-items: center; margin: 8px 0; }
.hs-qr.hs-qr-sm { width: 104px; flex: none; margin: 0; }
.hs-tv-col { display: flex; flex-direction: column; gap: 6px; align-items: flex-start; min-width: 0; }
.hs-tv-col .hs-link { word-break: break-all; font-size: .78rem; }
.hs-tv-warn { color: var(--muted); border-left: 3px solid var(--gold); padding-left: 8px; margin: 6px 0 12px; }
html.hs-tv-on, html.hs-tv-on body { overflow: hidden; }
html.hs-tv-on #app > .screen { zoom: var(--hs-tvz, 1); }
.hs-tv .info-row button.review-btn, .hs-tv .hs-rv-bar { display: none !important; }
.hs-tv-idle .hs-tv-ic { color: var(--accent, #A78BFA); }
.hs-tvl { gap: 18px; text-align: center; }
.hs-tvl-grid { display: flex; align-items: center; justify-content: center; gap: 28px; flex-wrap: wrap; }
.hs-qr.hs-tvl-qr { width: 220px; margin: 0; }
.hs-tvl-txt { display: flex; flex-direction: column; align-items: center; gap: 6px; max-width: 300px; }
.hs-tvl-list { list-style: none; margin: 8px 0 0; padding: 0; display: flex; flex-wrap: wrap; justify-content: center; gap: 10px 16px; }
.hs-tvl-list li { display: flex; flex-direction: column; align-items: center; gap: 4px; font-weight: 800; min-width: 64px; position: relative; }
.hs-tvd .hs-tvl-list li { opacity: .5; transition: opacity .3s; }
.hs-tvd .hs-tvl-list li.ok { opacity: 1; }
.hs-tvd-st { position: absolute; top: -4px; right: 4px; width: 22px; height: 22px; border-radius: 50%; display: grid; place-items: center; background: var(--surface, #fff); color: var(--muted); font-size: .8rem; }
.hs-tvd li.ok .hs-tvd-st { background: var(--mint); color: #fff; }
.hs-tvd-st .ico { width: 14px; height: 14px; }
.hs-dsec { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin: 14px 0 0; padding: 12px 14px; border-radius: 16px; background: color-mix(in srgb, var(--text) 6%, transparent); }
.hs-dsec-ctl { display: flex; align-items: center; gap: 10px; }
.hs-dsec-ctl strong { min-width: 48px; text-align: center; font: 800 1.05rem/1 var(--f-display); }
.hs-dsec-ctl .btn { min-width: 40px; font-size: 1.2rem; }
.hs-draw-page { display: flex; flex-direction: column; align-items: center; gap: 10px; padding-bottom: 110px; }
.hs-draw-top { width: min(100%, 440px); display: flex; align-items: center; gap: 12px; }
.hs-draw-left { font: 800 1.7rem/1 var(--f-display); min-width: 2ch; text-align: center; color: var(--gold); }
.hs-draw-bar { flex: 1; height: 10px; border-radius: 99px; background: color-mix(in srgb, var(--text) 12%, transparent); overflow: hidden; }
.hs-draw-bar i { display: block; height: 100%; width: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--rose), var(--gold)); transition: width .2s linear; }
.hs-canvas { width: min(100%, 440px, 58vh); aspect-ratio: 1; height: auto; border-radius: 18px; background: #fff; touch-action: none; box-shadow: 0 6px 0 color-mix(in srgb, var(--accent, #A78BFA) 70%, transparent); cursor: crosshair; }
.hs-draw-tools { width: min(100%, 440px); display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.hs-draw-sp { flex: 1; }
.hs-col { width: 34px; height: 34px; border-radius: 50%; background: var(--c); border: 3px solid color-mix(in srgb, var(--text) 18%, transparent); padding: 0; cursor: pointer; transition: transform .15s; }
.hs-col.on { border-color: var(--text); transform: scale(1.12); }
.hs-gallery { margin: 4px 0 10px; }
.hs-gal-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(96px, 1fr)); gap: 10px; margin-top: 6px; }
.hs-gal-item { margin: 0; display: flex; flex-direction: column; gap: 6px; }
.hs-gal-item img { width: 100%; aspect-ratio: 1; border-radius: 14px; background: #fff; display: block; }
.hs-gal-item figcaption { display: flex; align-items: center; gap: 6px; font-weight: 800; font-size: .88rem; min-width: 0; }
.hs-gal-item figcaption span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.hs-gbtns { display: inline-flex; gap: 7px; align-items: center; flex: none; }
.topbar:has(.hs-gbtns) > .icon-spacer:first-child { width: 91px; }
.topbar:has(.hs-gbtns.one) > .icon-spacer:first-child { width: 42px; }
.topbar:has(.hs-gbtns) { gap: 8px; }
.hs-gbtn { position: relative; width: 42px; height: 42px; border-radius: 14px; border: 0; padding: 0; display: grid; place-items: center; cursor: pointer; overflow: hidden; color: #fff; box-shadow: 0 3px 0 rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.4); transition: transform .15s; -webkit-tap-highlight-color: transparent; }
.hs-gbtn:active { transform: scale(.9); }
.hs-gbtn svg { position: relative; z-index: 1; filter: drop-shadow(0 1px 0 rgba(0,0,0,.2)); }
.hs-gb-noads { background: linear-gradient(140deg, #FF4F8B 0%, #FF7A45 55%, #FFC53D 100%); animation: hsWiggle 7s ease-in-out infinite; }
.hs-gb-shop { background: linear-gradient(140deg, #A855F7 0%, #6D4CFF 55%, #38BDF8 100%); }
.hs-gbtn::after { content: ""; position: absolute; inset: -40%; background: linear-gradient(115deg, transparent 42%, rgba(255,255,255,.6) 50%, transparent 58%); transform: translateX(-75%); animation: hsShine 4s ease-in-out infinite; pointer-events: none; }
.hs-gb-shop::after { animation-delay: 2s; }
.hs-gb-spark { position: absolute; top: 4px; right: 5px; width: 8px; height: 8px; z-index: 2; background: #fff; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); animation: hsTwinkle 2.4s ease-in-out infinite; }
.hs-gbtn.big { width: 96px; height: 96px; border-radius: 28px; box-shadow: 0 6px 0 rgba(0,0,0,.28), inset 0 2px 0 rgba(255,255,255,.4); }
.hs-gbtn.big .hs-gb-spark { width: 16px; height: 16px; top: 9px; right: 10px; }
.hs-noads-hero { display: flex; justify-content: center; margin: 4px 0 12px; }
@keyframes hsShine { 0%, 55% { transform: translateX(-75%); } 80%, 100% { transform: translateX(75%); } }
@keyframes hsWiggle { 0%, 86%, 100% { transform: rotate(0); } 89% { transform: rotate(-9deg) scale(1.07); } 92% { transform: rotate(8deg) scale(1.07); } 95% { transform: rotate(-4deg); } }
@keyframes hsTwinkle { 0%, 100% { transform: scale(.4) rotate(0); opacity: .4; } 50% { transform: scale(1) rotate(45deg); opacity: 1; } }
html.reduce-motion .hs-gbtn, html.reduce-motion .hs-gbtn::after, html.reduce-motion .hs-gb-spark { animation: none; }
.hs-remote .hs-gbtns, .hs-tv .hs-gbtns { visibility: hidden; }
.hs-lwrap { position: relative; display: inline-flex; flex: none; }
.hs-gstack { position: absolute; top: calc(100% + 10px); left: 0; display: flex; flex-direction: column; gap: 10px; z-index: 6; }
[dir="rtl"] .hs-gstack { left: auto; right: 0; }
.hs-gtile { width: 64px; padding: 8px 2px 7px; border-radius: 16px; border: 2px solid var(--line); background: var(--card); display: flex; flex-direction: column; align-items: center; gap: 3px; cursor: pointer; transition: transform .15s; }
.hs-gtile span { font: 800 .64rem/1.1 var(--f-body, inherit); color: var(--text); text-align: center; white-space: nowrap; max-width: 60px; overflow: hidden; text-overflow: ellipsis; }
.hs-gtile:active { transform: scale(.93); }
.hs-gt-noads { color: var(--rose); border-color: color-mix(in srgb, var(--rose) 55%, var(--line)); box-shadow: 3px 3px 0 var(--rose); }
.hs-gt-shop { color: var(--gold); border-color: color-mix(in srgb, var(--gold) 55%, var(--line)); box-shadow: 3px 3px 0 var(--gold); }
.hs-gtile.big { width: 96px; height: 96px; justify-content: center; border-radius: 26px; box-shadow: 5px 5px 0 var(--rose); }
.hs-remote .hs-gstack, .hs-tv .hs-gstack { display: none; }
.hs-hist { display: flex; align-items: flex-end; justify-content: center; gap: 6px; width: 100%; padding: 0 4px; margin-bottom: 2px; }
.hs-hist.many { gap: 3px; }
.hs-hb { flex: 1; max-width: 30px; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 3px; }
.hs-hb b { font: 800 .58rem/1 var(--f-display, inherit); color: var(--text); opacity: .85; white-space: nowrap; }
.hs-bt { height: 40px; width: 100%; display: flex; align-items: flex-end; }
.hs-bar { display: block; width: 100%; height: var(--h); border-radius: 5px 5px 2px 2px; background: var(--rose); opacity: .55; transition: height .3s var(--ease, ease); }
.ip-preset.on .hs-bar { opacity: 1; }
.hs-hb i { font-style: normal; font-size: .64rem; font-weight: 700; color: var(--muted); }
.hs-mode-tag { display: inline-flex; align-items: center; gap: 5px; margin-top: 8px; padding: 4px 10px; border-radius: 99px; font-size: .72rem; font-weight: 800; background: color-mix(in srgb, var(--text) 10%, transparent); color: var(--muted); align-self: flex-start; }
.hs-mode-tag.on { background: color-mix(in srgb, var(--rose) 22%, transparent); color: var(--rose); }
.hs-mode-tag svg, .hs-mode-tag .ico { width: 14px; height: 14px; }
.mode-card.hs-locked { opacity: .78; }
.mode-card.hs-locked .mode-art { filter: grayscale(.5); }
.hs-dlock { display: flex; flex-direction: column; gap: 10px; }
.hs-dlock .mode-art { width: 120px; align-self: center; }
.hs-dlock .btn { display: inline-flex; align-items: center; gap: 8px; }
.hs-dsec-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin: 4px 0 8px; }
.hs-dsec-opt { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 12px 4px; border-radius: 16px; border: 2px solid var(--line); background: var(--card); color: var(--text); cursor: pointer; }
.hs-dsec-opt strong { font: 800 1.5rem/1 var(--f-display); }
.hs-dsec-opt span { font-size: .72rem; color: var(--muted); font-weight: 700; }
.hs-dsec-opt.on { border-color: var(--rose); background: color-mix(in srgb, var(--rose) 16%, var(--card)); box-shadow: 3px 3px 0 var(--rose); }
.hs-cv-wrap { position: relative; width: min(100%, 440px, 46vh); }
.hs-cv-wrap .hs-canvas { width: 100%; }
.hs-go { position: absolute; inset: 0; display: grid; place-items: center; font: 800 6rem/1 var(--f-display); color: var(--accent, #7548EF); background: color-mix(in srgb, #fff 55%, transparent); border-radius: 18px; pointer-events: none; }
.hs-go[hidden] { display: none; }
.hs-go.pop { animation: hsGoPop .5s var(--ease, ease); }
@keyframes hsGoPop { from { transform: scale(1.6); opacity: 0; } to { transform: scale(1); opacity: 1; } }
.hs-draw-left.hot { color: var(--rose); }
.hs-draw-tools, .hs-draw-cols, .hs-draw-opts { width: min(100%, 440px); display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.hs-dt { width: 38px; height: 38px; border-radius: 12px; border: 2px solid var(--line); background: var(--card); color: var(--text); display: grid; place-items: center; padding: 0; cursor: pointer; }
.hs-dt.on { background: var(--accent, #7548EF); border-color: var(--accent, #7548EF); color: #fff; }
.hs-dt svg { width: 20px; height: 20px; }
.hs-draw-tools { justify-content: space-between; }
.hs-draw-sub { width: min(100%, 440px); display: flex; align-items: center; gap: 6px; flex-wrap: wrap; min-height: 38px; }
.hs-draw-sub[hidden] { display: none; }
.hs-chip { height: 32px; padding: 0 12px; border-radius: 99px; border: 2px solid var(--line); background: var(--card); color: var(--text); font-weight: 800; font-size: .76rem; cursor: pointer; }
.hs-chip.on, .hs-dt.hs-sym.on { background: var(--accent, #7548EF); border-color: var(--accent, #7548EF); color: #fff; }
.hs-stamps { display: flex; gap: 4px; overflow-x: auto; width: 100%; padding-bottom: 2px; scrollbar-width: none; }
.hs-stamps::-webkit-scrollbar { display: none; }
.hs-stamp { flex: none; width: 38px; height: 38px; border-radius: 10px; border: 2px solid transparent; background: var(--card); font-size: 1.35rem; line-height: 1; cursor: pointer; padding: 0; }
.hs-stamp.on { border-color: var(--accent, #7548EF); }
.hs-draw-cols { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; justify-items: center; }
.hs-draw-cols .hs-col { width: 30px; height: 30px; border-width: 2px; }
.hs-draw-opts { flex-wrap: nowrap; }
.hs-draw-opts .hs-dt { flex: none; }
.hs-dt:disabled { opacity: .35; cursor: default; }
.hs-col-pick { position: relative; overflow: hidden; background: conic-gradient(#E5484D, #F2B705, #27AE60, #19B5C9, #2F80ED, #9B51E0, #FF6B9E, #E5484D); }
.hs-col-pick.on { background: var(--c); }
.hs-col-pick input { position: absolute; inset: 0; opacity: 0; width: 100%; height: 100%; cursor: pointer; border: 0; padding: 0; }
.hs-size-dot { width: 32px; height: 32px; flex: none; display: grid; place-items: center; }
.hs-size-dot::before { content: ""; width: var(--s, 8px); height: var(--s, 8px); border-radius: 50%; background: var(--c, #151326); box-shadow: 0 0 0 2px color-mix(in srgb, var(--text) 30%, transparent); }
#hs-draw-size { flex: 1; min-width: 60px; accent-color: var(--accent, #7548EF); }
.hs-fill-tg { display: inline-flex; align-items: center; gap: 6px; height: 34px; padding: 0 12px; border-radius: 99px; border: 2px solid var(--line); background: var(--card); color: var(--text); font-weight: 800; font-size: .78rem; cursor: pointer; }
.hs-fill-tg svg { width: 14px; height: 14px; }
.hs-fill-tg.on { background: var(--accent, #7548EF); border-color: var(--accent, #7548EF); color: #fff; }
.hs-fill-tg[hidden] { display: none; }
.hs-draw-page { gap: 8px; padding-bottom: 104px; }
.hs-dprog-art .mode-art { width: 110px; }
.hs-col-bar { flex-direction: column; gap: 8px; }
.hs-gal-item { animation: hsGalIn .45s var(--ease, ease) both; animation-delay: calc(var(--i, 0) * .08s); }
@keyframes hsGalIn { from { transform: translateY(10px) scale(.94); opacity: 0; } to { transform: none; opacity: 1; } }
.hs-tv .hs-gal-grid { grid-template-columns: repeat(auto-fill, minmax(130px, 1fr)); }
.mode-card { position: relative; }
.hs-mwrap { position: relative; display: flex; min-width: 0; }
.hs-mwrap > .mode-card { flex: 1; width: 100%; }
.hs-mhelp { position: absolute; top: 8px; right: 8px; z-index: 3; width: 34px; height: 34px; padding: 0; -webkit-tap-highlight-color: transparent; touch-action: manipulation; border-radius: 50%; display: grid; place-items: center; font: 800 1rem/1 var(--f-display); color: var(--lilac, #A78BFA); background: var(--card); border: 2px solid color-mix(in srgb, var(--lilac, #A78BFA) 45%, var(--line)); cursor: pointer; }
.hs-mhelp:active { transform: scale(.9); }
[dir="rtl"] .hs-mhelp { right: auto; left: 8px; }
.hs-base-tag { position: absolute; top: -9px; left: 12px; z-index: 2; padding: 4px 10px; border-radius: 99px; font: 800 .64rem/1 var(--f-display); letter-spacing: .04em; text-transform: uppercase; color: #fff; background: linear-gradient(135deg, #FF3B5C, #E5484D); box-shadow: 0 3px 0 rgba(0,0,0,.25), 0 0 0 2px var(--bg); }
[dir="rtl"] .hs-base-tag { left: auto; right: 12px; }
.mode-card.hs-base { border-color: color-mix(in srgb, #FF3B5C 55%, var(--line)); }
.mode-grid { padding-top: 6px; }
.hs-mhelp-modal .hs-mrules { margin: 2px 0 8px; }
.hs-mrules { margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; line-height: 1.45; }
[dir="rtl"] .hs-mrules { padding-left: 0; padding-right: 20px; }
.hs-msize { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.hs-msize-opt { display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 14px 8px; border-radius: 16px; border: 2px solid var(--line); background: var(--card); color: var(--text); text-align: center; cursor: pointer; }
.hs-msize-opt strong { font: 800 1.25rem/1 var(--f-display); }
.hs-msize-opt span { font-size: .74rem; color: var(--muted); font-weight: 700; }
.hs-msize-opt em { font-style: normal; font-size: .7rem; color: var(--rose); font-weight: 700; }
.hs-msize-opt.on { border-color: var(--rose); background: color-mix(in srgb, var(--rose) 16%, var(--card)); box-shadow: 3px 3px 0 var(--rose); }
.hs-msize-opt:disabled { opacity: .45; cursor: default; }
.hs-mstep .mode-art, .hs-mwin .mode-art { width: 130px; align-self: center; }
.hs-mcard-page { display: flex; flex-direction: column; align-items: center; padding-top: 8px; }
.hs-mcard { width: min(100%, 420px); display: flex; flex-direction: column; gap: 10px; padding: 18px; border-radius: 22px; background: var(--card); border: 2px solid var(--line); box-shadow: 5px 5px 0 var(--lilac); }
.hs-mcard.wolf { border-color: var(--rose); box-shadow: 5px 5px 0 var(--rose); background: color-mix(in srgb, var(--rose) 10%, var(--card)); }
.hs-mcard-role { display: flex; flex-direction: column; align-items: center; gap: 6px; text-align: center; padding-bottom: 10px; border-bottom: 1.5px dashed var(--line); }
.hs-mcard-role .mode-art { width: 110px; }
.hs-mcard-role strong { font: 800 1.2rem/1.2 var(--f-display); }
.hs-mcard.wolf .hs-mcard-role strong { color: var(--rose); }
.hs-mcard-role b.dead { text-decoration: line-through; opacity: .6; }
.hs-mghosts { margin-top: 16px; display: flex; flex-direction: column; gap: 8px; align-items: flex-start; }
.hs-mghost-list { display: flex; flex-wrap: wrap; gap: 8px 14px; }
.hs-mghost { display: inline-flex; align-items: center; gap: 6px; font-weight: 700; opacity: .65; filter: grayscale(.6); }
.hs-mroles { list-style: none; margin: 8px 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
.hs-mroles li { display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 12px; background: var(--bg-2, rgba(255,255,255,.04)); font-weight: 700; }
.hs-mroles li em { margin-left: auto; font-style: normal; font-size: .76rem; padding: 3px 9px; border-radius: 99px; background: color-mix(in srgb, #7DD3FC 22%, transparent); color: #7DD3FC; }
.hs-mroles li.wolf em { background: color-mix(in srgb, var(--rose) 22%, transparent); color: var(--rose); }
.hs-mroles li.dead span { text-decoration: line-through; opacity: .6; }
.hs-mghost-panel { margin: 16px; padding: 14px; border-radius: 16px; border: 1.5px dashed var(--line); }
.hs-mout { position: relative; display: flex; justify-content: center; margin: 6px 0 4px; }
.hs-mout .stamp { position: absolute; bottom: -6px; }
.hs-mout.wolf .av { box-shadow: 0 0 0 4px var(--rose); }
.hs-mrole { font-weight: 800; color: #7DD3FC; }
.hs-mrole.wolf { color: var(--rose); }
.hs-mtally { list-style: none; margin: 16px 0 0; padding: 0; display: flex; flex-direction: column; gap: 6px; width: 100%; }
.hs-mtally li { display: flex; align-items: center; gap: 10px; padding: 6px 10px; border-radius: 12px; background: var(--bg-2, rgba(255,255,255,.04)); font-weight: 700; }
.hs-mtally li b { margin-left: auto; }
.hs-breath-page { display: flex; flex-direction: column; gap: 10px; padding-bottom: 110px; }
.hs-cd { align-self: center; width: 84px; height: 84px; border-radius: 50%; display: grid; place-items: center; font: 800 2.4rem/1 var(--f-display); color: var(--gold); border: 4px solid currentColor; }
.hs-cd.hot { color: var(--rose); }
.hs-mguess { padding: 12px 14px; border-radius: 14px; background: var(--card); border: 2px solid var(--line); margin: 4px 0 14px; }
.hs-mwin { display: flex; flex-direction: column; align-items: center; gap: 6px; text-align: center; margin-bottom: 14px; }
.hs-mwin.meute h1 { color: var(--rose); }
.hs-mwin.maj h1 { color: #7DD3FC; }
.hs-mpts { list-style: none; margin: 6px 0 10px; padding: 0; display: flex; flex-direction: column; gap: 6px; width: 100%; }
.hs-mpts li { display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 12px; background: var(--card); border: 1.5px solid var(--line); }
.hs-mpts li.wolf { border-color: color-mix(in srgb, var(--rose) 60%, var(--line)); }
.hs-mpts-n { display: flex; flex-direction: column; font-weight: 800; min-width: 0; }
.hs-mpts-n small { font-weight: 700; color: var(--muted); font-size: .72rem; }
.hs-mpts li b { margin-left: auto; font: 800 1rem/1 var(--f-display); white-space: nowrap; }
.hs-mpts li.dead .av { filter: grayscale(.7); opacity: .7; }
.screen.meute.hs-night, .screen.meute .hs-night { }
.hs-mbanner { border-color: var(--rose); }
.hs-mtag { display: inline-block; margin-left: 4px; padding: 1px 8px; border-radius: 99px; font-size: .7rem; font-weight: 800; background: color-mix(in srgb, #7DD3FC 22%, transparent); color: #7DD3FC; vertical-align: middle; }
.hs-mtag.wolf { background: color-mix(in srgb, var(--rose) 22%, transparent); color: var(--rose); }
.count-row:has(.hs-count) { flex-direction: column; align-items: stretch; gap: 10px; }
.hs-count { display: flex; flex-direction: column; gap: 8px; }
.hs-count-top { display: flex; align-items: baseline; gap: 12px; }
.hs-count-n { font: 800 2.6rem/1 var(--f-display); color: var(--text); min-width: 2ch; }
.hs-count-rec { font-weight: 800; color: var(--rose); }
.hs-range { -webkit-appearance: none; appearance: none; width: 100%; height: 14px; border-radius: 99px; background: linear-gradient(90deg, var(--violet, #7548EF) 0 var(--p, 50%), color-mix(in srgb, var(--text) 14%, transparent) var(--p, 50%) 100%); outline: none; margin: 10px 0; }
.hs-range::-webkit-slider-thumb { -webkit-appearance: none; width: 34px; height: 34px; border-radius: 50%; background: #fff; border: 4px solid var(--violet, #7548EF); box-shadow: 0 3px 0 var(--rose); cursor: grab; }
.hs-range::-moz-range-thumb { width: 28px; height: 28px; border-radius: 50%; background: #fff; border: 4px solid var(--violet, #7548EF); box-shadow: 0 3px 0 var(--rose); cursor: grab; }
.hs-count-ends { display: flex; justify-content: space-between; font-size: .75rem; color: var(--muted); font-weight: 700; }
.hs-anon-tg { display: flex; align-items: center; gap: 10px; width: 100%; margin-top: 12px; padding: 12px 14px; border-radius: 16px; border: 2px dashed var(--line); background: transparent; color: var(--text); font-weight: 800; cursor: pointer; }
.hs-anon-tg span:nth-of-type(1) { flex: 1; text-align: left; }
.hs-anon-sw { width: 42px; height: 24px; border-radius: 99px; background: color-mix(in srgb, var(--text) 18%, transparent); position: relative; flex: none; }
.hs-anon-sw::after { content: ""; position: absolute; top: 3px; left: 3px; width: 18px; height: 18px; border-radius: 50%; background: #fff; transition: transform .2s; }
.hs-anon-tg.on { border-style: solid; border-color: var(--violet, #7548EF); }
.hs-anon-tg.on .hs-anon-sw { background: var(--violet, #7548EF); }
.hs-anon-tg.on .hs-anon-sw::after { transform: translateX(18px); }
.hs-rsum { display: flex; flex-direction: column; gap: 8px; margin: 10px 0 18px; }
.hs-rq { display: grid; grid-template-columns: 1fr; gap: 8px; }
.hs-rq .q-card { margin: 0; }
.hs-rwho { display: flex; flex-wrap: wrap; gap: 8px; }
.hs-rp { display: inline-flex; align-items: center; gap: 8px; padding: 6px 12px 6px 6px; border-radius: 99px; background: color-mix(in srgb, var(--rose) 16%, var(--card)); border: 2px solid color-mix(in srgb, var(--rose) 50%, var(--line)); }
.hs-rp strong { display: block; font-size: .9rem; }
.hs-rp small { display: block; font-size: .72rem; color: var(--muted); font-weight: 700; }
.hs-racc { font-weight: 800; margin: 0; }
.hs-rvotes { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
.hs-rvotes li { display: flex; align-items: center; gap: 8px; padding: 6px 10px; border-radius: 12px; background: var(--card); border: 1.5px solid var(--line); font-size: .9rem; }
.hs-rarrow { color: var(--muted); }
.hs-anon { color: var(--lilac, #A78BFA); font-style: normal; font-weight: 800; }
.hs-tl { list-style: none; margin: 0; padding: 0 0 0 14px; border-left: 3px solid var(--line); display: flex; flex-direction: column; gap: 10px; }
.hs-tl li { position: relative; }
.hs-tl li::before { content: ""; position: absolute; left: -22px; top: 4px; width: 13px; height: 13px; border-radius: 50%; background: var(--violet, #7548EF); border: 3px solid var(--bg); }
.hs-tl li p { margin: 2px 0 0; }
.home-actions { display: flex; flex-direction: column; gap: 10px; }
.hs-play3 { display: flex; flex-direction: column; gap: 10px; }
.hs-play { display: flex; align-items: center; gap: 14px; width: 100%; padding: 14px 16px; border-radius: 20px; border: 2px solid var(--line); background: var(--card); color: var(--text); text-align: left; cursor: pointer; position: relative; box-shadow: 4px 4px 0 var(--lilac, #A78BFA); }
.hs-play.big { background: var(--violet, #7548EF); border-color: var(--violet, #7548EF); color: #fff; box-shadow: 4px 4px 0 var(--rose); }
.hs-play:disabled { opacity: .55; cursor: default; box-shadow: none; }
.hs-play-ic { width: 44px; height: 44px; border-radius: 14px; display: grid; place-items: center; background: color-mix(in srgb, currentColor 14%, transparent); flex: none; }
.hs-play-t { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.hs-play-t strong { font: 800 1.05rem/1.2 var(--f-display); }
.hs-play-t small { font-size: .78rem; opacity: .8; font-weight: 600; }
.hs-play .hs-soon-tag { position: absolute; top: 8px; right: 10px; }
.hs-demo-btn { display: flex; align-items: center; gap: 10px; width: 100%; padding: 10px 14px; border-radius: 16px; border: 2px dashed color-mix(in srgb, var(--gold) 60%, var(--line)); background: transparent; color: var(--text); font-weight: 800; cursor: pointer; }
.hs-demo-btn svg { color: var(--gold); flex: none; }
.hs-demo-btn small { margin-left: auto; font-weight: 700; color: var(--muted); font-size: .72rem; }
.hs-demo-btn.sm { margin-bottom: 12px; }
.hs-demo-page { display: flex; flex-direction: column; gap: 14px; padding-bottom: 120px; }
.hs-dpbar { display: grid; grid-template-columns: repeat(var(--n, 7), 1fr); gap: 5px; }
.hs-dpbar span { height: 6px; border-radius: 99px; background: color-mix(in srgb, var(--text) 14%, transparent); }
.hs-dpbar span.done { background: var(--violet, #7548EF); }
.hs-dpbar span.now { background: linear-gradient(90deg, var(--violet, #7548EF), var(--rose)); }
.hs-dstepl { margin: -6px 0 0; font-size: .78rem; color: var(--muted); font-weight: 700; }
.hs-dstepl strong { color: var(--text); }
.hs-demo .center { text-align: center; }
.hs-dtable { position: relative; width: min(260px, 70vw); aspect-ratio: 1; margin: 4px auto 0; border-radius: 50%; background: radial-gradient(circle, color-mix(in srgb, var(--violet, #7548EF) 26%, transparent) 0 44%, transparent 45%), radial-gradient(circle, color-mix(in srgb, var(--text) 6%, transparent) 0 70%, transparent 71%); }
.hs-dtable-mid { position: absolute; inset: 31%; display: grid; place-items: center; }
.hs-dtable-card { width: 62%; transform: rotate(-8deg); filter: drop-shadow(0 6px 0 rgba(0,0,0,.25)); animation: hsDFloat 3s ease-in-out infinite; }
.hs-dseat { position: absolute; display: flex; flex-direction: column; align-items: center; gap: 2px; font-weight: 800; font-size: .78rem; transform: translate(-50%, -50%); }
.hs-dseat.s0 { left: 50%; top: 88%; } .hs-dseat.s1 { left: 12%; top: 50%; } .hs-dseat.s2 { left: 50%; top: 12%; } .hs-dseat.s3 { left: 88%; top: 50%; }
.hs-dseat.s0 span { color: var(--gold); }
@keyframes hsDFloat { 0%, 100% { transform: rotate(-8deg) translateY(0); } 50% { transform: rotate(-4deg) translateY(-6px); } }
.hs-dflow { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.hs-dflow li { display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 12px 6px; border-radius: 18px; background: var(--card); border: 2px solid var(--line); text-align: center; font-weight: 700; font-size: .8rem; line-height: 1.25; }
.hs-dflow b { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 50%; background: var(--violet, #7548EF); color: #fff; font: 800 .95rem/1 var(--f-display); box-shadow: 0 3px 0 var(--rose); }
.hs-coach-old { display: flex; gap: 10px; align-items: flex-start; padding: 12px 14px; border-radius: 18px; background: color-mix(in srgb, var(--gold) 13%, var(--card)); border: 2px solid color-mix(in srgb, var(--gold) 45%, transparent); }
.hs-coach p { margin: 0; font-weight: 600; line-height: 1.4; }
.hs-coach-ic { flex: none; display: grid; place-items: center; width: 30px; height: 30px; border-radius: 50%; background: var(--gold); color: #1b1530; }
.hs-coach-ic .ico { width: 18px; height: 18px; }
.hs-dcard { display: grid; place-items: center; padding: 6px 0; }
.hs-dcard .card3d { width: min(300px, 78vw); }
.hs-chat { display: flex; flex-direction: column; gap: 10px; }
.hs-bub { display: flex; align-items: flex-end; gap: 8px; max-width: 88%; }
.hs-bub.me { align-self: flex-end; flex-direction: row-reverse; }
.hs-bub-b { display: flex; flex-direction: column; gap: 2px; padding: 9px 13px; border-radius: 18px 18px 18px 6px; background: var(--card); border: 2px solid var(--line); }
.hs-bub.me .hs-bub-b { border-radius: 18px 18px 6px 18px; background: color-mix(in srgb, var(--violet, #7548EF) 30%, var(--card)); border-color: var(--violet, #7548EF); }
.hs-bub-n { font-size: .7rem; font-weight: 800; color: var(--muted); }
.hs-bub-t { font-weight: 800; font-size: 1rem; }
.hs-chat.talk .hs-bub-t { font-weight: 600; font-style: italic; }
.hs-bub.done { opacity: .8; } .hs-bub.done .hs-bub-t { font-size: .9rem; }
.hs-sep { display: flex; align-items: center; gap: 10px; color: var(--rose); font: 800 .72rem/1 var(--f-display); text-transform: uppercase; letter-spacing: .08em; }
.hs-sep::before, .hs-sep::after { content: ""; flex: 1; height: 2px; background: color-mix(in srgb, var(--rose) 35%, transparent); }
.pop { animation: hsDPop .45s cubic-bezier(.2, 1.4, .4, 1) both; animation-delay: var(--d, 0s); }
.hs-late { display: flex; flex-direction: column; gap: 12px; animation: hsDFade .4s ease both; animation-delay: var(--d, 0s); }
@keyframes hsDPop { from { opacity: 0; transform: translateY(10px) scale(.92); } to { opacity: 1; transform: none; } }
@keyframes hsDFade { from { opacity: 0; transform: translateY(8px); visibility: hidden; } to { opacity: 1; transform: none; visibility: visible; } }
html.reduce-motion .pop, html.reduce-motion .hs-late, html.reduce-motion .hs-dtable-card { animation: none; }
@media (prefers-reduced-motion: reduce) { .pop, .hs-late, .hs-dtable-card { animation: none; } }
.hs-dch { display: flex; flex-direction: column; gap: 8px; }
.hs-dch-b { display: flex; align-items: center; gap: 10px; width: 100%; padding: 12px 14px; border-radius: 18px; border: 2px solid var(--violet, #7548EF); background: color-mix(in srgb, var(--violet, #7548EF) 16%, var(--card)); color: var(--text); font: 800 1rem/1.2 inherit; text-align: left; cursor: pointer; box-shadow: 0 4px 0 color-mix(in srgb, var(--violet, #7548EF) 55%, #000); transition: transform .1s; }
.hs-dch-b:active { transform: translateY(3px); box-shadow: 0 1px 0 color-mix(in srgb, var(--violet, #7548EF) 55%, #000); }
.hs-dres { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 6px; padding: 18px 14px; border-radius: 24px; border: 2px solid var(--line); }
.hs-dres.win { background: radial-gradient(circle at 50% 0, color-mix(in srgb, var(--gold) 26%, transparent), transparent 70%), var(--card); border-color: var(--gold); }
.hs-dres.lose { background: radial-gradient(circle at 50% 0, color-mix(in srgb, var(--rose) 24%, transparent), transparent 70%), var(--card); border-color: var(--rose); }
.hs-dres .h-display { margin: 4px 0 0; } .hs-dres .lead { margin: 0; }
.hs-dres-av { position: relative; }
.hs-dstamp { position: absolute; left: 50%; bottom: -6px; transform: translateX(-50%) rotate(-8deg); white-space: nowrap; padding: 3px 10px; border-radius: 8px; background: var(--rose); color: #fff; font: 800 .7rem/1.2 var(--f-display); text-transform: uppercase; box-shadow: 0 3px 0 rgba(0,0,0,.3); animation: hsDStamp .5s .3s cubic-bezier(.2, 1.6, .4, 1) both; }
@keyframes hsDStamp { from { opacity: 0; transform: translateX(-50%) rotate(-8deg) scale(2.4); } to { opacity: 1; transform: translateX(-50%) rotate(-8deg) scale(1); } }
.hs-dvotes { gap: 8px; }
.hs-dvl { display: flex; align-items: center; gap: 8px; font-weight: 700; }
.hs-dvl-n { min-width: 3.2em; } .hs-dvl-ar { color: var(--muted); }
.hs-dvl-ok { margin-left: auto; display: grid; place-items: center; width: 24px; height: 24px; border-radius: 50%; font-weight: 900; font-size: .85rem; }
.hs-dvl-ok.y { background: color-mix(in srgb, #2ECC8F 28%, transparent); color: #2ECC8F; }
.hs-dvl-ok.n { background: color-mix(in srgb, var(--rose) 24%, transparent); color: var(--rose); }
.hs-dscores .score-row { position: relative; }
.hs-dscores .hs-dme { border-color: var(--gold); box-shadow: 0 0 0 2px color-mix(in srgb, var(--gold) 40%, transparent); }
.hs-drank { flex: none; width: 22px; font: 800 1rem/1 var(--f-display); color: var(--muted); text-align: center; }
.hs-drules ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }
.hs-drules li { display: flex; align-items: center; gap: 10px; font-weight: 600; line-height: 1.3; }
.hs-drules li b { flex: none; display: grid; place-items: center; min-width: 42px; height: 30px; border-radius: 10px; background: color-mix(in srgb, var(--gold) 18%, var(--card)); color: var(--gold); font: 800 .95rem/1 var(--f-display); }
.hs-drules li b .ico { width: 18px; height: 18px; }
.hs-dend { display: flex; flex-direction: column; gap: 6px; width: 100%; }
.hs-recap { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.hs-recap-i { display: flex; align-items: center; gap: 6px; padding: 6px 8px; border-radius: 12px; background: var(--card); border: 1.5px solid var(--line); font-weight: 800; font-size: .78rem; line-height: 1.2; min-width: 0; }
.hs-recap-i.me { border-color: var(--violet, #7548EF); }
.hs-recap-i span { display: flex; flex-direction: column; min-width: 0; }
.hs-recap-i small { font-size: .62rem; color: var(--muted); }
.hs-count-u { font-weight: 800; color: var(--muted); }
.hs-play:has(.hs-soon-tag) .hs-play-t { padding-right: 58px; }
.hs-count-rec { margin-left: auto; text-align: right; }
/* v9.6 : jauge des joueurs */
.hs-cnt { display: flex; flex-direction: column; gap: 12px; padding: 16px; border-radius: 24px; background: radial-gradient(120% 90% at 50% 0, color-mix(in srgb, var(--violet, #7548EF) 22%, transparent), transparent 70%), var(--card); border: 2px solid var(--line); margin-bottom: 14px; }
.hs-cnt-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.hs-cnt-b { flex: none; width: 52px; height: 52px; border-radius: 18px; border: 0; display: grid; place-items: center; background: color-mix(in srgb, var(--text) 10%, var(--card)); color: var(--text); box-shadow: 0 4px 0 color-mix(in srgb, #000 35%, var(--card)); cursor: pointer; transition: transform .1s; }
.hs-cnt-b svg { width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 3; stroke-linecap: round; }
.hs-cnt-b:active { transform: translateY(3px); box-shadow: 0 1px 0 color-mix(in srgb, #000 35%, var(--card)); }
.hs-cnt-b:disabled { opacity: .35; cursor: default; }
.hs-cnt-mid { display: flex; flex-direction: column; align-items: center; line-height: 1; }
.hs-cnt-n { font: 800 3.4rem/1 var(--f-display); background: linear-gradient(180deg, #fff, color-mix(in srgb, var(--violet, #7548EF) 40%, #fff)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.hs-cnt-u { margin-top: 4px; font-weight: 800; font-size: .8rem; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }
.hs-cnt-track .hs-range { margin: 4px 0 6px; }
.hs-cnt-ends { display: flex; justify-content: space-between; font-size: .72rem; color: var(--muted); font-weight: 700; }
.hs-cnt-foot { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
.hs-cnt-dots { display: flex; flex-wrap: wrap; gap: 4px; max-width: 60%; }
.hs-cnt-dots i { width: 12px; height: 12px; border-radius: 50%; background: #7DD3FC; box-shadow: inset 0 -2px 0 rgba(0,0,0,.18); }
.hs-cnt-dots i.in { background: transparent; border: 3px solid var(--rose); box-shadow: none; }
.hs-cnt-rec { padding: 5px 10px; border-radius: 99px; background: color-mix(in srgb, var(--rose) 16%, transparent); color: var(--rose); font-weight: 800; font-size: .8rem; }
/* v9.6 : jauge du temps de dessin */
.hs-tsl { display: flex; flex-direction: column; gap: 6px; }
.hs-tsl-top { display: flex; align-items: center; gap: 10px; }
.hs-tsl-ic { display: grid; place-items: center; width: 40px; height: 40px; border-radius: 14px; background: color-mix(in srgb, var(--gold) 18%, var(--card)); color: var(--gold); }
.hs-tsl-v { font: 800 2rem/1 var(--f-display); }
.hs-tsl-hint { margin-left: auto; font-weight: 800; font-size: .78rem; color: var(--gold); text-align: right; }
.hs-tsl-ticks { position: relative; height: 30px; margin: 0 13px; }
.hs-tsl-ticks i { position: absolute; left: var(--x); top: 0; width: 6px; height: 6px; margin-left: -3px; border-radius: 50%; background: color-mix(in srgb, var(--text) 25%, transparent); }
.hs-tsl-ticks i.on { background: var(--violet, #7548EF); }
.hs-tsl-ticks b { position: absolute; left: var(--x); top: 10px; transform: translateX(-50%); white-space: nowrap; font-size: .68rem; font-weight: 700; color: var(--muted); }
.hs-tsl-ticks b:first-of-type { transform: none; margin-left: -6px; } .hs-tsl-ticks b:last-of-type { transform: translateX(-100%); margin-left: 6px; }
/* v9.6 : pinceaux en icônes, temps écoulé */
.hs-brush.b-neon svg { filter: drop-shadow(0 0 3px #FF6B9E) drop-shadow(0 0 6px #9B51E0); }
.hs-brush.b-surligneur svg path:last-child { stroke: #F2B705; opacity: 1; }
.hs-timeup { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; border-radius: inherit; background: color-mix(in srgb, #151326 72%, transparent); color: #fff; z-index: 5; animation: hsTUbg .3s ease both; }
.hs-timeup strong { font: 800 2rem/1.1 var(--f-display); text-transform: uppercase; color: #fff; text-shadow: 0 4px 0 var(--rose); animation: hsTUpop .6s cubic-bezier(.2, 1.6, .4, 1) both; text-align: center; padding: 0 10px; }
.hs-timeup-ic { display: grid; place-items: center; width: 64px; height: 64px; border-radius: 50%; background: var(--rose); animation: hsTUshake .6s ease .15s both; }
.hs-timeup-ic svg { width: 36px; height: 36px; }
.hs-cv-wrap { position: relative; }
@keyframes hsTUbg { from { opacity: 0; } to { opacity: 1; } }
@keyframes hsTUpop { from { opacity: 0; transform: scale(2.2) rotate(-6deg); } to { opacity: 1; transform: none; } }
@keyframes hsTUshake { 0%, 100% { transform: rotate(0); } 20% { transform: rotate(-14deg); } 40% { transform: rotate(12deg); } 60% { transform: rotate(-8deg); } 80% { transform: rotate(5deg); } }
html.reduce-motion .hs-timeup, html.reduce-motion .hs-timeup strong, html.reduce-motion .hs-timeup-ic { animation: none; }
/* v9.6 : vernissage du mode Dessin */
.hs-vern { display: flex; flex-direction: column; gap: 12px; margin-bottom: 16px; }
.hs-vern-head { display: flex; align-items: center; gap: 12px; }
.hs-vern-head .h-sec { margin: 0; }
.hs-vern-ic { display: grid; place-items: center; width: 44px; height: 44px; border-radius: 14px; background: color-mix(in srgb, var(--gold) 20%, var(--card)); color: var(--gold); flex: none; }
.hs-vern-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
.hs-frame { position: relative; display: flex; flex-direction: column; gap: 8px; padding: 8px 8px 10px; border-radius: 16px; border: 0; background: #F7F2E8; color: #151326; text-align: left; cursor: zoom-in; box-shadow: 0 6px 0 rgba(0,0,0,.25), inset 0 0 0 4px #E3D3B4; transform: rotate(calc((var(--i) - .5) * 1.2deg)); animation: hsDPop .5s cubic-bezier(.2, 1.4, .4, 1) both; animation-delay: calc(var(--i) * .12s); }
.hs-frame:nth-child(even) { transform: rotate(1.4deg); }
.hs-frame.intr { box-shadow: 0 6px 0 rgba(0,0,0,.25), inset 0 0 0 4px var(--rose), 0 0 0 3px color-mix(in srgb, var(--rose) 45%, transparent); }
.hs-frame-pic { position: relative; display: block; aspect-ratio: 1; border-radius: 8px; overflow: hidden; background: #fff; }
.hs-frame-pic img, .hs-frame-pic svg { width: 100%; height: 100%; object-fit: cover; display: block; }
.hs-frame-none { display: grid; place-items: center; height: 100%; color: #8A8799; font-weight: 700; font-size: .8rem; text-align: center; padding: 8px; }
.hs-frame-stamp { position: absolute; right: 6px; bottom: 8px; transform: rotate(-10deg); padding: 2px 8px; border: 3px solid var(--rose); border-radius: 8px; color: var(--rose); background: rgba(255,255,255,.85); font: 800 .7rem/1.2 var(--f-display); text-transform: uppercase; }
.hs-frame-cap { display: flex; align-items: center; gap: 6px; font-size: .85rem; min-width: 0; }
.hs-frame-cap strong { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.hs-frame-v { margin-left: auto; font-size: .7rem; font-weight: 800; color: #8A8799; white-space: nowrap; }
.hs-frame-team { position: absolute; top: -8px; left: 50%; transform: translateX(-50%); padding: 2px 10px; border-radius: 99px; font: 800 .62rem/1.4 var(--f-display); text-transform: uppercase; white-space: nowrap; background: #7DD3FC; color: #151326; box-shadow: 0 2px 0 rgba(0,0,0,.25); }
.hs-frame.intr .hs-frame-team { background: var(--rose); color: #fff; }
.hs-zoom { margin: 0 0 12px; display: flex; flex-direction: column; gap: 8px; align-items: center; }
.hs-zoom img { width: 100%; max-width: 420px; border-radius: 14px; background: #fff; }
.hs-zoom figcaption { font-weight: 800; }
/* v9.6 : fin de partie La Meute */
.hs-msky { position: relative; overflow: hidden; display: flex; flex-direction: column; align-items: center; text-align: center; gap: 4px; padding: 18px 14px 20px; border-radius: 26px; margin-bottom: 16px; }
.hs-msky.meute { background: radial-gradient(circle at 78% 18%, rgba(255,230,160,.25), transparent 30%), linear-gradient(180deg, #0B0920, #2A1640 70%, #4A1838); }
.hs-msky.maj { background: radial-gradient(circle at 50% 72%, rgba(255,201,77,.45), transparent 45%), linear-gradient(180deg, #2C4A8C, #E07A5F 75%, #F2B705); }
.hs-msky-stars { position: absolute; inset: 0; background-image: radial-gradient(1.5px 1.5px at 12% 20%, #fff, transparent), radial-gradient(1px 1px at 30% 10%, #fff, transparent), radial-gradient(1.5px 1.5px at 55% 26%, #fff, transparent), radial-gradient(1px 1px at 70% 8%, #fff, transparent), radial-gradient(1.5px 1.5px at 88% 34%, #fff, transparent), radial-gradient(1px 1px at 20% 44%, #fff, transparent), radial-gradient(1px 1px at 92% 12%, #fff, transparent); animation: hsTwinkleBg 3s ease-in-out infinite alternate; pointer-events: none; }
.hs-msky.maj .hs-msky-stars { opacity: .25; }
@keyframes hsTwinkleBg { from { opacity: .5; } to { opacity: 1; } }
.hs-msky .mode-art { position: relative; width: 150px; }
.hs-msky .h-display { position: relative; margin: 4px 0 0; color: #fff; text-shadow: 0 4px 0 rgba(0,0,0,.3); }
.hs-msky .lead { position: relative; margin: 0; color: rgba(255,255,255,.85); }
.hs-mcamp { display: flex; flex-direction: column; gap: 10px; padding: 14px; border-radius: 22px; margin-bottom: 12px; border: 2px solid var(--line); background: var(--card); }
.hs-mcamp.wolf { background: linear-gradient(180deg, color-mix(in srgb, #4A1838 55%, var(--card)), var(--card)); }
.hs-mcamp.vill { background: linear-gradient(180deg, color-mix(in srgb, #2C4A8C 45%, var(--card)), var(--card)); }
.hs-mcamp.won { border-color: var(--gold); box-shadow: 0 0 0 2px color-mix(in srgb, var(--gold) 35%, transparent); }
.hs-mcamp-h { display: flex; align-items: center; gap: 8px; margin: 0; font: 800 .95rem/1 var(--f-display); text-transform: uppercase; letter-spacing: .04em; }
.hs-mcamp-h svg { width: 20px; height: 20px; color: var(--gold); }
.hs-mcamp.wolf .hs-mcamp-h svg { color: #FFE6A0; }
.hs-mcamp-h em { margin-left: auto; font-style: normal; padding: 3px 10px; border-radius: 99px; background: var(--gold); color: #1b1530; font-size: .7rem; }
.hs-mcs { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(96px, 1fr)); gap: 10px; }
.hs-mc { display: flex; flex-direction: column; align-items: center; gap: 3px; text-align: center; padding: 10px 6px; border-radius: 16px; background: color-mix(in srgb, #000 18%, transparent); animation: hsDPop .45s cubic-bezier(.2, 1.4, .4, 1) both; animation-delay: calc(var(--i) * .1s); }
.hs-mc strong { font-size: .9rem; } .hs-mc small { font-size: .68rem; color: var(--muted); font-weight: 700; line-height: 1.2; } .hs-mc b { font: 800 .85rem/1 var(--f-display); color: var(--gold); margin-top: 2px; }
.hs-mc-av { position: relative; display: inline-flex; padding-top: 6px; }
.hs-ears { position: absolute; top: -2px; left: 50%; width: 46px; transform: translateX(-50%); fill: #2A1640; stroke: var(--rose); stroke-width: 2; stroke-linejoin: round; z-index: 2; }
.hs-mc.wolf .hs-mc-av .av { box-shadow: 0 0 0 3px var(--rose); border-radius: 50%; }
.hs-mc.dead .hs-mc-av .av { filter: grayscale(1) brightness(.75); opacity: .7; }
.hs-mc-ghost { position: absolute; right: -4px; bottom: -2px; display: grid; place-items: center; width: 22px; height: 22px; border-radius: 50%; background: #151326; border: 2px solid var(--line); color: #fff; font-size: .7rem; font-weight: 900; z-index: 3; }
.hs-mc-ghost svg { width: 13px; height: 13px; color: #FFE6A0; }
.hs-mrule { margin: 0 0 14px; }
.hs-mtl { list-style: none; margin: 0 0 12px; padding: 0; display: flex; flex-direction: column; gap: 8px; }
.hs-mtl li { display: flex; gap: 10px; padding: 10px 12px; border-radius: 16px; border: 1.5px solid var(--line); }
.hs-mtl li.night { background: linear-gradient(90deg, #120E2A, color-mix(in srgb, #2A1640 60%, var(--card))); }
.hs-mtl li.day { background: linear-gradient(90deg, color-mix(in srgb, #F2B705 14%, var(--card)), var(--card)); }
.hs-mtl-ic { flex: none; display: grid; place-items: center; width: 30px; height: 30px; border-radius: 50%; background: color-mix(in srgb, #000 25%, transparent); }
.hs-mtl-ic svg { width: 18px; height: 18px; } .hs-mtl li.night .hs-mtl-ic { color: #FFE6A0; } .hs-mtl li.day .hs-mtl-ic { color: var(--gold); }
.hs-mtl li p { margin: 3px 0 0; }
html.reduce-motion .hs-mc, html.reduce-motion .hs-frame, html.reduce-motion .hs-msky-stars { animation: none; }
/* v9.6 : exemples par mode */
.hs-dintro { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 0; }
.hs-dintro-art .mode-art { width: 96px; height: auto; }
.hs-dintro .eyebrow { margin: 4px 0 0; } .hs-dintro .h-title { margin: 0; }
.hs-dtable.five .hs-dseat.s0 { left: 50%; top: 90%; } .hs-dtable.five .hs-dseat.s1 { left: 10%; top: 62%; } .hs-dtable.five .hs-dseat.s2 { left: 26%; top: 14%; } .hs-dtable.five .hs-dseat.s3 { left: 74%; top: 14%; } .hs-dtable.five .hs-dseat.s4 { left: 90%; top: 62%; }
.hs-dseat .hearts { font-size: .6rem; }
.hs-drules2 { margin: 0; }
.hs-dteam { display: inline-flex; align-items: center; gap: 6px; align-self: center; padding: 4px 10px; border-radius: 99px; background: color-mix(in srgb, #7DD3FC 22%, transparent); color: #7DD3FC; font-weight: 800; font-size: .78rem; }
.hs-dteam svg { width: 16px; height: 16px; }
.hs-dcd { display: flex; align-items: center; gap: 10px; padding: 8px 12px; border-radius: 16px; background: color-mix(in srgb, var(--rose) 14%, var(--card)); border: 2px solid color-mix(in srgb, var(--rose) 45%, transparent); }
.hs-dcd > span:first-child { font: 800 1.6rem/1 var(--f-display); min-width: 2ch; text-align: center; }
.hs-dcd > span.hot { color: var(--rose); animation: hsTUshake .5s ease; }
.hs-dcd-t { flex: 1; height: 10px; border-radius: 99px; background: color-mix(in srgb, var(--text) 12%, transparent); overflow: hidden; }
.hs-dcd-t i { display: block; height: 100%; width: 100%; background: linear-gradient(90deg, var(--rose), var(--gold)); border-radius: inherit; }
.hs-dlead { margin: 0 0 -6px; }
.hs-dhid { display: flex; align-items: center; gap: 10px; margin: 0; padding: 10px 12px; border-radius: 16px; background: color-mix(in srgb, var(--text) 8%, var(--card)); border: 2px dashed var(--line); font-weight: 700; }
.hs-dhid svg { flex: none; color: var(--muted); }
.vote-card.none { justify-content: center; }
.hs-dnone { display: grid; place-items: center; width: 48px; height: 48px; border-radius: 50%; border: 3px dashed var(--muted); font: 800 1.4rem/1 var(--f-display); color: var(--muted); }
.hs-dthumb { display: block; width: 72px; height: 72px; border-radius: 10px; overflow: hidden; background: #fff; }
.hs-dthumb img, .hs-dthumb svg { width: 100%; height: 100%; object-fit: cover; display: block; }
.hs-dgal-g { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }
.hs-dgal-g figure { margin: 0; padding: 6px; border-radius: 14px; background: #F7F2E8; color: #151326; box-shadow: 0 4px 0 rgba(0,0,0,.25); }
.hs-dgal-g svg, .hs-dgal-g img { display: block; width: 100%; aspect-ratio: 1; border-radius: 8px; background: #fff; object-fit: cover; }
.hs-dgal-g .hs-frame-none { aspect-ratio: 1; height: auto; background: #fff; border-radius: 8px; }
.hs-dgal-g figcaption { display: flex; align-items: center; gap: 6px; padding-top: 6px; font-weight: 800; font-size: .8rem; }
.hs-ddraw { display: flex; flex-direction: column; gap: 10px; }
.hs-ddraw .hs-canvas { width: 100%; aspect-ratio: 1; border-radius: 18px; background: #fff; touch-action: none; display: block; }
.hs-dd-cols { display: flex; justify-content: center; gap: 10px; }
.hs-dark .page { background: radial-gradient(120% 60% at 50% 0, #2A1640, transparent 70%); }
.hs-dnight { display: flex; flex-direction: column; align-items: center; gap: 6px; }
.hs-dnight .h-title, .hs-dnight .lead { margin: 0; }
.hs-dnight-sky svg { width: 64px; height: 64px; color: #FFE6A0; filter: drop-shadow(0 0 16px rgba(255,230,160,.6)); animation: hsDFloat2 4s ease-in-out infinite; }
@keyframes hsDFloat2 { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
.hs-dnight-seats { display: flex; gap: 6px; margin: 8px 0; }
.hs-dns { position: relative; display: inline-flex; animation: hsDNs 2.4s ease-in-out infinite; animation-delay: calc(var(--i) * .35s); }
.hs-dns .av { filter: brightness(.35) saturate(.4); }
.hs-dns i { position: absolute; inset: 0; display: grid; place-items: center; font: 800 1.2rem/1 var(--f-display); font-style: normal; color: #9BE89B; }
@keyframes hsDNs { 0%, 100% { transform: none; } 50% { transform: translateY(-4px); } }
.hs-dmorn { display: flex; flex-direction: column; align-items: center; gap: 6px; }
.hs-dmorn .h-title, .hs-dmorn .lead { margin: 0; }
.hs-dmorn-art .mode-art { width: 120px; }
.hs-dghost { display: flex; flex-direction: column; align-items: center; gap: 4px; margin-top: 6px; }
.hs-dghost .av { filter: grayscale(1); opacity: .55; animation: hsDFloat2 3s ease-in-out infinite; }
.hs-dres.wolf { background: radial-gradient(circle at 50% 0, color-mix(in srgb, #9B51E0 30%, transparent), transparent 70%), var(--card); border-color: #9B51E0; }
.hs-dbreath p { margin: 0; }
.hs-dguess { font-weight: 800; font-style: italic; }
.hs-dko { color: var(--rose); font-weight: 800; }
.hs-dlives { display: flex; align-items: center; gap: 8px; justify-content: center; margin: 4px 0 0; }
.hs-dlives .lost, .hs-dscores .lost { color: var(--rose); font-weight: 800; font-size: .8rem; }
.hs-dvt { margin: 0; }
.hs-dmodes { display: flex; flex-direction: column; gap: 8px; margin-top: 6px; }
.hs-dmodes-g { display: grid; grid-template-columns: repeat(auto-fill, minmax(96px, 1fr)); gap: 8px; }
.hs-dmode { display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 8px 6px 10px; border-radius: 16px; border: 2px solid var(--line); background: var(--card); color: var(--text); font-weight: 800; font-size: .78rem; cursor: pointer; }
.hs-dmode-art .mode-art { width: 64px; height: auto; }
.hs-dmode:active { transform: translateY(2px); }
html.reduce-motion .hs-dns, html.reduce-motion .hs-dghost .av, html.reduce-motion .hs-dnight-sky svg { animation: none; }
/* v9.7 : jauge des joueurs (style de l'app) */
.hs-cnt3 { margin-bottom: 14px; }
.hs-cnt3 .count-row { padding: 0; }
.hs-cnt3 .hs-range { margin: 4px 0; }
.hs-cnt-bar { grid-template-columns: repeat(auto-fill, minmax(30px, 1fr)); }
.hs-cnt-bar .cp-cell { animation: hsDPop .35s cubic-bezier(.2, 1.4, .4, 1) both; }
.hs-cnt-bar .cp-cell.ring::after { content: '?'; position: absolute; inset: 0; display: grid; place-items: center; font: 800 .85rem var(--f-display); color: var(--c); }
html.reduce-motion .hs-cnt-bar .cp-cell { animation: none; }
/* v9.7 : explications en boutons */
details.hs-coach { display: block; padding: 0; border: 0; background: none; }
details.hs-coach > summary { list-style: none; }
details.hs-coach > summary::-webkit-details-marker, .hs-rules-d > summary::-webkit-details-marker { display: none; }
.hs-coach-btn { display: inline-flex; align-items: center; gap: 8px; padding: 6px 14px 6px 6px; border-radius: 99px; background: color-mix(in srgb, var(--gold) 16%, var(--card)); border: 2px solid color-mix(in srgb, var(--gold) 50%, transparent); font-weight: 800; font-size: .85rem; cursor: pointer; color: var(--text); }
.hs-coach-ic { flex: none; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--gold); color: #1b1530; }
.hs-coach-ic .ico { width: 16px; height: 16px; }
details.hs-coach[open] .hs-coach-btn { border-radius: 16px 16px 4px 16px; }
details.hs-coach p { margin: 8px 0 0; padding: 12px 14px; border-radius: 4px 16px 16px 16px; background: color-mix(in srgb, var(--gold) 12%, var(--card)); border: 2px solid color-mix(in srgb, var(--gold) 40%, transparent); font-weight: 600; line-height: 1.4; animation: hsDPop .3s ease both; }
.hs-rules-d { display: flex; flex-direction: column; gap: 10px; }
.hs-rules-d > summary { list-style: none; display: inline-flex; align-items: center; justify-content: center; gap: 8px; cursor: pointer; width: 100%; }
.hs-rules-d > summary .ico { width: 20px; height: 20px; }
.hs-rules-d[open] > summary { opacity: .85; }
.hs-rules-ol { margin: 0; padding: 0; list-style: none; counter-reset: hsr; display: flex; flex-direction: column; gap: 8px; }
.hs-rules-ol li { counter-increment: hsr; display: flex; gap: 10px; align-items: flex-start; padding: 10px 12px; border-radius: 14px; background: color-mix(in srgb, var(--text) 6%, var(--card)); line-height: 1.35; animation: hsDPop .3s ease both; }
.hs-rules-ol li::before { content: counter(hsr); flex: none; display: grid; place-items: center; width: 24px; height: 24px; border-radius: 50%; background: var(--violet, #7548EF); color: #fff; font: 800 .8rem/1 var(--f-display); }
.hs-mh-btns { display: flex; flex-direction: column; gap: 10px; margin: 6px 0 4px; }
.hs-mh-ex { justify-content: center; } .hs-mh-ex svg { width: 22px; height: 22px; }
.hs-mstep-rules .mode-art { width: 110px; align-self: center; }
/* v9.7 : annonce des résultats */
.hs-vd { position: relative; overflow: hidden; }
.hs-vd > * { position: relative; }
.hs-vd-art { position: absolute !important; right: -10px; top: -6px; width: 110px; opacity: .22; transform: rotate(10deg); pointer-events: none; }
.hs-vd-art .mode-art { width: 100%; height: auto; }
.hs-vd-head { display: flex; align-items: center; gap: 10px; width: 100%; }
.hs-vd-head .h-title { margin: 0; flex: 1 1 auto; min-width: 0; }
.hs-vd-who { flex: none; }
.hs-vd-who { display: flex; align-items: center; }
.hs-vd-av { position: relative; display: inline-flex; margin-left: -10px; border-radius: 50%; box-shadow: 0 0 0 3px var(--card); animation: hsDPop .5s cubic-bezier(.2, 1.5, .4, 1) both; animation-delay: calc(.4s + var(--i) * .15s); }
.hs-vd-av:first-child { margin-left: 0; }
.hs-vd-av i { position: absolute; right: -4px; bottom: -4px; display: grid; place-items: center; width: 22px; height: 22px; border-radius: 50%; font: 900 .7rem/1 var(--f-display); font-style: normal; border: 2px solid var(--card); }
.hs-vd-av.acc i { background: var(--rose); color: #fff; }
.hs-vd-av.esc i { background: var(--gold); color: #1b1530; }
.hs-vd-av.acc .av { filter: saturate(.6); }
.hs-vd-av.esc .av { box-shadow: 0 0 0 3px var(--gold); border-radius: 50%; }
.hs-vd-av.zero .av { box-shadow: 0 0 0 3px #4ADE80, 0 0 14px #4ADE80; border-radius: 50%; }
.hs-vd-av.inf .av { box-shadow: 0 0 0 3px #A3E635; border-radius: 50%; }
.hs-vd-chaos { background: linear-gradient(135deg, color-mix(in srgb, #FF6B9E 18%, var(--card)), color-mix(in srgb, #2F80ED 16%, var(--card)) 50%, color-mix(in srgb, #F2B705 16%, var(--card))); }
.hs-vd-blitz { background: repeating-linear-gradient(-45deg, var(--card) 0 18px, color-mix(in srgb, #F2B705 9%, var(--card)) 18px 36px); }
.hs-vd-blitz .h-title { animation: hsTUshake .5s ease .3s both; }
.hs-vd-survie { background: radial-gradient(circle at 85% 20%, color-mix(in srgb, #FF6B9E 30%, transparent), transparent 55%), var(--card); }
.hs-vd-aveugle { background: radial-gradient(circle at 50% -20%, color-mix(in srgb, #9B51E0 35%, transparent), transparent 70%), #17132b; }
.hs-vd-virus { background: radial-gradient(circle at 15% 110%, rgba(74,222,128,.35), transparent 50%), radial-gradient(circle at 90% 0, rgba(163,230,53,.25), transparent 40%), #10241c; }
.hs-vd-virus::after { content: ""; position: absolute; inset: 0; background-image: radial-gradient(4px 4px at 20% 30%, rgba(74,222,128,.6), transparent), radial-gradient(3px 3px at 70% 60%, rgba(163,230,53,.6), transparent), radial-gradient(5px 5px at 40% 80%, rgba(74,222,128,.45), transparent), radial-gradient(3px 3px at 85% 25%, rgba(163,230,53,.5), transparent); animation: hsVBub 4s ease-in-out infinite alternate; pointer-events: none; }
@keyframes hsVBub { from { transform: translateY(6px); opacity: .6; } to { transform: translateY(-8px); opacity: 1; } }
.hs-vd-dessin { background: linear-gradient(180deg, color-mix(in srgb, #F7F2E8 14%, var(--card)), var(--card)); }
.hs-vd-dessin .h-title { font-style: italic; }
.hs-sus-virus { box-shadow: 8px 8px 0 #4ADE80 !important; } .hs-sus-chaos { box-shadow: 8px 8px 0 var(--gold) !important; } .hs-sus-survie { box-shadow: 8px 8px 0 var(--rose) !important; }
.suspense-card .hs-vd-art { position: static !important; opacity: 1; transform: none; width: 110px; }
html.reduce-motion .hs-vd-av, html.reduce-motion .hs-vd-virus::after, html.reduce-motion .hs-vd-blitz .h-title { animation: none; }
/* v9.7 : bilan du virus */
.hs-vbil { display: flex; flex-direction: column; gap: 12px; padding: 16px; border-radius: 22px; margin: 10px 0 14px; background: radial-gradient(circle at 10% 0, rgba(74,222,128,.22), transparent 55%), #10241c; border: 2px solid rgba(74,222,128,.35); }
.hs-vbil.stop { border-color: #7DD3FC; }
.hs-vbil-head { display: flex; align-items: center; gap: 12px; }
.hs-vbil-head .h-sec { margin: 0; color: #fff; }
.hs-vbil-head .eyebrow { color: #4ADE80; margin: 0; }
.hs-vbil-ic svg, .hs-vn-bug svg { display: block; }
.hs-vbil-ic { flex: none; width: 46px; height: 46px; color: #4ADE80; animation: hsVSpin 8s linear infinite; }
@keyframes hsVSpin { to { transform: rotate(360deg); } }
.hs-vchain { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 6px; }
.hs-vn { display: flex; flex-direction: column; align-items: center; gap: 3px; text-align: center; padding: 10px 8px; min-width: 92px; border-radius: 18px; background: rgba(0,0,0,.25); animation: hsDPop .45s cubic-bezier(.2, 1.4, .4, 1) both; }
.hs-vn strong { font-size: .85rem; color: #fff; } .hs-vn small { font-size: .68rem; color: #A3E635; font-weight: 800; }
.hs-vn-av { position: relative; display: inline-flex; }
.hs-vn.zero .hs-vn-av .av { box-shadow: 0 0 0 3px #4ADE80, 0 0 18px #4ADE80; border-radius: 50%; }
.hs-vn.inf .hs-vn-av .av { box-shadow: 0 0 0 3px #A3E635; border-radius: 50%; }
.hs-vn-bug { position: absolute; right: -6px; top: -6px; width: 26px; height: 26px; color: #4ADE80; font-style: normal; filter: drop-shadow(0 0 4px rgba(74,222,128,.8)); }
.hs-vn.inf .hs-vn-bug { color: #A3E635; width: 20px; height: 20px; }
.hs-vn-st { font-size: .62rem; font-weight: 800; padding: 2px 8px; border-radius: 99px; background: rgba(255,255,255,.1); color: #fff; text-transform: uppercase; }
.hs-vn.acc .hs-vn-st { background: var(--rose); }
.hs-varr { display: flex; flex-direction: column; align-items: center; color: #A3E635; font-size: .62rem; font-weight: 800; }
.hs-varr::after { content: ""; width: 34px; height: 3px; margin-top: 4px; border-radius: 3px; background: repeating-linear-gradient(90deg, #A3E635 0 6px, transparent 6px 10px); animation: hsVFlow .8s linear infinite; }
@keyframes hsVFlow { to { background-position: 10px 0; } }
.hs-vtests { display: flex; flex-direction: column; gap: 6px; }
.hs-vtests .eyebrow { color: #4ADE80; margin: 0; }
.hs-vtest { display: flex; align-items: center; gap: 8px; padding: 8px 10px; border-radius: 14px; background: rgba(0,0,0,.22); color: #fff; font-size: .85rem; }
.hs-vtest b { margin-left: auto; padding: 2px 10px; border-radius: 99px; font-size: .72rem; }
.hs-vtest.pos b { background: #4ADE80; color: #0d2b1a; } .hs-vtest.neg b { background: rgba(255,255,255,.15); }
.hs-vtube { position: relative; width: 12px; height: 26px; border: 2px solid #fff; border-top: 0; border-radius: 0 0 8px 8px; overflow: hidden; }
.hs-vtube i { position: absolute; left: 0; right: 0; bottom: 0; height: 55%; background: rgba(255,255,255,.35); }
.hs-vtest.pos .hs-vtube i { background: #4ADE80; }
html.reduce-motion .hs-vbil-ic, html.reduce-motion .hs-varr::after, html.reduce-motion .hs-vn { animation: none; }
/* v9.7 : rôles de La Meute */
.hs-mric { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: var(--fam); color: #fff; flex: none; box-shadow: inset 0 -3px 0 rgba(0,0,0,.2); }
.hs-mric svg { width: 60%; height: 60%; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.hs-mric.xs { width: 20px; height: 20px; box-shadow: none; } .hs-mric.md { width: 48px; height: 48px; } .hs-mric.lg { width: 84px; height: 84px; align-self: center; }
.hs-rg-head { display: grid; place-items: center; background: var(--fam); }
.hs-rg-head .hs-mric { width: 100%; height: 100%; box-shadow: none; }
.hs-mr-fam { align-self: center; margin: 0; padding: 3px 12px; border-radius: 99px; background: color-mix(in srgb, var(--fam) 25%, transparent); color: var(--fam); font-weight: 800; font-size: .8rem; }
.hs-mrinfo { text-align: center; } .hs-mrinfo .h-title { margin: 0; }
.hs-mrcard { display: flex; align-items: flex-start; gap: 12px; margin: 10px 0; padding: 12px; border-radius: 16px; background: color-mix(in srgb, var(--fam) 18%, transparent); border: 2px solid color-mix(in srgb, var(--fam) 55%, transparent); text-align: left; }
.hs-mrcard div { display: flex; flex-direction: column; gap: 3px; } .hs-mrcard strong { font: 800 1rem/1.2 var(--f-display); } .hs-mrcard span { font-size: .85rem; line-height: 1.35; }
.hs-mrpot { font-weight: 800; }
.hs-mrlink { display: flex; align-items: center; gap: 8px; margin: 6px 0; font-weight: 700; font-size: .88rem; text-align: left; }
.hs-mrhead { display: flex; align-items: center; gap: 12px; } .hs-mrhead .h-title { margin: 0; }
.hs-mseen { display: flex; flex-direction: column; align-items: center; gap: 8px; padding: 16px; border-radius: 18px; background: color-mix(in srgb, #7DD3FC 16%, var(--card)); border: 2px solid #7DD3FC; text-align: center; animation: hsDPop .4s ease both; }
.hs-mseen.wolf { background: color-mix(in srgb, var(--rose) 18%, var(--card)); border-color: var(--rose); }
.hs-mtg { padding: 8px 12px; border-radius: 16px; background: var(--card); border: 2px solid var(--line); margin: 6px 0; }
.hs-mtag.ro { background: color-mix(in srgb, var(--gold) 22%, transparent); color: var(--gold); }
.hs-mc-role { display: inline-flex; align-items: center; gap: 4px; font-size: .68rem; font-weight: 800; color: var(--gold); }
.hs-mbanner { display: inline-flex; align-items: center; gap: 8px; align-self: center; padding: 6px 14px; border-radius: 99px; background: color-mix(in srgb, var(--gold) 20%, transparent); color: var(--gold); font-weight: 800; }
.hs-mtie { display: flex; justify-content: center; gap: 8px; }
.hs-mres { align-items: center; text-align: center; }
.hs-mres .h-title, .hs-mres .lead { margin: 4px 0; }
.hs-mnote { display: flex; align-items: center; gap: 10px; padding: 10px 14px; border-radius: 16px; background: var(--card); border: 2px solid var(--line); font-weight: 700; text-align: left; }
.hs-mnote > svg { width: 22px; height: 22px; flex: none; color: var(--gold); }
.hs-mnote.wolf { border-color: var(--rose); } .hs-mnote.wolf > svg { color: #FFE6A0; }
.hs-mmorn .hs-msun .mode-art { width: 120px; }
.hs-mcasc { display: flex; flex-direction: column; align-items: center; gap: 6px; margin: 8px 0; }
.hs-mcasc p { margin: 0; font-weight: 800; }
.hs-mflip { width: 180px; height: 210px; perspective: 900px; margin: 6px auto; }
.hs-mflip-in { position: relative; width: 100%; height: 100%; transform-style: preserve-3d; animation: hsMFlipA .9s cubic-bezier(.3, 1.3, .5, 1) both; animation-delay: calc(var(--d, 0s) + .5s); }
@keyframes hsMFlipA { from { transform: rotateY(0); } to { transform: rotateY(180deg); } }
.hs-mflip-f, .hs-mflip-b { position: absolute; inset: 0; backface-visibility: hidden; -webkit-backface-visibility: hidden; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; border-radius: 22px; padding: 10px; text-align: center; }
.hs-mflip-f { background: linear-gradient(180deg, #2A2342, #1b1530); border: 3px solid var(--line); box-shadow: 0 6px 0 rgba(0,0,0,.35); }
.hs-mflip-q { font: 800 1.6rem/1 var(--f-display); color: var(--gold); }
.hs-mflip-b { transform: rotateY(180deg); border: 3px solid #7DD3FC; background: radial-gradient(circle at 50% 0, rgba(125,211,252,.35), transparent 60%), #1b2a44; box-shadow: 0 6px 0 rgba(0,0,0,.35); }
.hs-mflip.wolf .hs-mflip-b { border-color: var(--rose); background: radial-gradient(circle at 50% 0, rgba(255,107,158,.4), transparent 60%), #2A1640; }
.hs-mflip.solo .hs-mflip-b { border-color: var(--gold); background: radial-gradient(circle at 50% 0, rgba(242,183,5,.35), transparent 60%), #2b2410; }
.hs-mflip-camp { display: inline-flex; align-items: center; gap: 6px; font: 800 .85rem/1 var(--f-display); text-transform: uppercase; color: #fff; }
.hs-mflip-camp svg { width: 18px; height: 18px; color: #FFE6A0; }
.hs-mflip.maj .hs-mflip-camp svg { color: var(--gold); }
.hs-mflip-role { display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px; border-radius: 99px; background: rgba(0,0,0,.3); font-weight: 800; font-size: .78rem; color: var(--gold); }
html.reduce-motion .hs-mflip-in { animation: none; transform: rotateY(180deg); }
@media (prefers-reduced-motion: reduce) { .hs-mflip-in { animation: none; transform: rotateY(180deg); } }
/* v9.8 */
.hs-mric { overflow: hidden; }
.hs-mric svg.hs-mric-svg { width: 100%; height: 100%; fill: initial; stroke: none; display: block; }
.hs-mric.lg { width: 76px; height: 76px; }
.hs-rg-head .hs-mric { border-radius: 50%; }
.hs-mrport-wrap { align-self: center; width: 150px; border-radius: 22px; box-shadow: 0 0 0 4px var(--fam), 0 8px 0 rgba(0,0,0,.3); overflow: hidden; }
.hs-mrport-wrap svg { display: block; width: 100%; height: auto; }
.hs-mrcard .hs-mric.lg { flex: none; }
.hs-ex-btn { display: flex; align-items: center; gap: 12px; width: 100%; margin: 4px 0 14px; padding: 10px 14px; border-radius: 18px; border: 2px dashed color-mix(in srgb, var(--gold) 60%, var(--line)); background: color-mix(in srgb, var(--gold) 8%, var(--card)); color: var(--text); text-align: left; cursor: pointer; }
.hs-ex-ic { flex: none; display: grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: var(--gold); color: #1b1530; }
.hs-ex-ic svg { width: 24px; height: 24px; }
.hs-ex-t { display: flex; flex-direction: column; gap: 2px; } .hs-ex-t strong { font-weight: 800; } .hs-ex-t small { color: var(--muted); font-weight: 700; font-size: .75rem; }
.hs-cbuy { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; padding: 12px 14px; margin-bottom: 12px; border-radius: 16px; background: linear-gradient(90deg, color-mix(in srgb, var(--gold) 18%, var(--card)), var(--card)); border: 2px solid color-mix(in srgb, var(--gold) 55%, transparent); }
.hs-cbuy-t { display: flex; flex-direction: column; gap: 2px; } .hs-cbuy-t strong { font: 800 .95rem/1.2 var(--f-display); }
.hs-cbuy-p { display: inline-flex; align-items: center; gap: 8px; }
.hs-cbuy .hs-save { position: static; }
/* v9.9 */
.hs-rules-tg { display: inline-flex; align-items: center; justify-content: center; gap: 8px; width: 100%; }
.hs-rules-tg .ico, .hs-rules-tg svg { width: 20px; height: 20px; }
.hs-rules-tg[aria-expanded="true"] { opacity: .85; }
.hs-rules-ol[hidden], .hs-coach-p[hidden] { display: none !important; }
.hs-rules-ol { animation: hsDPop .25s ease both; }
.hs-rules-tip { list-style: none; margin-top: 6px; padding: 10px 12px; border-radius: 14px; background: color-mix(in srgb, var(--gold) 14%, var(--card)); border: 1.5px solid color-mix(in srgb, var(--gold) 45%, transparent); font-weight: 700; }
.hs-rules-tip::before { content: "\2728  "; }
div.hs-coach { display: block; padding: 0; border: 0; background: none; }
.hs-coach-btn[aria-expanded="true"] { border-radius: 16px 16px 4px 16px; }
.hs-coach-p p { margin: 8px 0 0; padding: 12px 14px; border-radius: 4px 16px 16px 16px; background: color-mix(in srgb, var(--gold) 12%, var(--card)); border: 2px solid color-mix(in srgb, var(--gold) 40%, transparent); font-weight: 600; line-height: 1.4; animation: hsDPop .3s ease both; }
.hs-dpick-h { margin: 4px 0 0; text-align: center; font: 800 1rem/1.3 var(--f-display); }
.hs-dside { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.hs-dside-b { display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 16px 10px 14px; border-radius: 22px; border: 2px solid var(--line); background: var(--card); color: var(--text); text-align: center; cursor: pointer; transition: transform .15s; }
.hs-dside-b:active { transform: scale(.97); }
.hs-dside-b strong { font: 800 1rem/1.2 var(--f-display); }
.hs-dside-b small { font-size: .78rem; font-weight: 600; color: var(--muted); line-height: 1.3; }
.hs-dside-ic { display: grid; place-items: center; width: 54px; height: 54px; border-radius: 50%; }
.hs-dside-ic svg { width: 34px; height: 34px; }
.hs-dside-b.g { border-color: color-mix(in srgb, var(--mint) 55%, transparent); background: linear-gradient(180deg, color-mix(in srgb, var(--mint) 14%, var(--card)), var(--card)); }
.hs-dside-b.g .hs-dside-ic { background: color-mix(in srgb, var(--mint) 22%, transparent); color: var(--mint); }
.hs-dside-b.b { border-color: color-mix(in srgb, #FF5A6E 55%, transparent); background: linear-gradient(180deg, color-mix(in srgb, #FF5A6E 14%, var(--card)), var(--card)); }
.hs-dside-b.b .hs-dside-ic { background: color-mix(in srgb, #FF5A6E 22%, transparent); color: #FF5A6E; }
.hs-dsidetag { display: inline-block; padding: 1px 8px; border-radius: 99px; font-weight: 800; font-size: .72rem; }
.hs-dsidetag.g { background: color-mix(in srgb, var(--mint) 20%, transparent); color: var(--mint); }
.hs-dsidetag.b { background: color-mix(in srgb, #FF5A6E 20%, transparent); color: #FF8A98; }
.hs-dteam { display: inline-flex; align-items: center; gap: 8px; align-self: center; padding: 6px 12px; border-radius: 99px; font-weight: 800; font-size: .85rem; background: color-mix(in srgb, var(--gold) 18%, transparent); }
.hs-dteam svg { width: 22px; height: 22px; flex: none; }
.hs-dteam.wolf { background: color-mix(in srgb, #FF5A6E 22%, transparent); }
.hs-dteam.virus { background: color-mix(in srgb, #4ADE80 20%, transparent); }
.hs-dmate { display: flex; align-items: center; justify-content: center; gap: 6px; margin: 0; font-weight: 700; font-size: .85rem; }
.hs-dnote { display: flex; align-items: center; gap: 10px; margin: 0; padding: 10px 12px; border-radius: 14px; background: color-mix(in srgb, #4ADE80 12%, var(--card)); font-weight: 700; font-size: .88rem; }
.hs-dnote svg { width: 26px; height: 26px; flex: none; }
.hs-dch-b.on { border-color: var(--gold); }
.hs-dtip { display: flex; gap: 10px; align-items: flex-start; margin: 0; padding: 12px 14px; border-radius: 16px; background: color-mix(in srgb, var(--gold) 12%, var(--card)); border: 2px dashed color-mix(in srgb, var(--gold) 50%, transparent); font-weight: 700; line-height: 1.4; }
.hs-dtip .ico, .hs-dtip svg { flex: none; width: 20px; height: 20px; color: var(--gold); margin-top: 1px; }
.hs-vsteps { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 10px; }
.hs-vsteps li { display: flex; align-items: flex-start; gap: 10px; padding: 12px; border-radius: 18px; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.12); }
.hs-vsteps li p { margin: 0; font-weight: 600; line-height: 1.4; }
.hs-vsteps-n { flex: none; display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; background: var(--gold); color: #1b1530; font-weight: 900; font-size: .85rem; }
.hs-vsteps-ic { flex: none; display: grid; place-items: center; width: 34px; height: 34px; }
.hs-vsteps-ic svg, .hs-vsteps-ic .ico { width: 30px; height: 30px; }
.hs-vpick { display: flex; gap: 6px; margin-top: 8px; }
.hs-vpick > span { border-radius: 50%; opacity: .45; }
.hs-vpick > span.on { opacity: 1; box-shadow: 0 0 0 3px #4ADE80; animation: hsDPop .4s 2s ease both; }
.hs-dbreath { border: 2px solid color-mix(in srgb, var(--gold) 45%, transparent); }
.hs-dguess { margin: 0; font-weight: 800; }
.hs-dok, .hs-dko { margin: 0; padding: 10px 12px; border-radius: 14px; font-weight: 800; }
.hs-dok { background: color-mix(in srgb, var(--mint) 18%, transparent); color: var(--mint); }
.hs-dko { background: color-mix(in srgb, #FF5A6E 16%, transparent); color: #FF8A98; }
/* boutique : collections encadrées */
.hs-collf { --acc: #7548EF; border: 2px solid color-mix(in srgb, var(--acc) 40%, var(--line)); background: linear-gradient(180deg, color-mix(in srgb, var(--acc) 10%, var(--bg-2)), var(--bg-2) 70%); }
.hs-collf[open] { border-color: color-mix(in srgb, var(--acc) 65%, transparent); box-shadow: 0 10px 28px color-mix(in srgb, var(--acc) 22%, transparent); }
.hs-collf > summary { flex-wrap: nowrap; }
.hs-cpill { align-self: flex-start; display: inline-flex; align-items: center; gap: 6px; margin-top: 2px; padding: 4px 6px 4px 10px; border-radius: 99px; background: color-mix(in srgb, var(--gold) 16%, transparent); border: 1.5px solid color-mix(in srgb, var(--gold) 55%, transparent); line-height: 1.1; }
.hs-cpill small { white-space: nowrap; font-size: .62rem; font-weight: 800; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); }
.hs-cpill b { font: 900 .92rem/1.1 var(--f-display); }
.hs-cpill em { font-style: normal; font-size: .68rem; font-weight: 900; color: #1b1530; background: var(--gold); padding: 1px 6px; border-radius: 99px; }
.hs-cpill.owned { flex-direction: row; align-items: center; gap: 4px; color: var(--mint); background: color-mix(in srgb, var(--mint) 14%, transparent); border-color: color-mix(in srgb, var(--mint) 45%, transparent); font-weight: 800; font-size: .75rem; }
.hs-cpill.owned .ico, .hs-cpill.owned svg { width: 14px; height: 14px; }
.hs-cframe { position: relative; display: flex; flex-direction: column; gap: 10px; padding: 0 10px 12px; border-radius: 20px; border: 2px solid color-mix(in srgb, var(--gold) 60%, transparent); background: color-mix(in srgb, var(--gold) 5%, var(--bg)); overflow: hidden; }
.hs-cframe.sea { padding-top: 12px; border-color: color-mix(in srgb, var(--mint) 45%, transparent); background: color-mix(in srgb, var(--mint) 4%, var(--bg)); }
.hs-cpill.free { padding: 4px 10px; color: var(--mint); background: color-mix(in srgb, var(--mint) 14%, transparent); border-color: color-mix(in srgb, var(--mint) 45%, transparent); }
.hs-cpill.free b { font: 800 .74rem/1.1 var(--f-body, inherit); }
.hs-cframe.sea .shop-list { gap: 10px; }
.hs-cframe.owned { border-color: color-mix(in srgb, var(--mint) 45%, transparent); background: color-mix(in srgb, var(--mint) 4%, var(--bg)); }
.hs-cframe > .hs-cbuy { margin: 0 -10px; border: 0; border-radius: 0; border-bottom: 2px solid color-mix(in srgb, var(--gold) 45%, transparent); background: linear-gradient(90deg, color-mix(in srgb, var(--gold) 24%, var(--card)), color-mix(in srgb, var(--gold) 8%, var(--card))); padding: 12px 14px; }
.hs-cframe.owned > .hs-cbuy { background: color-mix(in srgb, var(--mint) 10%, var(--card)); border-bottom-color: color-mix(in srgb, var(--mint) 35%, transparent); }
.hs-cframe-h { display: flex; align-items: center; gap: 8px; margin: 2px 2px 0; font: 800 .7rem/1.2 var(--f-display); letter-spacing: .05em; text-transform: uppercase; color: var(--muted); }
.hs-flash { animation: hsFlash 1.2s ease; }
@keyframes hsFlash { 0%, 100% { box-shadow: 0 10px 28px color-mix(in srgb, var(--acc) 22%, transparent); } 30% { box-shadow: 0 0 0 4px var(--gold), 0 10px 28px color-mix(in srgb, var(--acc) 30%, transparent); } }
.hs-navc { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; flex: none; transition: background .2s, color .2s, border-color .2s; }
.hs-navc svg { flex: none; }
.hs-navc.on { background: var(--text); color: var(--bg); border-color: var(--text); }
.hs-cshort { display: flex; gap: 10px; overflow-x: auto; margin: 0 -16px 12px; padding: 4px 16px 8px; scroll-snap-type: x proximity; scrollbar-width: none; }
.hs-cshort::-webkit-scrollbar { display: none; }
.hs-cs { --acc: #7548EF; flex: none; scroll-snap-align: start; width: 132px; display: flex; flex-direction: column; align-items: flex-start; gap: 4px; padding: 10px 10px 10px; border-radius: 18px; border: 1.5px solid color-mix(in srgb, var(--acc) 45%, var(--line)); background: linear-gradient(160deg, color-mix(in srgb, var(--acc) 22%, var(--card)), var(--card) 75%); color: var(--text); text-align: start; cursor: pointer; transition: transform .15s; }
.hs-cs:active { transform: scale(.96); }
.hs-cs-arts { position: relative; width: 100%; height: 52px; margin-bottom: 2px; }
.hs-cs-art { position: absolute; top: 4px; width: 50px; height: auto; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,.35); }
.hs-cs-art:nth-child(1) { left: 0; transform: rotate(-8deg); }
.hs-cs-art:nth-child(2) { left: 22px; top: 1px; z-index: 1; }
.hs-cs-art:nth-child(3) { left: 44px; transform: rotate(8deg); z-index: 2; }
.hs-cs-n { font: 800 .84rem/1.2 var(--f-display); }
.hs-cs-m { display: inline-flex; align-items: center; gap: 4px; font-size: .75rem; font-weight: 700; color: var(--muted); }
.hs-cs-m b { color: var(--text); }
.hs-cs-m em { font-style: normal; font-weight: 900; font-size: .66rem; color: #1b1530; background: var(--gold); padding: 1px 5px; border-radius: 99px; }
.hs-cs-m .ico, .hs-cs-m svg { width: 13px; height: 13px; color: var(--mint); }
@media (max-width: 370px) { .hs-collf .hs-coll-arts { width: 72px; } }
@media (prefers-reduced-motion: reduce) { .hs-flash { animation: none; } .hs-rules-ol { animation: none; } }
.hs-top { position: absolute; top: calc(env(safe-area-inset-top, 0px) + 14px); left: 16px; z-index: 20; display: flex; gap: 8px; }
[dir="rtl"] .hs-top { left: auto; right: 16px; }
.hs-top-pill { position: relative; overflow: hidden; display: inline-flex; align-items: center; gap: 6px; height: 38px; padding: 0 13px 0 11px; border-radius: 999px; font: 800 .8rem/1 var(--f-display); letter-spacing: .02em; color: var(--text); background: color-mix(in srgb, var(--card) 70%, transparent); border: 1px solid color-mix(in srgb, var(--text) 14%, transparent); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); box-shadow: 0 6px 20px rgba(0,0,0,.18); -webkit-tap-highlight-color: transparent; }
.hs-top-pill:active { transform: scale(.96); }
.hs-top-pill svg { width: 16px; height: 16px; flex: none; }
.hs-noads { color: #151326; border: none; background: linear-gradient(135deg, #FFD66B, #FF8FB8 60%, #C9A7FF); box-shadow: 0 6px 18px rgba(255,143,184,.35); }
.hs-noads::after { content: ""; position: absolute; inset: 0; background: linear-gradient(110deg, transparent 30%, rgba(255,255,255,.55) 50%, transparent 70%); transform: translateX(-120%); animation: hsShine 3.2s ease-in-out infinite; }
@keyframes hsShine { 0%, 60% { transform: translateX(-120%); } 100% { transform: translateX(120%); } }
.hs-noads.on { color: var(--mint); background: color-mix(in srgb, var(--mint) 16%, transparent); box-shadow: none; border: 1px solid color-mix(in srgb, var(--mint) 45%, transparent); }
.hs-noads.on::after { display: none; }
.hs-noads-modal { display: flex; flex-direction: column; gap: 10px; }
.hs-noads-art { width: 76px; height: 76px; margin: 4px auto 0; display: grid; place-items: center; border-radius: 22px; color: #151326; background: linear-gradient(135deg, #FFD66B, #FF8FB8 60%, #C9A7FF); }
@media (max-width: 370px) { .hs-shop span { display: none; } .hs-shop { padding: 0 11px; } }
@media (prefers-reduced-motion: reduce) { .hs-noads::after { animation: none; } }
.hs-age { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; padding: 12px 14px; border-radius: 16px; background: color-mix(in srgb, var(--text) 6%, transparent); }
.hs-age-q { font-weight: 700; }
.hs-seg { display: inline-flex; padding: 3px; border-radius: 999px; background: color-mix(in srgb, var(--text) 10%, transparent); }
.hs-seg button { min-width: 58px; padding: 7px 14px; border-radius: 999px; color: var(--text); font: 700 .9rem/1 var(--f-body, inherit); background: transparent; }
.hs-seg button.on { background: var(--accent, #A78BFA); color: #fff; }
.hs-age-hint { flex-basis: 100%; }
.hs-kicker { display: block; margin-top: 2px; font: 800 .62rem/1.2 var(--f-display); letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
.hs-kicker + .pack-title { margin-top: 2px; }
.hs-soon-card { opacity: .92; }
.hs-soon-card .shop-art { filter: saturate(.9); }
.hs-soon-tag { display: inline-flex; align-items: center; gap: 4px; flex: none; padding: 6px 10px; border-radius: 999px; font: 700 .78rem/1 var(--f-body, inherit); color: var(--gold, #FFC857); background: color-mix(in srgb, var(--gold, #FFC857) 14%, transparent); }
.hs-soon-tag svg { width: 14px; height: 14px; }
.hs-soon-h { margin-top: 6px; }
.hs-reroll { color: var(--accent, #A78BFA); }
.hs-reroll svg { transition: transform .35s; }
.hs-reroll:active svg { transform: rotate(-180deg); }
@media (prefers-reduced-motion: reduce) { .hs-lang-menu { animation: none; } .hs-reroll svg { transition: none; } }
'''
css += open(f'{W}/v106.css', encoding='utf8').read()
css += open(f'{W}/v107.css', encoding='utf8').read()
css += open(f'{W}/v11.css', encoding='utf8').read()
sub('\n</style>\n<div id="app"', css + '\n</style>\n<div id="app"')

# Logo : le S de HORS (incliné) était coupé en haut -> marge du viewBox agrandie
sub('viewBox="0 -100 ${a} 215"', 'viewBox="0 -132 ${a} 247"')
sub('viewBox="0 -125 ${s} 135"', 'viewBox="0 -152 ${s} 162"')

# 3 bis. Nouvelles langues (19 + français)
# Mode en ligne : rendu de l'hôte, bouton dans « Qui joue ? », réponses écrites
sub('(d=Q.cleanup)==null||d.call(Q),Q.cleanup=null;let u;try{u=Q.current()}catch(b){console.error(b),u=qr(b)}Q.view=u;', '(d=Q.cleanup)==null||d.call(Q),Q.cleanup=null;if(HSC){hsCRender();return}hsPre();let u;try{u=Q.current()}catch(b){console.error(b),u=qr(b)}Q.view=u;u=hsPost(hsGBtns(u));')
sub('<button class="link-btn" data-act="shuffle-avatars" data-sfx="tap">${t("Avatars au hasard")}</button>', '<button class="link-btn" data-act="shuffle-avatars" data-sfx="tap">${t("Avatars au hasard")}</button>${hsOnlineBtn()}')
sub('function rl(){let e=new Set(Se.filter(u=>!u.free).map(u=>u.id));return nu().filter(u=>e.has(u.pack)).length}', 'function rl(){return Se.filter(u=>!u.free&&!HS_PARENT[u.id]).reduce((S,u)=>S+Dn(u.id),0)}')
sub('function Ku(e){let u=Jr(e);', 'function Ku(e){HSO.on&&hsLinked()&&(e.transcribeAnswers=!0);let u=Jr(e);')
# Avatar photo : galerie ou selfie
sub('function R(e,u="av"){let n=we[', 'function R(e,u="av"){if(e>=1e3){let d=hsPhoto(e);if(d){let s=Na("avc");return`<svg class="${u}" viewBox="0 0 120 120" aria-hidden="true"><defs><clipPath id="${s}"><circle cx="60" cy="60" r="60"/></clipPath></defs><image href="${d}" width="120" height="120" clip-path="url(#${s})" preserveAspectRatio="xMidYMid slice"/></svg>`}e=0}let n=we[')
sub('R(C.avatar%we.length,"x")', 'R(C.avatar,"x")')
sub('fe(`<h2 class="h-title sm">${t("Choisis ton avatar")}</h2>', 'fe(`<h2 class="h-title sm">${t("Choisis ton avatar")}</h2>${hsPhotoRow(e)}')
sub('let n=new Promise(s=>{let a=document.createElement("script");a.src=`lang/${e}.js`', 'let n=HS_LANG_URL&&HS_LANG_URL[e]?hsFetchLang(e):new Promise(s=>{let a=document.createElement("script");a.src=`lang/${e}.js`')
sub('{id:"nl",name:"Nederlands",speech:"nl-NL",locale:"nl-NL"}]', '{id:"nl",name:"Nederlands",speech:"nl-NL",locale:"nl-NL"},{id:"ar",name:"العربية",speech:"ar-SA",locale:"ar-SA"},{id:"ja",name:"日本語",speech:"ja-JP",locale:"ja-JP"},{id:"ko",name:"한국어",speech:"ko-KR",locale:"ko-KR"},{id:"tr",name:"Türkçe",speech:"tr-TR",locale:"tr-TR"},{id:"zh",name:"简体中文",speech:"zh-CN",locale:"zh-CN"},{id:"zh-TW",name:"繁體中文",speech:"zh-TW",locale:"zh-TW"},{id:"id",name:"Bahasa Indonesia",speech:"id-ID",locale:"id-ID"},{id:"hi",name:"हिन्दी",speech:"hi-IN",locale:"hi-IN"},{id:"ru",name:"Русский",speech:"ru-RU",locale:"ru-RU"},{id:"pl",name:"Polski",speech:"pl-PL",locale:"pl-PL"},{id:"th",name:"ไทย",speech:"th-TH",locale:"th-TH"},{id:"vi",name:"Tiếng Việt",speech:"vi-VN",locale:"vi-VN"},{id:"sv",name:"Svenska",speech:"sv-SE",locale:"sv-SE"}]')
sub('function ra(e){let u=(e!=null?e:typeof navigator!="undefined"?navigator.language:"fr").slice(0,2).toLowerCase();return Ru(u)?u:"fr"}',
    'function ra(e){let w=String(e!=null?e:typeof navigator!="undefined"?navigator.language:"fr");if(Ru(w))return w;if(/^zh[-_](tw|hk|mo|hant)/i.test(w))return"zh-TW";let u=w.slice(0,2).toLowerCase();return Ru(u)?u:"fr"}')
sub('function ct(e){mu=e,typeof document!="undefined"&&(document.documentElement.lang=e)}',
    'function ct(e){mu=e,typeof document!="undefined"&&(document.documentElement.lang=e,document.documentElement.dir=e==="ar"?"rtl":"ltr")}')
# v10.4 : 23 nouvelles langues (questions V19)
exec(open(f'{W}/langs23.py', encoding='utf8').read())
sub('{id:"sv",name:"Svenska",speech:"sv-SE",locale:"sv-SE"}]', '{id:"sv",name:"Svenska",speech:"sv-SE",locale:"sv-SE"},' + ','.join('{id:%s,name:%s,speech:%s,locale:%s}' % (json.dumps(i), json.dumps(n, ensure_ascii=False), json.dumps(lc), json.dumps(lc)) for i, n, lc, _ in L23) + ']')
sub('document.documentElement.dir=e==="ar"?"rtl":"ltr"', 'document.documentElement.dir=' + json.dumps(RTL) + '.includes(e)?"rtl":"ltr"')
sub('if(/^zh[-_](tw|hk|mo|hant)/i.test(w))return"zh-TW";', 'if(/^zh[-_](tw|hk|mo|hant)/i.test(w))return"zh-TW";if(/^(no|nn)([-_]|$)/i.test(w))return"nb";')
sub('};return`<span class="hs-flag"', ',' + ','.join(json.dumps(k) + ':' + json.dumps(v, ensure_ascii=False) for k, v in FLAGS23.items()) + '};return`<span class="hs-flag"')
# 4. Version et textes chiffrés
NCLASS = sum(1 for o in fr if o['pack'] == 'classique' and o['id'] not in REMOVED) + sum(1 for r in BANK.get('classique', []) if r[0] not in REMOVED)
sub('les 610 paires du pack Classique', f'les {NCLASS} paires du pack Classique')

# --- v9.2 : mode Dessin ---
sub('function Et(){let e=_();if(!e||e.phase!=="REPONSES")return queueMicrotask(Pe),{html:""};', 'function Et(){let e=_();if(!e||e.phase!=="REPONSES")return queueMicrotask(Pe),{html:""};if(e.config.hsDraw)return hsDrawEt(e);')
sub('${pl.map(u=>`<button class="mode-card ${e.mode===u.id?"on":""}" role="radio" aria-checked="${e.mode===u.id}" data-act="mode" data-arg="${u.id}" data-sfx="tap">\n      ${pe(u.id)}<span class="mode-name">${V(u.name)}</span><span class="mode-pitch">${c(V(u.pitch))}</span><span class="mode-detail">${c(V(u.detail))}</span></button>`',
    '${[...pl,HS_DRAW_MODE,HS_MEUTE_MODE,HS_IMAGE_MODE].map(u=>`<div class="hs-mwrap"><button class="mode-card ${hsModeOn(e,u.id)?"on":""} ${u.id==="meute"&&!hsMAvail(e)||u.id==="image"&&!HS_IMAGE_PAIRS.length?"hs-locked":""} ${u.id==="normal"?"hs-base":""}" role="radio" aria-checked="${hsModeOn(e,u.id)}" data-act="mode" data-arg="${u.id}" data-sfx="tap">\n      ${hsModeBase(u.id)}${u.id==="meute"?hsMArt():u.id==="image"?hsImageArt():hsPe(u.id)}<span class="mode-name">${V(u.name)}</span><span class="mode-pitch">${c(V(u.pitch))}</span><span class="mode-detail">${c(V(u.detail))}</span>${u.id==="dessin"?hsDrawBadge(e):u.id==="meute"?hsMBadge(e):u.id==="image"?`<span class="hs-mode-tag">${A("clock")}${t("Bient\\xF4t")}</span>`:""}</button>${hsModeHelpBtn(u.id)}</div>`')
sub('{actions:{mode:u=>{let n=u.dataset.arg,s=Q.data.settings;n==="blitz"', '{actions:{mode:u=>{let n=u.dataset.arg,s=Q.data.settings;if(n==="dessin"){hsDrawPick(e);return}if(n==="meute"){hsMPick(e);return}if(n==="image"){hsImagePick();return}e.hsDraw=!1,e.hsMeute=null;n==="blitz"')
sub('function cl(){let e=Le;', 'function cl(){let e=Le;e.hsDraw&&!hsDrawAvail()&&(e.hsDraw=!1),hsMFix(e);')
sub('function Ku(e){HSO.on&&hsLinked()&&(e.transcribeAnswers=!0);', 'function Ku(e){HSO.on&&hsLinked()&&(e.transcribeAnswers=!0);e.hsDraw&&!hsDrawAvail()&&(e.hsDraw=!1);')
sub('${a(t("Mode"),V(jl[e.mode])+', '${a(t("Mode"),(e.hsMeute?t("La Meute"):e.hsDraw?t("Dessin")+" \\xB7 "+t("{n} s",{n:hsDrawSec(e)}):V(jl[e.mode]))+')
sub('<div class="row between wrap gap info-row"><p class="chip-info">${c(Mi(e))}</p>${Ri()}</div>', '${e.config.hsDraw?hsGallery(e):""}<div class="row between wrap gap info-row"><p class="chip-info">${c(Mi(e))}</p>${Ri()}</div>')
sub('actions:{back:()=>le(G),buy:async a=>{let i=a.dataset.arg,o=su.find(', 'actions:{back:()=>{let f=hsShopFrom;hsShopFrom=null,f&&Q.data.game?x(f,{replace:!0,anim:"fade"}):le(G)},buy:async a=>{let i=a.dataset.arg,o=su.find(')
sub('F=q=>{let B=bu(q,y),be=Math.max(...B);return`<span class="cp-hist" aria-hidden="true">${B.map((Je,or)=>`<span style="--h:${Math.max(8,Math.round(Je/be*100))}%"><i>${or}</i></span>`).join("")}</span>`}', 'F=q=>hsHist(bu(q,y))')
sub('a[0]=Math.max(a[0],i*(e==="pimente"?.12:.22)),a.map(', 'a[0]=Math.max(a[0],i*(e==="pimente"?.12:.22)),e==="pimente"&&(a[0]=Math.min(a[0],i*.25)),a.map(')
sub('<p class="muted small">${c(Te[i].hint)} ${t("Les barres montrent les chances pour 0, 1, 2\\u2026 intrus.")}</p>', '<p class="muted small">${y<2&&i==="equilibre"?"":c(Te[i].hint)+" "}${t("Les barres montrent les chances pour 0, 1, 2\\u2026 intrus.")}</p>')

# --- v9.4 : La Meute, aide des modes ---
sub('function Jr(e){let u=pa(', 'function Jr(e){if(e.hsDraw){let a=Jr({...e,hsDraw:!1}),b=a.filter(hsDrawable);return b.length?b:a}let u=pa(')
sub('function gl(){var yu;let e=Le;if(e.mode==="virus")return fl();', 'function gl(){let __r=gl0();return hsExInject(Le.hsDraw&&!Le.hsMeute?hsDrawStep(__r):__r)}function gl0(){var yu;let e=Le;if(e.hsMeute)return hsMStep();if(e.mode==="virus")return fl();')
sub('${a(t("Qui joue"),e.mode==="virus"?', '${a(t("Qui joue"),e.hsMeute?g(e.hsMeute.size,"{n} m\\xE9chant","{n} m\\xE9chants"):e.mode==="virus"?')
sub('launch:()=>{if(zn(e),e.mode==="survie")', 'launch:()=>{if(e.hsMeute){hsMFix(e);if(e.hsMeute){zn(e),hsMStart(e);return}}Q.data.settings.hsMeute&&hsMClear();if(zn(e),e.mode==="survie")')

# --- v9.5 ---
sub('waves:$u(l.length)', 'waves:hsVWaves(e,l.length)')
sub('return e.mode==="virus"?1+$u(e.players.length):', 'return e.mode==="virus"?1+hsVWaves(e,e.players.length):')
sub('!o.code.startsWith("name")),s=$u(u),', '!o.code.startsWith("name")),s=hsVWaves(e,u),')
sub('e.mode==="virus"?g($u(e.players.length),', 'e.mode==="virus"?g(hsVWaves(e,e.players.length),')
sub('function fl(){let e=Le,', 'function fl(){return hsFl(fl0())}function fl0(){let e=Le,')
sub('Bn=["suspense","accuses","roles","questions","final"]', 'Bn=["suspense","final"]')
# v9.7 : annonce des résultats selon le mode
sub('<section class="verdict ${u.majorityWins}">\n        <span class="badge">${d}</span>\n        <h1 class="h-title">${c(u.headline)}</h1>', '<section class="verdict ${u.majorityWins} hs-vd hs-vd-${hsModeKey(e)}">${hsVdArt(e)}<span class="badge">${d}</span><div class="hs-vd-head"><h1 class="h-title">${c(u.headline)}</h1>${hsVdIntrus(e,u)}</div>')
_a = src.find('${e.virus?`<p class="special-line">${H("patient","mini-role")}')
_b = src.find('${u.players.filter(l=>l.role==="maire")', _a)
assert _a > 0 and _b > _a
src = src[:_a] + src[_b:]
sub('<div class="suspense-card shake">${A("help")}</div>', '<div class="suspense-card shake hs-sus-${hsModeKey(e)}">${hsVdArt(e)}</div>')
sub('<ol class="score-list">${o.map(', '${hsRevealSum(e,u)}<ol class="score-list">${o.map(')
sub('function Li(e){let u=Xs(_(),e);', 'function Li(e){hsAnonMark(e.voterId);let u=Xs(_(),e);')
sub('${s.allowAbstain?`<button class="link-btn" data-act="abstain" data-guard>${t("Je m\\u2019abstiens")}</button>`:""}\n    </main>\n    <footer class="actionbar">${z(t("Valider mon vote"),"cast"', '${s.allowAbstain?`<button class="link-btn" data-act="abstain" data-guard>${t("Je m\\u2019abstiens")}</button>`:""}${hsAnonBtn()}\n    </main>\n    <footer class="actionbar">${z(t("Valider mon vote"),"cast"')
sub(',...Gi(e,d),cast:', ',...Gi(e,d),"hs-anon":()=>{I.anon=!I.anon,j()},cast:')
sub('t("Personne ne verra ton vote.")', '(Q.data.settings.hsAnonAll?t("Personne ne verra ton vote."):t("Ton vote sera d\\xE9voil\\xE9 \\xE0 la fin, sauf en vote anonyme."))')
sub('function _i(){let e=Q.data.settings,', 'function _i(){return hsSettingsWrap(_i0())}function _i0(){let e=Q.data.settings,')
sub('<main class="page tuto">', '<main class="page tuto"><button class="hs-demo-btn sm" data-hs="demo" data-sfx="tap">${hsIc("play")}<span>${t("Essayer une partie test")}</span><small>${t("1 minute, interactif")}</small></button>')
sub('sl="6.3"', 'sl="11.0"')
# v9.8 : collections saisonnières à venir
sub('<h2 class="h-sec">${t("Options")}</h2>', '${hsSeasonSoon()}<h2 class="h-sec">${t("Options")}</h2>')
# v9.6 : jauge des joueurs sur « Qui joue ? »
sub('<div class="count-row">\n      <div><span class="label">${t("Joueurs")}</span><span class="muted small">${t("de {min} \\xE0 {max}",{min:pu,max:cu})}</span></div>\n      ${Ia("count",e.players.length,pu,cu,t("Nombre de joueurs"),{big:!0})}\n    </div>', '${hsCountCard(e)}')
# v9.6 : en Dessin sans téléphones connectés, on dessine juste après avoir vu sa carte
sub('let b=Gs(_(),u);Ve(b),de={stage:"pass"},b.phase==="REPONSES"?x(Et,{replace:!0,anim:"fade"}):j("fade")},m)}', 'if(hsDrawInline(u))return;let b=Gs(_(),u);Ve(b),de={stage:"pass"},b.phase==="REPONSES"?x(Et,{replace:!0,anim:"fade"}):j("fade")},m)}')

# v10.1 : options en tête, « Toujours gratuit » en bas
_o0 = src.find('<h2 class="h-sec">${t("Options")}</h2>')
_o1 = src.find('</p>', src.find('<div class="shop-list">${n("mes-questions")}${n("sans-pub")}</div>', _o0)) + 4
assert _o0 > 0 and _o1 > _o0, 'options introuvables'
src = src[:_o0] + src[_o1:]
_f0 = src.find('<section class="free-block">')
_f1 = src.find('</section>', _f0) + len('</section>')
assert _f0 > 0
_free = src[_f0:_f1]
src = src[:_f0] + '${hsOptions(s)}' + src[_f1:]
_r0 = src.find('<button class="link-btn" data-act="restore">')
assert _r0 > 0
src = src[:_r0] + '${hsNoAds()}' + _free.replace('<section class="free-block">', '<section class="free-block hs-free-end">') + src[_r0:]
# v10.0 : la section saisonnière devient une collection
_k0 = src.find('<h2 class="h-sec hs-anchor" id="hs-sec-saisons">')
_k1 = src.find('${hsSeasonSoon()}', _k0)
assert _k0 > 0 and _k1 > _k0, 'saisons introuvable'
src = src[:_k0] + '${hsSeasonColl(s)}' + src[_k1 + len('${hsSeasonSoon()}'):]
_i0 = src.find('<section class="panel stack"><h2 class="h-sec">${t("Langue")}</h2>')
_i1 = src.find('</section>', _i0) + len('</section>')
assert _i0 > 0, 'section langue introuvable'
src = src[:_i0] + src[_i1:]
_h0 = src.find('<div class="home-actions">')
_h1 = src.find('</div>', src.find('M\\xEAme groupe, m\\xEAmes r\\xE8gles', _h0)) 
_h1 = _h1 + len('</div>')
assert _h0 > 0 and _h1 > _h0, 'accueil introuvable'
src = src[:_h0] + '<div class="home-actions">${hsHomeActions(s)}</div>' + src[_h1:]
src = src.replace("version {v} (web, test)", "version {v} (web, test)")
sub('${a(t("Mode"),', '${a(t("Mode de jeu"),')  # « Mode » = aussi le pack Mode (vêtements)
# v10.5 : dates « jour mois » sûres pour les langues où le navigateur n'a pas toujours les noms de mois
assert src.count('o.toLocaleDateString(Ee(),{day:"numeric",month:"long"}):')==1
src = src.replace('o.toLocaleDateString(Ee(),{day:"numeric",month:"long"}):', 'hsLD(o):')
assert src.count('new Date(e).toLocaleDateString(Ee(),{day:"numeric",month:"long",year:"numeric"})')==1
src = src.replace('new Date(e).toLocaleDateString(Ee(),{day:"numeric",month:"long",year:"numeric"})', 'hsLD(new Date(e),1)')
# v10.6 : notes des paires, verdict collectif, configurations rapides, groupes, contrats, trophées, affiche, profils, HORS SUJET+
sub('hsAddColls();', 'hsAddColls();hfAddPlus();')
sub('u=hsPost(hsGBtns(u));', 'u=hsPost(hsGBtns(hfFeat(u)));')
sub('o.length>0?m="partielle":m="defaite"', 'm="defaite"')
sub(':e==="partielle"?a?g(s,', ':e!=="victoire"&&s>0?a?g(s,')
sub('(Q.data.survival=li(Q.data.survival,e.result)),T(!0)}function Cu(', '(Q.data.survival=li(Q.data.survival,e.result)),(()=>{try{hfFinish(e)}catch(_x){console.error(_x)}})(),T(!0)}function Cu(')
sub('function ga(e,u){var d;', 'function ga(e,u){return hfAwards(e,u);var d;')
sub('<span class="award-ico">${A("trophy")}</span>', '<span class="award-ico">${s.emoji?hfIc(s.emoji,"hf-aw-ic"):A("trophy")}</span>')
sub('s.id==="tout"&&u.startsWith("pack:")', '(s.id==="tout"||s.id==="hs-plus")&&u.startsWith("pack:")')
exec(open(f'{W}/v11.py', encoding='utf8').read())
os.makedirs(f'{OUT}/lang', exist_ok=True)
open(f'{OUT}/index.html', 'w', encoding='utf8').write(src)

# 5. Fichiers de langue : seulement les paires choisies, traductions revues, textes de l'interface ajoutés
UI = {
 'Changer de question': {'en': 'Change question', 'es': 'Cambiar de pregunta', 'it': 'Cambia domanda', 'de': 'Frage wechseln', 'pt': 'Trocar de pergunta', 'nl': 'Andere vraag'},
 'Changer de question ?': {'en': 'Change the question?', 'es': '¿Cambiar de pregunta?', 'it': 'Cambiare domanda?', 'de': 'Frage wechseln?', 'pt': 'Trocar de pergunta?', 'nl': 'Andere vraag?'},
 'Tout le monde reçoit une nouvelle question. Mêmes joueurs, mêmes règles : on repasse juste le téléphone.': {
   'en': 'Everyone gets a new question. Same players, same rules: just pass the phone around again.',
   'es': 'Todos reciben una pregunta nueva. Mismos jugadores, mismas reglas: solo hay que volver a pasar el móvil.',
   'it': 'Tutti ricevono una nuova domanda. Stessi giocatori, stesse regole: basta ripassare il telefono.',
   'de': 'Alle bekommen eine neue Frage. Gleiche Spieler, gleiche Regeln: Das Handy geht einfach noch mal reihum.',
   'pt': 'Todo mundo recebe uma pergunta nova. Mesmos jogadores, mesmas regras: é só passar o celular de novo.',
   'nl': 'Iedereen krijgt een nieuwe vraag. Dezelfde spelers, dezelfde regels: geef de telefoon gewoon nog een keer door.'},
 'Nouvelle question': {'en': 'New question', 'es': 'Nueva pregunta', 'it': 'Nuova domanda', 'de': 'Neue Frage', 'pt': 'Nova pergunta', 'nl': 'Nieuwe vraag'},
 'Nouvelle question ! Repassez le téléphone.': {'en': 'New question! Pass the phone around again.', 'es': '¡Nueva pregunta! Volved a pasar el móvil.', 'it': 'Nuova domanda! Ripassate il telefono.', 'de': 'Neue Frage! Gebt das Handy wieder herum.', 'pt': 'Nova pergunta! Passem o celular de novo.', 'nl': 'Nieuwe vraag! Geef de telefoon weer door.'},
 'Réponse': {'en': 'Answer', 'es': 'Respuesta', 'it': 'Risposta', 'de': 'Antwort', 'pt': 'Resposta', 'nl': 'Antwoord'},
 'Changer de langue': {'en': 'Change language', 'es': 'Cambiar de idioma', 'it': 'Cambia lingua', 'de': 'Sprache ändern', 'pt': 'Mudar de idioma', 'nl': 'Taal wijzigen'},
}
order = [o['id'] for o in fr]
pack_of = {o['id']: o['pack'] for o in fr}
for l in LANGS:
    j = json.load(open(f'{W}/orig-{l}.json', encoding='utf8'))
    cur = {}
    for pk, txt in j['pairs']['pairs'].items():
        for line in txt.split('\n'):
            p = line.split('|')
            if len(p) == 3:
                cur[p[0]] = (p[1], p[2])
    rev = {}
    for n in (1, 2):
        f = f'{W}/out/{l}.{n}.txt'
        if os.path.exists(f):
            for line in open(f, encoding='utf8'):
                p = line.rstrip('\n').split('|')
                if len(p) == 3 and p[1].strip() and p[2].strip():
                    rev[p[0].strip()] = (p[1].strip(), p[2].strip())
    for line in open(f'{W}/in/{l}.1.txt', encoding='utf8').read().splitlines() + open(f'{W}/in/{l}.2.txt', encoding='utf8').read().splitlines():
        p = line.split('|')
        if p[0] not in rev and p[3].strip() and p[5] != 'fr-modifie':
            rev[p[0]] = (p[3], p[4])
    missing = [i for i in order if i not in rev]
    # Paire sans traduction valable : l'ancienne traduction plutôt que rien (signalé)
    for i in missing:
        if i in cur:
            rev[i] = cur[i]
    still = [i for i in order if i not in rev]
    packs = {}
    for i in order:
        if i in rev:
            packs.setdefault(final_pack(pack_of[i]), []).append(f'{i}|{rev[i][0]}|{rev[i][1]}')
    # Banque V14 : traduction du fichier multilingue (onglet de la langue)
    nnew = 0
    for r in V14_TABS[l.upper()]:
        qa, qb = (str(r[3] or '').replace('|', '/').replace('\n', ' ').strip(), str(r[4] or '').replace('|', '/').replace('\n', ' ').strip())
        if qa and qb and r[0] in V14_PACK:
            packs.setdefault(V14_PACK[r[0]], []).append(f'{r[0]}|{qa}|{qb}')
            nnew += 1
    for n in range(1, 16):
        f = f'{W}/trad/out/{l}.{n}.txt'
        if os.path.exists(f):
            for line in open(f, encoding='utf8'):
                q = line.rstrip('\n').split('|')
                if len(q) == 4 and q[0] in OLD_CLASSIQUE_IDS:
                    packs.setdefault('classique', []).append(f'{q[0]}|{q[1].strip()}|{q[2].strip()}')
    print(l, 'nouvelles traduites :', nnew)
    apply_audit(l, packs)
    j['pairs']['pairs'] = {pk: '\n'.join(v) for pk, v in packs.items()}
    ans = [a for a in j['pairs'].get('answers', '').split('\n') if a.split('|')[0] in set(order)]
    j['pairs']['answers'] = '\n'.join(ans)
    for k, v in UI.items():
        j['ui'][k] = v[l]
    for o in NEW_PACKS:
        j['ui'][o['title']], j['ui'][o['description']] = o[l]
    for k, v in MERGE['titles'].items():
        j['ui'][v['fr'][0]], j['ui'][v['fr'][1]] = v[l]
    for o in MERGE['lots']:
        j['ui'][o['fr'][0]], j['ui'][o['fr'][1]] = o[l]
    for k, v in MERGE['ui'].items():
        j['ui'][k] = v[l]
    for o in THEMES['packs']:
        j['ui'][o['title']], j['ui'][o['description']] = o[l]
    for k, v in THEMES['ui'].items():
        j['ui'][k] = v[l]
    for co in THEMES['collections']:
        j['ui'][co['title']] = co['i18n'][l]
    for k, v in ONLINE_TR.items():
        j['ui'][k] = v[l]
    apply_feat(l, j['ui'])
    for k in list(j['ui']):
        if '610 paires du pack Classique' in k:
            j['ui'][k.replace('610', str(NCLASS))] = j['ui'].pop(k).replace('610', str(NCLASS))
    open(f'{OUT}/lang/{l}.js', 'w', encoding='utf8').write(f'window.__hsLang&&window.__hsLang("{l}",' + json.dumps(j, ensure_ascii=False, separators=(',', ':')) + ');')
    print(l, 'revues:', sum(1 for i in order if os.path.exists(f'{W}/out/{l}.1.txt')), 'paires:', sum(len(v) for v in packs.values()), 'sans traduction revue:', len(missing), 'sans aucune:', still)
# 6. Nouvelles langues : interface traduite (tr13), Classique traduit, questions du fichier V14
T13 = f'{W}/tr13'
KEYS = json.load(open(f'{T13}/keys.json', encoding='utf8'))
GLOSS = json.load(open(f'{T13}/gloss.json', encoding='utf8'))
EN_UI = json.load(open(f'{W}/orig-en.json', encoding='utf8'))['ui']
TAB = {'zh': 'ZH-CN', 'zh-TW': 'ZH-TW'}
NEW_LANGS = []
for l, _name, _sp in json.load(open(f'{T13}/langs.json', encoding='utf8'))['langs']:
    parts = ['ui.1', 'ui.2', 'cl']
    if any(subprocess.run(['node', f'{T13}/check.mjs', l, pt_], capture_output=True).returncode for pt_ in parts):
        print(l, 'pas encore prêt'); continue
    ui = {k: k for k in EN_UI if re.fullmatch(r'[\d\s.,:%+\-–/]*', k)}
    tr = {}
    for pt_ in ('ui.1', 'ui.2'):
        for line in open(f'{T13}/out/{l}.{pt_}.txt', encoding='utf8'):
            if '|' in line:
                n, txt = line.rstrip('\n').split('|', 1)
                tr[int(n)] = txt.strip()
    for i, k in enumerate(KEYS):
        ui[k] = tr[i + 1]
    for fr_t, loc in GLOSS['gloss'][l]['packs'].items():
        ui[fr_t] = loc
    for k, v in THEMES['ui'].items():
        if l in v:
            ui[k] = v[l]
    for co in THEMES['collections']:
        ui[co['title']] = co['i18n'][l]
    for k, v in ONLINE_TR.items():
        ui[k] = v[l]
    apply_feat(l, ui)
    packs, answers, themes = {}, [], {}
    for line in open(f'{T13}/out/{l}.cl.txt', encoding='utf8'):
        q = line.rstrip('\n').split('|')
        if q[0] == 'P':
            packs.setdefault('classique', []).append(f'{q[1]}|{q[2].strip()}|{q[3].strip()}')
        elif q[0] == 'R':
            answers.append('|'.join(q[1:]))
        elif q[0] == 'T':
            themes[q[1]] = q[2].strip()
    for r in V14_TABS[TAB.get(l, l.upper())]:
        qa, qb = (str(r[3] or '').replace('|', '/').strip(), str(r[4] or '').replace('|', '/').strip())
        if qa and qb and r[0] in V14_PACK:
            packs.setdefault(V14_PACK[r[0]], []).append(f'{r[0]}|{qa}|{qb}')
    apply_audit(l, packs)
    j = {'ui': ui, 'pairs': {'pairs': {pk: '\n'.join(v) for pk, v in packs.items()}, 'themes': themes, 'answers': '\n'.join(answers)}}
    open(f'{OUT}/lang/{l}.js', 'w', encoding='utf8').write(f'window.__hsLang&&window.__hsLang("{l}",' + json.dumps(j, ensure_ascii=False, separators=(',', ':')) + ');')
    NEW_LANGS.append(l)
    print(l, 'paires', sum(len(v) for v in packs.values()), 'textes', len(ui))
# 7. Les 23 langues de la V19 : questions traduites ; interface en anglais (sauf noms des packs et des univers) en attendant
V19 = json.load(open(f'{W}/v19/new.json', encoding='utf8'))
CL23 = json.load(open(f'{W}/cl23/cl23.json', encoding='utf8'))
_en = open(f'{OUT}/lang/en.js', encoding='utf8').read()
import importlib.util as _ilu
_sp = _ilu.spec_from_file_location('tr23check', f'{W}/tr23/check.py'); _m = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_m)
TR23, TR23_SRC = _m.load_all(), _m.SRC  # traductions d'interface des 23 langues (tr23/out)
EN_FULL_UI = json.loads(_en[_en.index(',') + 1:_en.rindex(')')])['ui']
for l, _n, _lc, tab in L23:
    ui = dict(EN_FULL_UI)
    for n, txt in TR23.get(l, {}).items():
        ui[TR23_SRC[n - 1][0]] = txt
    apply_feat(l, ui)
    G = V19['gloss'][tab]  # noms de packs/univers du fichier V19 prioritaires (cohérence avec les questions)
    for fr_t, loc in list(G['packs'].items()) + list(G['univers'].items()):
        if loc and str(loc).strip():
            ui[fr_t] = str(loc).strip()
    packs = {}
    for rid, qa, qb in V19['tabs'][tab]:
        qa, qb = str(qa or '').replace('|', '/').replace('\n', ' ').strip(), str(qb or '').replace('|', '/').replace('\n', ' ').strip()
        if qa and qb and rid in V14_PACK:
            packs.setdefault(V14_PACK[rid], []).append(f'{rid}|{qa}|{qb}')
    apply_audit(l, packs)
    # v11 : pack Classique traduit (Excel de Dan du 11/12/2026, cl23/cl23.json)
    _cl = CL23[tab]
    packs['classique'] = [f'{r[0]}|{r[1]}|{r[2]}' for r in _cl]
    _ans = '\n'.join(f'{r[0]}|{r[3]}|{r[4]}' for r in _cl if r[3] and r[4])
    j = {'ui': ui, 'pairs': {'pairs': {pk: '\n'.join(v) for pk, v in packs.items()}, 'themes': {}, 'answers': _ans}}
    open(f'{OUT}/lang/{l}.js', 'w', encoding='utf8').write(f'window.__hsLang&&window.__hsLang("{l}",' + json.dumps(j, ensure_ascii=False, separators=(',', ':')) + ');')
    NEW_LANGS.append(l)
print('v19 : 23 langues', sum(1 for _ in L23))
print('audit traduit :', {l: len(v) for l, v in sorted(AUDIT_DONE.items())})
print('nouvelles langues prêtes :', NEW_LANGS)
print('index', len(src), 'paires FR', len(keep) + len(new) + len(bank_new), 'classique', NCLASS)
