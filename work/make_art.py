# Version artefact : les 19 langues sont intégrées dans la page, compressées (gzip + base64),
# car l'app Claude ne sert pas les fichiers à part (HTTP 404 sur iPhone).
import json, gzip, base64, re
W = '/home/claude/hs-work'
src = open(f'{W}/build/index.html', encoding='utf8').read()
langs = re.findall(r'\{id:"([a-zA-Z-]+)",name:"[^"]*",speech:', src)
langs = [l for l in langs if l != 'fr']
assert src.count('HS_LANG_URL=null') == 1
src = src.replace('HS_LANG_URL=null', 'HS_LANG_URL=' + json.dumps({l: '#' + l for l in langs}))
blocks = []
for l in langs:
    b64 = base64.b64encode(gzip.compress(open(f'{W}/build/lang/{l}.js', 'rb').read(), 9)).decode()
    body = '\n'.join(b64[i:i + 65536] for i in range(0, len(b64), 65536))
    blocks.append(f'<script type="text/plain" id="hslang-{l}">\n{body}\n</script>')
i = src.rindex('</body>') if '</body>' in src else len(src)
src = src[:i] + '\n'.join(blocks) + '\n' + src[i:]
open(f'{W}/build-art/index.html', 'w', encoding='utf8').write(src)
print('langues', len(langs), 'taille', len(src.encode()) // 1024, 'Ko')
