#!/usr/bin/env python3
"""BIP Q-Day | Rechenanhang. Python >= 3.9, nur Standardbibliothek.
Modellwerte ohne Geldwert. Keine Signaturerzeugung, keine Bitcoin-Software.
Die Bytezählung verwendet Felder mit Platzhalterinhalt. Das Fenstermodell
prüft die Hashrelation für gegebene öffentliche Schlüssel. Es implementiert
weder ECDSA noch SLH-DSA, Skript, Blockvalidierung oder Kettenauswahl.
"""
from hashlib import sha256, shake_256
from dataclasses import dataclass

def le(x, n=4):
    return x.to_bytes(n, "little")

def cs(n):
    if n < 253:
        return bytes([n])
    for k, tag in [(2,253),(4,254),(8,255)]:
        if n < (1 << (8*k)):
            return bytes([tag])+le(n,k)
    raise ValueError(n)

def field(b):
    return cs(len(b))+b

@dataclass(frozen=True)
class Size:
    base: int
    wit: int

    @property
    def total(self):
        return self.base+self.wit
    @property
    def wu(self):
        return 4*self.base+self.wit
    @property
    def vb(self):
        return (self.wu+3)//4
    def show(self):
        return (self.base,self.wit,self.total,self.wu,self.vb)

def tx(payload, nout=2, nin=1):
    """Je Input ein Witness-Element, Scripts der Outputs jeweils 34 Byte."""
    ins=cs(nin)+(bytes(36)+field(b"")+bytes(4))*nin
    outs=cs(nout)+(bytes(8)+field(bytes(34)))*nout
    stripped=le(2)+ins+outs+le(0)
    full=le(2)+b"\x00\x01"+ins+outs+(cs(1)+field(bytes(payload)))*nin+le(0)
    return Size(len(stripped),len(full)-len(stripped))

L,K,N,B=288,72,32768,8192
H0=1000000  # Fiktiver Laborwert, keine Aktivierung
def window(e):
    assert 1<=e<=N
    end=H0+e*L
    return (end-L,end,end+K,end+K+L) # halb offen

def epoch(h):
    j=(h-H0-K)//L
    return j if 1<=j<=N else None

def f(P,i,x):
    return sha256(b"Q1/step".ljust(31,b"\0")+P+le(i)+x).digest()

def down(P,j,x,t=0):
    for i in range(j,t,-1):
        x=f(P,i,x)
    return x

def H(tag,*fields,n=32):
    return shake_256(b"Q1/"+tag.encode("ascii")+b"\0"+b"".join(fields)).digest(n)

def root(P,e,x):
    return H("root",P,down(P,e,x))

def anchor(D,e,group):
    # group besteht aus Paaren (M, [x_1,...,x_n]) in Blockreihenfolge.
    leaves=[]
    for msg,xx in group:
        parts=b"".join(H("part",le(e),msg,le(i),x,n=64) for i,x in enumerate(xx))
        leaves.append(H("leaf",msg,cs(len(xx)),parts,n=64))
    return H("A",D,le(e),cs(len(group)),*leaves)

