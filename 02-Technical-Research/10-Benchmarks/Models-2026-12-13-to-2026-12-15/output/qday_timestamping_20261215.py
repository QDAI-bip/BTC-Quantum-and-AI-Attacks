#!/usr/bin/env python3
"""Labortest für Q-Day-OP_RETURN-Profile. Keine Netzabfrage.
Eine optionale Eingabedatei wird nur nach SHA-256-Abgleich mit dem
öffentlichen IETF-Entwurfsvektor D.5 Nr. 1 gelesen, kein allgemeiner OTS-Parser.
"""
from io import BytesIO
from hashlib import sha256
from pathlib import Path
import sys
import qday_shrincs_20261215 as q

def sha(b):return sha256(b).digest()
def vnum(f):
    n=0
    for shift in range(0,35,7):
        x=f.read(1)[0]
        n|=(x&127)<<shift
        if x<128:return n
    raise ValueError()
def vector(filename):
    data=Path(filename).read_bytes()
    if sha(data).hex()!='2c1ec4cbe4779d8d598b0f9b951d8d2b351b85ab1d9ad4fe0f897f0b8dd7fd97':
        raise ValueError("Nur Vektor D.5 Nr. 1")
    f=BytesIO(data)
    f.seek(33)
    ini=f.read(32)
    found=[]
    def walk(b,ops):
        while True:
            t=f.read(1)[0]
            more=t==255
            if more:t=f.read(1)[0]
            if t==0:
                kind=f.read(8)
                raw=f.read(vnum(f))
                if kind.hex()=='0588960d73d71901':
                    found.append((vnum(BytesIO(raw)),b,ops))
            else:
                arg=b''
                if t in (240,241):
                    arg=f.read(vnum(f))
                    nxt=(b+arg if t==240 else arg+b)
                elif t==8:nxt=sha(b)
                else:raise ValueError(t)
                walk(nxt,ops+[(t,arg,nxt)])
            if not more:return
    walk(ini,[])
    assert f.tell()==len(data) and len(found)==1
    height,header,ops=found[0]
    assert height==957289 and len(ops)==82
    assert header.hex()=='81383c9ce0d3174bcc6c352a0a821f9e5151e0bc608322ace6aeecccff3c43ef'
    target=ops[38][2]
    assert target.hex()=='878ee9c822747574b60f547a26d7e68f6fe1eb095a7776dbb3ffa53eb6ef8ee0'
    assert any(b'\x6a\x20'+target in cur for _,_,cur in ops[39:])
    print("Vektor D.5",height,len(data),len(ops),"Operationen")
    print("Anker",target.hex(),"\nHeader-Merkle-Root",header.hex())
    print("Teilpfad",[(i+1,hex(t),len(v)) for i,(t,v,_) in enumerate(ops[:39]) if v])
    args=sum(len(v) for t,v,_ in ops[:39])
    assert args==532
    return ini,ops

def compact(ini,ops):
    # Fester Adapter für genau die öffentliche Form von Vektor 1.
    idx=[2,4,10,12,14]+list(range(19,39,2))
    directions=sum((ops[k][0]==241)<<i for i,k in enumerate(idx))
    packed=bytes([2,3,10])+q.le(directions,2)+b''.join(v for _,v,_ in ops[:39])
    assert len(packed)==537
    def replay(w):
        f=BytesIO(w)
        a,b,c=f.read(3)
        assert (a,b,c)==(2,3,10)
        d=int.from_bytes(f.read(2),'little')
        assert d<1<<15
        def path(x,s,n):
            for i in range(s,s+n):
                y=f.read(32)
                x=sha(y+x if (d>>i)&1 else x+y)
            return x
        x=path(sha(ini+f.read(16)),0,a)
        x=sha(x+f.read(8))
        x=path(sha(x+f.read(16)),a,b)
        x=sha(f.read(4)+x+f.read(8))
        x=path(x,a+b,c)
        assert not f.read(1)
        return x
    assert replay(packed)==ops[38][2]
    assert replay(packed[:3]+q.flip(packed[3:]))!=ops[38][2]
    assert replay(packed[:-1]+q.flip(packed[-1:]))!=ops[38][2]
    print("Teilbeweis bis OP_RETURN nachgerechnet, Länge",len(packed))
    print("C Beispiel spät / früh",cost(10,538).vb,cost(1,538).vb)
def cost(s,extra=0):return q.payment(143+40*s+extra)
def op_size(n):
    payload=(4+n)
    script=1+(1 if payload<=75 else 2 if payload<256 else 3)+payload
    return 8+len(q.cs(script))+script
def entries(n,kind):
    return op_size(72*n if kind=='V' else 40+32*n)
