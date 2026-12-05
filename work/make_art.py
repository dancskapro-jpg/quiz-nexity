# Version artefact : les 19 langues sont intégrées dans la page, compressées (gzip + base64),
# car l'app Claude ne sert pas les fichiers à part (HTTP 404 sur iPhone).
import json, gzip, base64, re
W = '/home/claude/hs-work'
src = open(f'{W}/build/index.html', encoding='utf8').read()
langs = re.findall(r'\{id:"([a-zA-Z-]+)",name:"[^"]*",speech:', src)
langs = [l for l in langs if l != 'fr']
# Les 23 langues de la V19 ne tiennent plus dans la page (limite 16 Mo) : fichiers à côté, compressés (gzip + base64)
import os
L23 = ['ca', 'ro', 'cs', 'da', 'nb', 'fi', 'hu', 'el', 'bg', 'he', 'sq', 'bs', 'eu', 'eo', 'fo', 'fa', 'bn', 'ta', 'ml', 'ka', 'kk', 'uz', 'mn']
os.makedirs(f'{W}/build-art/lang', exist_ok=True)
for l in L23:
    open(f'{W}/build-art/lang/{l}.txt', 'w').write(base64.b64encode(gzip.compress(open(f'{W}/build/lang/{l}.js', 'rb').read(), 9)).decode())
assert src.count('HS_LANG_URL=null') == 1
src = src.replace('HS_LANG_URL=null', 'HS_LANG_URL=' + json.dumps({l: ('lang/' + l + '.txt' if l in L23 else '#' + l) for l in langs}))
OLD = 'return r.text()})'
assert src.count(OLD) == 1
src = src.replace(OLD, 'return r.text()}).then(x=>/\\.txt$/.test(u)?hsGunzip64(x):x)')
src = src.replace('async function hsEmbedText(e){', 'async function hsGunzip64(s){let b=atob(s.replace(/\\s+/g,"")),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream("gzip"))).text()}async function hsEmbedText(e){', 1)
blocks = []
for l in [l for l in langs if l not in L23]:
    b64 = base64.b64encode(gzip.compress(open(f'{W}/build/lang/{l}.js', 'rb').read(), 9)).decode()
    body = '\n'.join(b64[i:i + 65536] for i in range(0, len(b64), 65536))
    blocks.append(f'<script type="text/plain" id="hslang-{l}">\n{body}\n</script>')
i = src.rindex('</body>') if '</body>' in src else len(src)
src = src[:i] + '\n'.join(blocks) + '\n' + src[i:]
open(f'{W}/build-art/index.html', 'w', encoding='utf8').write(src)
print('langues', len(langs), 'taille', len(src.encode()) // 1024, 'Ko')
