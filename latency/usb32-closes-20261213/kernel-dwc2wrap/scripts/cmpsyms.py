import sys
def load(p):
    d={}
    for l in open(p):
        f=l.rstrip('\n').split('\t')
        d[f[1]]=f
    return d
a,b=load(sys.argv[1]),load(sys.argv[2])
print(f"{sys.argv[1]}: {len(a)} symbols; {sys.argv[2]}: {len(b)} symbols")
oa=set(a)-set(b); ob=set(b)-set(a)
crc=[s for s in set(a)&set(b) if a[s][0]!=b[s][0]]
other=[s for s in set(a)&set(b) if a[s][0]==b[s][0] and a[s]!=b[s]]
print(f"only in first: {len(oa)}  only in second: {len(ob)}  CRC differ: {len(crc)}  other-field differ: {len(other)}")
for s in sorted(oa)[:20]: print(" only-first", a[s])
for s in sorted(ob)[:20]: print(" only-second", b[s])
for s in sorted(crc)[:50]: print(" crc", a[s], b[s])
for s in sorted(other)[:20]: print(" other", a[s], b[s])
sys.exit(1 if (oa or ob or crc) else 0)
