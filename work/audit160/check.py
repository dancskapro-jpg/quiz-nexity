import sys,re,glob
ok=True
for f in sys.argv[1:] or sorted(glob.glob('out/*.txt')):
    L=[l.rstrip('\n') for l in open(f,encoding='utf8') if l.strip()]
    ns=[];qs=[];err=[]
    for l in L:
        p=l.split('|')
        if len(p)!=3 or not p[1].strip() or not p[2].strip(): err.append(l[:60]); continue
        ns.append(int(p[0])); qs+= [p[1].strip(),p[2].strip()]
        for q in p[1:]:
            if not re.search(r'[?？؟;՞]\s*$',q.strip()): err.append('pas de ? : '+q[:60])
        if p[1].strip()==p[2].strip(): err.append('A==B '+p[0])
    if sorted(ns)!=list(range(1,161)): err.append(f'couverture {len(ns)} manquants {sorted(set(range(1,161))-set(ns))[:10]}')
    if len(set(qs))!=len(qs): err.append('doublons '+str(len(qs)-len(set(qs))))
    print(f, 'OK' if not err else err[:5]); ok&=not err
sys.exit(0 if ok else 1)
