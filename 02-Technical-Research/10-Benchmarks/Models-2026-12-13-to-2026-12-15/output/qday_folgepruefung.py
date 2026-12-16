#!/usr/bin/env python3
"""BIP Q-Day 14.12.2026. Nur Standardbibliothek ab Python 3.9.
Reproduziert Serialisierungsgrößen, Prüfbedingungen des Zeitmodells und
Hashpfade aus dem Forschungsjournal. Kein Bitcoin-, PQ- oder EC-Signierer.
Alle Testbytes sind öffentlich. --voll berechnet die ganze Segmentwurzel.
"""
from hashlib import shake_256
from time import perf_counter
from dataclasses import dataclass
import argparse

P = 128
K = 0  # Maßgebliches Modell ab Abschnitt 06 des Journals
DEPTH = 14
T = 1024
ADEPTH = 10

def le(x, n=8):
    return x.to_bytes(n, "little")

def cs(n):
    if n < 253:
        return bytes([n])
    for k, tag in [(2,253),(4,254),(8,255)]:
        if n < 1 << (8*k):
            return bytes([tag])+le(n,k)
    raise ValueError(n)

def field(b):
    return cs(len(b))+b

def digest(n, tag, *items):
    t = tag.encode("ascii")
    return shake_256(b"QD2"+bytes([n,len(t)])+t+b"".join(field(i) for i in items)).digest(n)

def H(tag,*a):
    return digest(40,tag,*a)

def J(tag,*a):
    return digest(64,tag,*a)

seed = bytes(range(40))
pub = bytes(range(32))

def chain(j,x,high,low=0):
    # Optimierte Vorverarbeitung der konstanten Bytes des Tags, P und j.
    prefix = b"QD2"+bytes([40,4])+b"step"+field(pub)+field(le(j,4))+b"\x02"
    for t in range(high,low,-1):
        x = shake_256(prefix+le(t,2)+b"\x28"+x).digest(40)
    return x

def uj(j):
    return H("tail",seed,pub,le(j,4))

def segment(j):
    return H("segment",pub,le(j,4),chain(j,uj(j),T))

def parent(tag,k,x,y):
    return H(tag,bytes([k]),x,y)

def tree(tag,leaves,j):
    assert len(leaves) >= 1 and len(leaves)&(len(leaves)-1)==0
    assert 0<=j<len(leaves)
    path=[]
    while len(leaves)>1:
        path.append(leaves[j^1])
        leaves=[parent(tag,len(path)-1,leaves[i],leaves[i+1]) for i in range(0,len(leaves),2)]
        j >>= 1
    return leaves[0],path

def ascend(tag,x,j,path):
    if not 0<=j<1<<len(path) or any(len(y)!=40 for y in path):
        return None
    for k,y in enumerate(path):
        x=parent(tag,k,y,x) if (j>>k)&1 else parent(tag,k,x,y)
    return x

def segroot(e,x,path):
    j,r=divmod(e,T)
    if len(path)!=DEPTH or len(x)!=40:
        return None
    leaf=H("segment",pub,le(j,4),chain(j,x,r+1))
    return ascend("branch",leaf,j,path)

def seal(leaf,i,path):
    if len(path)>ADEPTH:
        return None
    v=ascend("batch",leaf,i,path)
    return H("seal",bytes([len(path)]),v) if v is not None else None

def interval(e):
    b=P*(e+1)
    return P*e,b,b+K,b+K+P

def period(h):
    return (h-K)//P-1

def a_time(e,ha,h,u):
    return (e>=1 and e==period(h) and u<P*e and P*e<=ha<P*(e+1))

def d_time(e,h,u):
    return e>=1 and e==h//P and u<P*e

def changed(v):
    return bytes([v[0]^1])+v[1:]

def scripts(n=40, nout=2):
    # Synthetisches Versionsbyte, keine Zuweisung eines Witness-Programms.
    return [le(1000+i)+field(bytes([0x60,n])+bytes([i])*n) for i in range(nout)]

def baseparts(outs):
    return (le(2,4),cs(1)+bytes(range(36))+field(b"")+bytes([255])*4+
            cs(len(outs))+b"".join(outs),le(0,4))

def intent(m,e,b,t,v):
    # Nullbytes statt Netz-Genesis nur für diese Testvektoren.
    return J("intent",bytes(32),bytes([m]),le(e),b,t,v,le(0,4))

