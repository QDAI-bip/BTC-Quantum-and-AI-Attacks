#!/usr/bin/env python3
"""Synthetische OP_RETURN-Ausgaben V und M. Keine Bitcoin-Software.
Tatsächliche Bytes der TxOuts, synthetische Blockreihenfolgen und Hashbäume.
Vektoren mit öffentlichen Testwerten. Kein Netzverkehr, keine privaten Schlüssel.
"""
import qday_shrincs_20261215 as q
from qday_timestamping_20261215 import entries, cost

def enc(data):
    l=len(data)
    prefix=(bytes([l]) if l<76 else b'\x4c'+bytes([l]) if l<256 else b'\x4d'+q.le(l,2))
    return bytes(8)+q.fld(b'\x6a'+prefix+data)

def parse(txout):
    # Die mögliche Gesamtgröße und die kanonische Rückkodierung legen alle Präfixe fest.
    if len(txout)<88 or len(txout)>4627:return None
    size=1 if txout[8]<253 else 3
    k=8+size+1
    push=1 if txout[k]<76 else 2 if txout[k]==76 else 3
    p=txout[k+push:]
    if txout!=enc(p):return None
    if p[:4]==b'TEST':
        n,rest=divmod(len(p)-4,72)
        if rest or not 1<=n<=64:return None
        return ('V',n,None,[(p[j:j+40],p[j+40:j+72]) for j in range(4,len(p),72)])
    if p[:4]==b'TESM':
        n,rest=divmod(len(p)-44,32)
        if rest or not 2<=n<=64:return None
        return ('M',n,p[4:44],[p[j:j+32] for j in range(44,len(p),32)])

def collect(blocks):
    return [p for block in blocks for cb,raw in block if not cb
            for p in (parse(raw),) if p is not None]

def mark(d,e,x,W,n,i):
    return q.h('ms',d,q.le(e,8),x,W,bytes([n]),bytes([i]),n=32)

def hits(d,e,x,pool):
    seen=set()
    for kind,n,W,ts in pool:
        if kind=='V':
            seen.update(('V',a) for a,t in ts if q.scan(d,e,x,a)==t)
        else:
            seen.update(('M',W,n,i) for i,t in enumerate(ts) if t==mark(d,e,x,W,n,i))
    return seen

def leaf(i,a):return q.h('bl',bytes([i]),a)
def node(k,L,R):return q.h('bn',bytes([k]),L,R)
def seal(n,b):return q.h('seal',bytes([n]),b)
def tree(A):
    n=len(A)
    depth=(n-1).bit_length()
    lev=[[leaf(i,a) for i,a in enumerate(A)]+
         [q.h('pad',bytes([n]),bytes([i])) for i in range(n,2**depth)]]
    for k in range(depth):
        row=lev[k]
        lev.append([node(k,row[i],row[i+1]) for i in range(0,len(row),2)])
    return seal(n,lev[-1][0]),[b''.join(lev[k][(i>>k)^1] for k in range(depth)) for i in range(n)]

