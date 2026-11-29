import json, re, sys
L = ['en','es','it','de','pt','nl','ar','ja','ko','tr','zh','zh-TW','id','hi','ru','pl','th','vi','sv']
src = json.load(open('/home/claude/hs-work/online_strings.json'))
try:
    out = json.load(open('/home/claude/hs-work/online_tr.json'))
except Exception as e:
    print('JSON invalide :', e); sys.exit(1)
err = []
for s in src:
    if s not in out: err.append(f'manque : {s}'); continue
    for l in L:
        v = out[s].get(l)
        if not v or not v.strip(): err.append(f'{s} [{l}] vide'); continue
        if sorted(re.findall(r'\{\w+\}', v)) != sorted(re.findall(r'\{\w+\}', s)): err.append(f'{s} [{l}] variables')
print('OK' if not err else '\n'.join(err[:40])); sys.exit(1 if err else 0)