def test_prices():
    print("Anzahl | Liste: Output, C, Anteil, Gesamt | Wurzel + Marker: Output, C, Anteil, Gesamt")
    for s in (10,1):
        for n in (1,2,3,4,8,16,64):
            d=(n-1).bit_length()
            out=[]
            for kind in ('V','M'):
                charge=entries(n,kind)
                c=cost(s,int(n>1)+(40*d if kind=='M' else 0))
                out.append((charge,c.vb,charge/n,c.vb+charge/n))
            print(s,n,*out)
    assert cost(1).row()==(340,799,200)
    assert cost(10).row()==(702,1161,291)
    assert entries(1,'V')==entries(1,'M')==88
    assert entries(4,'V')==307 and entries(4,'M')==184
    assert entries(64,'V')==4627
    print("OTS Diensttiefe, Adapter, C mit spätem und frühem Pfad:")
    for d in (0,4,10,16,20,24,25):
        p=46+32*d+(d+7)//8
        print(d,p,cost(10,1+p).vb,cost(1,1+p).vb)
    for r in range(3):
        assert max(3,r+6)>5
        assert max(3,r+3)<=5
    print("Eigene A mit 42B-Rückgeld plus C früh/spät",207+cost(1).vb,207+cost(10).vb)
    print("Je zehn Kalendergeschwister vollständig im Datenträger",op_size(72+400),cost(0).vb)
    for k in range(11):
        net=cost(10-k).vb+op_size(72+40*k)
        print("Verlagerung",k,"C",cost(10-k).vb,"Gesamt",net)
def grouped():
    D=q.D
    a=[q.h('a',q.le(i)) for i in range(4)]
    x=bytes(range(40))
    e=q.E0
    def leaf(i,a):return q.h("bl",q.le(i,1),a)
    def f(k,l,r):return q.h("bn",q.le(k,1),l,r)
    def seal(r):return q.h("seal",b'\x04',r)
    def mark(i,w):return q.h("ms",D,q.le(e,8),x,w,b'\x04',q.le(i,1),n=32)
    def proofroot(i,a,sibs):
        assert 0<=i<4 and len(sibs)==2
        y=leaf(i,a)
        for k,v in enumerate(sibs):
            y=f(k,v,y) if (i>>k)&1 else f(k,y,v)
        return seal(y)
    u=[leaf(i,m) for i,m in enumerate(a)]
    v=[f(0,u[i],u[i+1]) for i in (0,2)]
    w=seal(f(1,*v))
    for i in range(4):
        path=[u[i^1],v[(i>>1)^1]]
        assert proofroot(i,a[i],path)==w
        assert proofroot(i,q.flip(a[i]),path)!=w
        assert proofroot(i,a[i],path[::-1])!=w
        assert mark(i,w)!=mark(i^1,w) and mark(i,w)!=mark(i,q.flip(w))
    # Zwei unterschiedliche Positionen mit demselben x bleiben von beiden Geräten erkennbar.
    tags=[mark(0,w),bytes(32),mark(2,w),bytes(32)]
    hits={i for i,t in enumerate(tags) if t==mark(i,w)}
    assert hits=={0,2}
    print("Vierergruppe, Position, verändertes Blatt, Pfad, Wurzel und zwei Treffer geprüft.")
def fast():
    # Eigenes Profil und eigener Context, reservierte Position und Beweislänge unverändert.
    D=q.h("ctx",q.G,b'\x05',q.le(q.E0),q.P)
    T=4096
    def step(j,t,x):return q.h("step",D,q.le(j,2),q.le(t,2),x)
    def descend(j,start,end,x):
        p=q.prefix(40,"step")+q.fld(D)+q.fld(q.le(j,2))+b'\x02'
        from hashlib import shake_256
        for t in range(start,end,-1):
            x=shake_256(p+q.le(t,2)+b'\x28'+x).digest(40)
        return x
    def inner(k,i,l,r):return q.h("fast-node",D,q.le(k,1),q.le(i,2),l,r)
    def root(a,b):return q.h('fast-root',D,a,b)
    def head(j):return q.leaf(D,j,descend(j,T,0,q.tail(D,j)))
    a=head(0)
    table=[[head(j) for j in range(1,512)]+[q.reserve(D,q.Q)]]
    for k in range(9):
        ls=table[-1]
        table.append([inner(k,i//2,ls[i],ls[i+1]) for i in range(0,len(ls),2)])
    b=table[-1][0]
    U=root(a,b)
    def right(i,y):
        for k in range(9):
            s=table[k][i^1]
            y=inner(k,i>>1,s,y) if i&1 else inner(k,i>>1,y,s)
            i>>=1
        return root(a,y)
    assert right(511,q.reserve(D,q.Q))==U
    assert right(511,q.reserve(D,q.flip(q.Q)))!=U
    for j in range(1,512):assert right(j-1,table[0][j-1])==U
    for index in (0,1,4094,4095,4096,4097,512*T-1):
        j,r=divmod(index,T)
        x=descend(j,T,r+1,q.tail(D,j))
        assert descend(j,r+1,r,x)==step(j,r+1,x)
        y=q.leaf(D,j,descend(j,r+1,0,x))
        assert (root(y,b) if j==0 else right(j-1,y))==U
    print("Profil mit frühem Kurzpfad, 512 x 4096, alle rechten Pfade und Übergänge.",U.hex())
if __name__=='__main__':
    if not __debug__:raise SystemExit("Assertions aktivieren")
    test_prices()
    grouped()
    fast()
    if len(sys.argv)>1:compact(*vector(sys.argv[1]))
    else:print("Öffentlicher D.5-Vektor ausgelassen, für ihn optional Dateipfad angeben.")
    print("Alle ausgeführten Modellprüfungen erfolgreich.")
