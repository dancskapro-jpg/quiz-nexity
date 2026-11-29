# Version artefact : les langues se chargent depuis les fichiers stockés de l'artefact (/_blob/…)
import json, hashlib, sys
W = '/home/claude/hs-work'
m = json.load(open(f'{W}/art_langs.json'))
src = open(f'{W}/build/index.html', encoding='utf8').read()
assert src.count('HS_LANG_URL=null') == 1
open(f'{W}/build-art/index.html', 'w', encoding='utf8').write(src.replace('HS_LANG_URL=null', 'HS_LANG_URL=' + json.dumps(m)))
# les fichiers de langue doivent être ceux qui ont été envoyés
print('ok')