def check_hashes(full):
    start=perf_counter()
    j=97
    e=j*T+338
    assert chain(j,uj(j),T,T-1)==H("step",pub,le(j,4),le(T,2),uj(j))
    # Ohne --voll nur das getestete Segment ausrechnen, restliche Blätter synthetisch.
    leaves=[segment(i) if full or i==j else H("dummy",le(i,4)) for i in range(1<<DEPTH)]
    R,path=tree("branch",leaves,j)
    x=chain(j,uj(j),T,e%T+1)
    assert segroot(e,x,path)==R
    assert segroot(e,changed(x),path)!=R
    assert segroot(e+1,x,path)!=R
    assert segroot(e+T,x,path)!=R
    assert segroot(e,x,path[:-1])!=R
    assert segroot(e,x,[changed(path[0])]+path[1:])!=R
    for r in (0,1,511,1022,1023):
        value=chain(j,uj(j),T,r+1)
        assert segroot(j*T+r,value,path)==R
    assert segroot(e-1,chain(j,x,e%T+1,e%T),path)==R
    F=H("backup",bytes(64))
    U=H("hybrid",pub,R,F)
    v=le(4000)+field(b"\x60\x28"+U)
    b=bytes(range(32))
    outs=scripts()
    tx=b"".join(baseparts(outs))
    M=intent(2,e,b,tx,v)
    for old in [intent(3,e,b,tx,v),intent(2,e+1,b,tx,v),intent(2,e,changed(b),tx,v),
                intent(2,e,b,tx,changed(v)),intent(2,e,b,b"".join(baseparts(outs[::-1])),v)]:
        assert old!=M
    for i in range(len(tx)):
        assert intent(2,e,b,tx[:i]+changed(tx[i:]),v)!=M
    for i in range(len(v)):
        assert intent(2,e,b,tx,v[:i]+changed(v[i:]))!=M
    leaf=H("secret-leaf",M,x)
    for d in range(ADEPTH+1):
        a=(1<<d)//3
        group=[H("dummy",le(i)) for i in range(1<<d)]
        group[a]=leaf
        w,proof=tree("batch",group,a)
        sealed=H("seal",bytes([d]),w)
        assert seal(leaf,a,proof)==sealed
        assert seal(H("secret-leaf",changed(M),x),a,proof)!=sealed
        assert seal(leaf,1<<d,proof) is None
        if d:
            assert seal(leaf,a^1,proof)!=sealed
            assert seal(leaf,a,[changed(proof[0])]+proof[1:])!=sealed
    assert seal(leaf,a,proof+[bytes(40)]) is None
    # Platzhalter, keine Signatursimulation.
    tau=bytes(406)
    signed=H("signed-leaf",M,bytes(169),tau)
    assert signed!=H("signed-leaf",M,bytes(169),changed(tau))
    assert signed!=H("signed-leaf",changed(M),bytes(169),tau)
    print("Vollständiger Baum" if full else "Teilbaum mit Testblättern")
    for title,val in (("R",R),("x",x),("U",U),("M",M),("L",leaf),("W10",sealed)):
        print(title,val.hex())
    print("Hashteil inklusive Tests, s",round(perf_counter()-start,3))