def check():
    assert cs(252).hex()=="fc" and cs(253).hex()=="fdfd00"
    assert tx(64).show()==(137,68,205,616,154)
    assert tx(96).show()==(137,100,237,648,162)
    assert tx(64,1).show()==(94,68,162,444,111)
    assert tx(29920).show()==(137,29926,30063,30474,7619)
    assert tx(29952).show()==(137,29958,30095,30506,7627)
    # Gleiche Länge wie die Reserve, andere Semantik des 32-Byte-Zusatzes.
    host=tx(29920+32)
    assert host.show()==(137,29958,30095,30506,7627)
    def overall(*sizes):
        return tuple(sum(getattr(t,k) for t in sizes) for k in ("total","wu","vb"))
    assert overall(host,tx(96))==(30332,31154,7789)
    assert overall(tx(29952,1),tx(96))==(30289,30982,7746)
    assert overall(tx(29920,3),tx(96))==(30343,31294,7824)
    assert overall(tx(29920),*[tx(96)]*64)==(45231,71946,17987)
    assert (2*L+K)*B*64==324*1024**2
    assert tx(96,2,2).show()==(178,198,376,910,228)
    assert len(le(0,8)+field(b"\x6a\x20"+bytes(32)))==43
    # Alle Fenstergrenzen, Abstand zwischen Registrierung und Freigabe.
    for e in range(1,N+1):
        a,b,c,d=window(e)
        assert b-a==d-c==L and c-b==K
        assert epoch(c)==epoch(d-1)==e
        assert epoch(c-1)!=e and epoch(d)!=e
        if e<N:
            assert window(e+1)[2]==d
        assert (b-a-1)*B+(B-1)<2**31
    # Synthetische Eingaben. P, z, Q, M sind hier nur Testbytes.
    P=b"\x02"+bytes.fromhex("79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    z=bytes(range(32))
    Q=bytes(range(64))
    tail=H("end",z,Q)
    U=root(P,N,tail)
    e=7
    x8=down(P,N,tail,e+1)
    x7=f(P,8,x8)
    assert root(P,e,x7)==root(P,e+1,x8)==U
    assert root(P,e+1,x7)!=U
    D=H("slot",le(H0+6*L+9))
    M=bytes(range(64))
    M2=bytes(reversed(range(64)))
    first=(M,[x7])
    second=(M2,[bytes(32)])
    a=anchor(D,e,[first,second])
    for v in [anchor(D,e,[second,first]),anchor(D,e,[first]),
              anchor(D,e,[(M2,[x7]),second]),anchor(D,e+1,[first,second]),
              anchor(H("slot",le(1)),e,[first,second]),
              anchor(D,e,[(M,[x8]),second])]:
        assert v!=a
    print("Alle Modellprüfungen erfolgreich.")
    for name,value in [("U",U),("x7",x7),("D",D),("a (Gruppe)",a)]:
        print(name,value.hex())
    print("Fenster 7",window(7)," | Puffer in Byte",(2*L+K)*B*64)
    print("Profil                              Basis Witness   Byte     WU     vB    dB    dWU   dvB")
    ref=tx(64)
    rows=[("P2TR",64),("Fenster",96),("Fenster BIP340",128),
          ("Nur Hash (Sensitivität)",32),("Direkt 256s",29920),("Reserve",29952),("Direkter Träger mit Anhang",29952),
          ("SLH-128s",64+32+7856),("ML-DSA-44",64+1312+2420),
          ("ML-DSA-87",64+2592+4627),("SHRINCS min",64+48+548),
          ("SHRINCS max. zustandsbehaftet",64+48+4619),
          ("SHRINCS zustandslos",64+48+5777),
          ("SQIsign I",64+83+200),("SQIsign V",64+169+406),
          ("Merkle 15",96+15*32),("Ketten 256, Tiefe 7",96+7*32)]
    for title,p in rows:
        t=tx(p)
        print(f"{title:34}",*(f"{v:6}" for v in (*t.show(),t.total-ref.total,t.wu-ref.wu,t.vb-ref.vb)))
    c=tx(96)
    print("A + C mit separater Finanzierung, in Byte, WU und summierten vB")
    for p in (64,29920):
        for num in (1,2):
            t=tx(p,num)
            print(p,num,"Outputs in A",t.total+c.total,t.wu+c.wu,t.vb+c.vb)
    print("Finanzierung pro Zahlung bei Gruppen, mit Wechselgeld (Byte, WU, vB)")
    for count in (1,16,64,256):
        t=tx(29920)
        print(count,c.total+t.total/count,c.wu+t.wu/count,c.vb+t.vb/count)
    print("Gemeinsamer Witness-Anhang mit C (Byte, WU, vB)",overall(host,tx(96)))
    print("Eigene A mit Witness-Anhang und Rückgeld plus C",overall(tx(29952,1),tx(96)))
    print("Reine Modellgrenzen",4000000//648,4000000//30474,32000000//N)
if __name__=="__main__":
    check()
