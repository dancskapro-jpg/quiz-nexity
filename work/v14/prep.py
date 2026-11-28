# Prépare la banque V14 : fautes FR corrigées (élisions), drapeaux « adultes » par mots-clés
import json, re, collections
W = '/home/claude/hs-work'
d = json.load(open(f'{W}/v14/v14.json'))
N2I = json.load(open(f'{W}/v14/name2id.json'))
ADULT_PACKS = {'boulot', 'maison', 'amour-couple', 'spicy'}
ELIDE = re.compile(r"\b([Dd])e ((?:acheter|organiser|éviter|assister|offrir|inviter|automatiser|arriver|apprendre|installer|aller|attendre|avoir|être|écouter|entrer|essayer|habiter|ouvrir|oublier|utiliser|emprunter|accepter|appeler|envoyer|expliquer|imaginer|investir|adopter|annuler|échanger|économiser|ajouter|améliorer|apporter|attraper|écrire|entendre|obtenir|occuper|observer)\b)")
ADULT = re.compile(r"\b(alcool\w*|bières?|vins?|cocktails?|champagnes?|whisky|vodka|rhum|ivres?|cuites?|gueule de bois|bars?|boîtes? de nuit|discothèques?|casinos?|paris sportifs|cigarettes?|fumer|tabac|sexe\w*|sexy|coquin\w*|préservatifs?|salaires?|patrons?|loyers?|crédits? immobiliers?|impôts?|hypothèque|divorce\w*|ex-femme|ex-mari)\b", re.I)
fixes, rows, adult = [], [], []
for r in d['Banque complète']:
    rid, pk, ty, a, b = r[0], N2I[r[1]], r[2], r[3], r[4]
    a2, b2 = ELIDE.sub(r"\1’\2", a), ELIDE.sub(r"\1’\2", b)
    if (a2, b2) != (a, b):
        fixes.append([rid, r[1], a, b, a2, b2])
    rows.append([rid, pk, ty, a2, b2])
    if pk not in ADULT_PACKS and (ADULT.search(a2.replace("sans alcool", "")) or ADULT.search(b2.replace("sans alcool", ""))):
        adult.append(rid)
json.dump({'rows': rows, 'fixes': fixes, 'adult': adult}, open(f'{W}/v14/fr_fixed.json', 'w'), ensure_ascii=False)
print('paires', len(rows), 'corrigées', len(fixes), 'adultes (hors packs 18+)', len(adult))
left = collections.Counter(m.group(0) for r in rows for q in r[3:5] for m in re.finditer(r"\b[Dd]e [aeiouéèêàâîôûAEIOUÉ]\w+", q))
print('reste :', left.most_common(12))
import random; random.seed(1)
for x in random.sample(adult, 8): print('  A', [r[3] + ' / ' + r[4] for r in rows if r[0] == x][0][:150])