def s_period(h,u):
    e=period(h)
    a=e-(u//P+1)
    if e<1 or a<0 or a>=65536:
        return None
    return divmod(a,2048)

def check_short():
    start=perf_counter()
    branches=[]
    for j in range(32):
        head=chain(j,uj(j),2048)
        branches.append(H("segment",pub,le(j,4),head))
    R,_=tree("branch",branches,0)
    for u in (127,128,1000000,1000063):
        base=u//P+1
        assert s_period(P*base,u) is None
        for a in range(65536):
            h=P*(base+a+1)
            assert s_period(h,u)==s_period(h+P-1,u)==divmod(a,2048)
        assert s_period(P*(base+65537),u) is None
        assert d_time(base+65537,P*(base+65537),u)
    for a in (0,1,2046,2047,2048,2049,65534,65535):
        j,r=divmod(a,2048)
        _,path=tree("branch",branches,j)
        val=chain(j,uj(j),2048,r+1)
        leaf=H("segment",pub,le(j,4),chain(j,val,r+1))
        assert ascend("branch",leaf,j,path)==R
    F=H("backup",bytes(64))
    U=H("hybrid-short",pub,R,F)
    assert U!=H("hybrid",pub,R,F)
    print("H5 Wurzel",R.hex(),"\nH5 Programm",U.hex())
    print("H5 einschließlich Randtests, s",round(perf_counter()-start,3))

def check_timing():
    assert K==0
    count=0
    for e in [1,2,1023,1024,7813,65535,65536,2**24-2]:
        a,b,c,d=interval(e)
        assert b==c and d==interval(e+1)[2]
        assert a_time(e,a,c,a-1) and a_time(e,b-1,d-1,a-1)
        assert not a_time(e,a,c,a)
        assert not a_time(e,a-1,c,a-1)
        assert not a_time(e,b-1,c-1,a-1)
        assert not a_time(e,b-1,d,a-1)
        assert d_time(e,a,a-1) and d_time(e,b-1,a-1)
        assert not d_time(e,b,a-1)
        for ha in range(a-1,d+1):
            for h in range(c-1,d+1):
                assert a_time(e,ha,h,a-1)==(a<=ha<b and c<=h<d)
                count+=1
    print("Kombinationen A/C",count)
    # Prüfe die Schwäche der Altersregel gegenüber dem absoluten Abschluss.
    b=128*(7813+1)
    assert b==1000192
    delay=6
    ha=b
    h=b+delay
    assert h-ha>=delay and not a_time(7813,ha,h,1000000)
    # Bei Freigabe um einen Block zu früh bleibt ein zulässiger Ort.
    assert a_time(7813,b-1,b,1000000)

@dataclass(frozen=True)
class Size:
    base: int
    extra: int
    @property
    def raw(self): return self.base+self.extra
    @property
    def wu(self): return 4*self.base+self.extra
    @property
    def vb(self): return (self.wu+3)//4
    def row(self): return self.base,self.extra,self.raw,self.wu,self.vb

def tx(n,program=40,nout=2,extra_out=None):
    outputs=scripts(program,nout)
    if extra_out is not None:
        outputs.append(extra_out)
    a,b,c=baseparts(outputs)
    stripped=a+b+c
    wire=a+b"\x00\x01"+b+cs(1)+field(bytes(n))+c
    return Size(len(stripped),len(wire)-len(stripped))

def direct(pk,sig,program=40):
    return tx(97+pk+sig,program)

def timed(pk,sig,d,program=40):
    return tx(97+pk+sig+3+d*program,program)

def secret(seg,d,program=40):
    return tx(97+program*(seg+2)+3+d*program,program)

def vector():
    print("Vektor | Wurzeln, Tiefe, Plätze, Zusatz Coinbase, C, Anteil, Bytes Puffer")
    for roots in (1,5,6,128):
        extra=len(field(bytes(42+40*roots)))-len(field(bytes(38)))
        assert extra==4+40*roots+2*(roots>=6)
        for depth in (0,1,2,10):
            c=tx(97+40*(5+2)+4+40*depth)
            n=roots*2**depth
            print(roots,depth,n,extra,c.vb,c.vb+extra/n,256*roots*40)
            if roots==128 and depth==2:
                assert (extra,c.row(),extra/n+c.vb)==(5126,(153,467,620,1079,270),280.01171875)
    assert 52_596*44==2_314_224
    print("H5, d=0 mit 1, 2, 6 und 10 bestätigten Ankern")
    for n in (1,2,6,10):
        print(n,secret(5,0).vb+44*n)

def report():
    assert len(cs(252))==1 and len(cs(253))==3
    assert tx(64,32).row()==(137,68,205,616,154)
    assert tx(64,40).vb==170
    assert direct(169,406).row()==(153,678,831,1290,323)
    assert timed(169,406,0).vb==324
    assert secret(14,0).row()==(153,746,899,1358,340)
    assert secret(5,0).row()==(153,386,539,998,250)
    opret=le(0)+field(b"\x6a\x2c"+b"TEST"+bytes(40))
    assert len(opret)==55
    assert len(field(bytes(82)))-len(field(bytes(38)))==44
    assert tx(64,32,1,opret).vb==166
    print("Profil                Basis   Wit   Byte    WU    vB   Obergrenze")
    rows=[("P2TR",tx(64,32)),("Referenz 42B",tx(64)),("Sonderfall",tx(137))]
    for n,q,s in [("SQ-I",83,200),("SQ-III",129,306),("SQ-V",169,406),
                  ("SH-min",48,548),("SH-8",48,660),("SH-16",48,789),
                  ("SH-max",48,4619),("SH-frei",48,5777),("ML-44",1312,2420),
                  ("SLH-128s",32,7856),("SLH-256s",64,29792)]:
        rows.append(("D "+n,direct(q,s)))
    rows.append(("Reserve",tx(97+40+64+29792)))
    for n,t in rows:
        print(f"{n:20}",*(f"{v:6}" for v in (*t.row(),4000000//t.wu)))
    print("Trägerdaten mit 44 B, vB gesamt und pro Nutzer bei vollen Bäumen")
    for title,fn in [("H14",lambda d:secret(14,d)),("H5",lambda d:secret(5,d)),
                     ("Z I",lambda d:timed(83,200,d)),("Z III",lambda d:timed(129,306,d)),
                     ("Z V",lambda d:timed(169,406,d))]:
        for d in (0,1,2,3,6,10):
            t=fn(d)
            print(f"{title:5} {d:2}",t.row(),t.raw+44,t.wu+176,t.vb+44,t.vb+44/2**d)
    print("32B Profil H5, H14, D-V, Z-V",secret(5,0,32).vb+36,secret(14,0,32).vb+36,
          direct(169,406,32).vb,timed(169,406,0,32).vb+36)
    print("Sponsoren mit markiertem 40B-Output je ein Wechselgeld")
    print("klassisch",tx(64,32,1,opret).row(),"D-V",tx(97+169+406,40,1,opret).row())
    print("Geschätzte SQ-Verifikationszyklen pro rein rechnerischem Direktblock")
    for pk,sig,cycles in [(83,200,12.1),(129,306,31.5),(169,406,77.6)]:
        print(pk,4000000//direct(pk,sig).wu*cycles/1000,"Gzyklen")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voll",action="store_true")
    args=parser.parse_args()
    if not __debug__:
        raise RuntimeError("Tests erfordern aktivierte Assertions")
    check_timing()
    check_short()
    check_hashes(args.voll)
    report()
    vector()
    print("Alle ausgeführten Modelltests bestanden.")

if __name__=="__main__":
    main()