def valid(pool,loc,d,e,x,a):
    # Nur die Prüfung des historischen Ankers. Das U und M gelten hier als vorgeprüft.
    if len(loc)<2:return False
    b=int.from_bytes(loc[:2],'little')
    if b>=len(pool):return False
    kind,n,W,ts=pool[b]
    if n>1 and len(loc)<3:return False
    i=loc[2] if n>1 else 0
    if i>=n:return False
    proof=loc[2+int(n>1):]
    if kind=='V':return not proof and ts[i]==(a,q.scan(d,e,x,a))
    if len(proof)!=40*(n-1).bit_length():return False
    y=leaf(i,a)
    for k in range(len(proof)//40):
        v=proof[40*k:40*k+40]
        y=node(k,v,y) if i>>k&1 else node(k,y,v)
    return seal(n,y)==W and ts[i]==mark(d,e,x,W,n,i)

def verify_profiles():
    d,e=q.D,q.E0
    count=0
    for n in range(1,65):
        A=[q.h('example',bytes([i])) for i in range(n)]
        X=[q.h('secret-test',bytes([i])) for i in range(n)]
        V=enc(b'TEST'+b''.join(a+q.scan(d,e,x,a) for x,a in zip(X,A)))
        assert len(V)==entries(n,'V')
        if n==1:
            M=W=None
            assert V==q.data_out(A[0],q.scan(d,e,X[0],A[0]))
        else:
            W,paths=tree(A)
            M=enc(b'TESM'+W+b''.join(mark(d,e,x,W,n,i) for i,x in enumerate(X)))
            assert len(M)==entries(n,'M')
        blocks=[[(True,V),(False,b''),(False,V)],[(False,V)],[(False,M or b'')]]
        pool=collect(blocks)
        assert len(pool)==2+(n>1)
        for out in ([V,M] if M else [V]):
            for bad in [out+b'\0',out[:-1],q.flip(out),out[:8]+q.flip(out[8:])]:
                assert parse(bad) is None
        for i,(x,a) in enumerate(zip(X,A)):
            pos=bytes([i]) if n>1 else b''
            lv=q.le(0,2)+pos
            assert valid(pool,lv,d,e,x,a)
            assert valid(pool,q.le(1,2)+pos,d,e,x,a)
            assert hits(d,e,x,pool[:2])=={('V',a)}
            for bad in [lv+b'\0',lv[:-1],q.le(3,2)+pos,q.le(1,2)+bytes([n])]:
                assert not valid(pool,bad,d,e,x,a)
            assert not valid(pool,lv,d,e,x,q.flip(a))
            count+=1
            if M:
                lm=q.le(2,2)+pos+paths[i]
                assert valid(pool,lm,d,e,x,a)
                for bad in [lm[:-1],lm+b'\0',lm[:2]+q.flip(lm[2:]),lm[:3]+q.flip(lm[3:])]:
                    assert not valid(pool,bad,d,e,x,a)
                assert not valid(pool,lm,d,e,x,q.flip(a))
                assert not valid(pool,lm,d,e+1,x,a)
                assert hits(d,e,x,pool)=={('V',a),('M',W,n,i)}
                count+=1
    assert parse(enc(b'TEST'+bytes(65*72))) is None
    assert parse(enc(b'TESM'+bytes(40+32))) is None
    assert parse(enc(b'TESM'+bytes(40+65*32))) is None
    assert parse(enc(b'TEST'+bytes(72*3+1))) is None
    assert count==4159
    print("V(1..64) und M(2..64),",count,"gültige Plätze, Längengrenzen, Mutation, Konflikte und Kopien geprüft.")
    for s in (1,3,10):
        for kind in ('V','M'):
            options=[]
            for n in range(1 if kind=='V' else 2,65):
                size=cost(s,int(n>1)+(40*(n-1).bit_length() if kind=='M' else 0)).vb
                options.append((size+entries(n,kind)/n,n,size))
            print("Minimum über n=1..64 (M ab 2), Tiefe",s,kind,"(Gesamt, n, C)",min(options))

def conservative(early=2048):
    profile={2048:b'\x06',1280:b'\x07'}[early]
    d=q.h('ctx',q.G,profile,q.le(q.E0),q.P)
    def length(j):return q.STEPS if j else early
    def head(j):return q.leaf(d,j,q.chain(d,j,q.tail(d,j),length(j)))
    # (Ebene ab Blatt, Index), 000 ist das einzige kurze Blatt.
    nodes={(7,0):head(0),(0,1023):q.reserve(d,q.Q)}
    nodes.update({(0,i):head(i-127) for i in range(128,1023)})
    for k in range(10):
        for i in range(2**(9-k)):
            if (k,2*i) in nodes:
                nodes[k+1,i]=q.node(d,k,i,nodes[k,2*i],nodes[k,2*i+1])
    U=q.h('root',d,nodes[10,0])
    def check(k,i,y):
        for level in range(k,10):
            sibling=nodes[level,i^1]
            y=q.node(d,level,i//2,sibling,y) if i&1 else q.node(d,level,i//2,y,sibling)
            i//=2
        return q.h('root',d,y)
    assert len(nodes)==2*897-1
    for j in range(897):
        k,i=(7,0) if j==0 else (0,j+127)
        assert check(k,i,nodes[k,i])==U
        assert check(k,i,q.flip(nodes[k,i]))!=U
    slots=895*2048+early
    for a in [0,early-1,early,early+1,slots-1]:
        if a<early:j,r=0,a
        else:
            j,r=divmod(a-early,2048)
            j+=1
        x=q.chain(d,j,q.tail(d,j),length(j),r+1)
        y=q.leaf(d,j,q.chain(d,j,x,r+1))
        assert check(7,0,y)==U if j==0 else check(0,j+127,y)==U
    assert cost(3).row()==(422,881,221)
    print("Kurzes Präfix 000. Alle 897 Pfade geprüft, U",U.hex())
    print("Frühe C in B, WU, vB",cost(3).row(),"Laufzeit",slots/q.Y,"Modelljahre")
    if early==1280:
        assert slots>=100*q.Y
        assert (cost(3).wu-4*93,cost(10).wu-4*93)==(509,789)
        assert early*789 < 2048*509
        print("Erstes Segment",early,"Schritte. Mindestbasis 60 B, 509 WU statt 789.")
        print("Schritte pro WU am kleinsten Inputprofil",early/509,2048/789)
        print("Obergrenze Schritte (2 Ziele) früh",early*(q.LIMIT//cost(3).wu))
        return
    print("Zeitpfad Blockobergrenzen für C mit zwei Outputs, (Tiefe, T, C je Block, Schritte)")
    for s,t in [(10,2048),(3,2048),(1,4096)]:
        cap=q.LIMIT//cost(s).row()[1]
        print(s,t,cap,t*cap)
if __name__=='__main__':
    if not __debug__:raise SystemExit("Assertions aktivieren")
    verify_profiles()
    conservative()
    conservative(1280)
    print("Alle ausgeführten Modellprüfungen erfolgreich.")
