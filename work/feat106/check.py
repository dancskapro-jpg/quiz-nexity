import sys,re
src=[l.split('|',1)[1] for l in open('/home/claude/hs-work/feat106/todo.txt',encoding='utf8').read().splitlines()]
f=sys.argv[1];L=open(f,encoding='utf8').read().strip().split('\n');bad=[]
if len(L)!=len(src):bad.append(('count',len(L)))
for i,l in enumerate(L):
    n,_,x=l.partition('|')
    if n!=str(i+1):bad.append(('num',i+1,n));continue
    if not x.strip():bad.append(('empty',n))
    ph=sorted(re.findall(r'\{\w+\}',src[i]));ph2=sorted(re.findall(r'\{\w+\}',x))
    if ph!=ph2:bad.append(('ph',n,ph,ph2))
    if 'HORS SUJET' in src[i] and 'HORS SUJET' not in x:bad.append(('brand',n))
print(f,'OK' if not bad else bad[:10])
