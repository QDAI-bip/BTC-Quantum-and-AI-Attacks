#!/usr/bin/env python3
"""Modell und öffentlich reproduzierbare Rechenwerte zur Q-Day-Akte 15.12.2026.
Python >= 3.9, nur Standardbibliothek. Alle Daten sind synthetisch und öffentlich.
Keine Schlüsselverwaltung, keine Signaturprüfung und keine Bitcoin-Software.
"""
from hashlib import shake_256
from dataclasses import dataclass
from time import perf_counter
from math import ceil, log2

NSEG, STEPS, DEPTH = 1023, 2048, 10
N=NSEG*STEPS
GRID=2**18
E0=2*GRID
Y=17532
LIMIT=4_000_000
SEED=bytes(range(40))
P=bytes(range(32))
Q=bytes(range(64))
G=bytes(32)
TAG=b'TEST'  # kein zugeteilter Tag
def le(n,s=4): return n.to_bytes(s,'little')
def cs(n):
    if n<253: return bytes([n])
    for width,t in [(2,253),(4,254),(8,255)]:
        if n<1<<(width*8):return bytes([t])+le(n,width)
    raise ValueError(n)
def fld(v): return cs(len(v))+v
def prefix(n,t):
    t=t.encode('ascii')
    return b'QD3'+bytes([n,len(t)])+t
def h(t,*items,n=40):
    return shake_256(prefix(n,t)+b''.join(fld(x) for x in items)).digest(n)
def flip(v): return bytes([v[0]^1])+v[1:]
def ctx(e0,pk=P):
    return h("ctx",G,b'\x01',le(e0),pk)
D=ctx(E0)
def chain(d,j,x,hi,lo=0):
    assert 0<=lo<=hi<=STEPS and len(x)==40
    p=prefix(40,'step')+fld(d)+fld(le(j,2))+b'\x02'
    for k in range(hi,lo,-1):
        x=shake_256(p+le(k,2)+b'\x28'+x).digest(40)
    return x
def tail(d,j): return h('tail',d,SEED,le(j,2))
def leaf(d,j,value):return h('segment',d,le(j,2),value)
def reserve(d,q):return h("reserve",d,q)
def node(d,k,i,l,r):return h("node",d,le(k,1),le(i,2),l,r)
def build(d):
    leaves=[leaf(d,j,chain(d,j,tail(d,j),STEPS)) for j in range(NSEG)]
    tree=[leaves+[reserve(d,Q)]]
    for k in range(DEPTH):
        a=tree[-1]
        tree.append([node(d,k,i//2,a[i],a[i+1]) for i in range(0,len(a),2)])
    return tree
def proof(tree,j): return [tree[k][(j>>k)^1] for k in range(DEPTH)]
def reconstruct(d,position,value,path):
    if len(path)!=10 or any(len(b)!=40 for b in path) or not 0<=position<=1023:return None
    for level,s in enumerate(path):
        value=node(d,level,position>>1,s,value) if position&1 else node(d,level,position>>1,value,s)
        position>>=1
    return h("root",d,value)
def slot(e0,u,height):
    e=height//3-1
    if e<1 or u>=3*e or not 0<=e-e0<N:return None
    return divmod(e-e0,STEPS)
def opener(d,e0,u,height,x,path):
    a=slot(e0,u,height)
    if a is None or len(x)!=40:return None
    j,r=a
    return reconstruct(d,j,leaf(d,j,chain(d,j,x,r+1)),path)
def window(e,ha,hc,u):
    return e>=1 and u<3*e and 3*e<=ha<3*e+3 and 3*e+3<=hc<3*e+6
def payload_size(n):return 1 if n<76 else 2
def data_out(a,t):
    b=TAG+a+t
    return le(0,8)+fld(b'\x6a'+(b'' if len(b)<76 else b'\x4c')+le(len(b),1)+b)
def pay(i,width=40):
    return le(1000+i,8)+fld(bytes([0x60,width])+bytes([i])*width)
def base(outs):
    return le(2)+cs(1)+bytes(range(36))+fld(b'')+le(0xffffffff)+cs(len(outs))+b''.join(outs)+le(0)
def intent(e,tx,v,b,m=1):
    return h('intent',G,le(m,1),le(e,8),b,tx,v,le(0),n=64)
def record(d,e,u,x,m):
    a=h('auth',d,le(e,8),u,x,m)
    return (a,scan(d,e,x,a))
def scan(d,e,x,a):return h('scan',d,le(e,8),x,a,n=32)
def allow(d,e,x,own,entries,complete):
    # complete modelliert eine vorab vollständig authentisierte Blockfolge.
    if not complete:return False
    valid={a for a,t in entries if t==scan(d,e,x,a)}
    return valid=={own[0]}

def calendar_tests():
    assert N==2_095_104 and N-100*Y==341904
    assert (100*Y+STEPS-1)//STEPS==857
    assert N-GRID>=Y*100
    for a in range(N):
        e=E0+a
        assert slot(E0,3*E0-1,3*e+3)==slot(E0,3*E0-1,3*e+5)==divmod(a,STEPS)
    assert slot(E0,3*E0-1,3*E0+2) is None
    assert slot(E0,3*E0-1,3*(E0+N)+3) is None
    assert slot(E0,3*E0,3*E0+3) is None
    assert slot(E0,3*E0,3*E0+6)==slot(E0,3*E0-1,3*E0+6)==(0,1)
    for e in [E0,E0+1,E0+2047,E0+2048,E0+N-1]:
        for ra in range(-1,7):
            for rc in range(-1,8):
                assert window(e,3*e+ra,3*e+rc,3*e-1)==(0<=ra<=2 and 3<=rc<=5)
    print("Slots geprüft",N,"Blockhöhen",3*N,"Modelljahre",round(N/Y,5),
          "Rest nach 2^18 Perioden",round((N-GRID)/Y,5))

def proof_tests():
    t0=perf_counter()
    tree=build(D)
    print("Vollbaum erzeugt, lokale Sekunden",round(perf_counter()-t0,3))
    U=h("root",D,tree[-1][0])
    for j in range(1024):
        assert reconstruct(D,j,tree[0][j],proof(tree,j))==U
    rpath=proof(tree,1023)
    # Der folgende Vergleich verwendet weder Kalender-Seed noch Periodenwert.
    assert reconstruct(ctx(E0),1023,reserve(ctx(E0),Q),rpath)==U
    assert reconstruct(D,1023,reserve(D,flip(Q)),rpath)!=U
    assert reconstruct(D,1023,reserve(D,Q),rpath[:-1]) is None
    assert reconstruct(D,1022,reserve(D,Q),rpath)!=U
    assert reconstruct(ctx(E0+GRID),1023,reserve(D,Q),rpath)!=U
    assert reconstruct(ctx(E0,flip(P)),1023,reserve(D,Q),rpath)!=U
    for a in (0,1,100,2046,2047,2048,2049,100*Y-1,N-2,N-1):
        j,r=divmod(a,STEPS)
        path=proof(tree,j)
        val=chain(D,j,tail(D,j),STEPS,r+1)
        assert chain(D,j,val,r+1,r)==h("step",D,le(j,2),le(r+1,2),val)
        hc=3*(E0+a)+3
        assert opener(D,E0,0,hc,val,path)==U
        assert opener(D,E0,0,hc+3,val,path)!=U
        assert opener(D,E0,0,hc,flip(val),path)!=U
        assert opener(D,E0,0,hc,val,path+[bytes(40)]) is None
        for k in range(10):
            assert opener(D,E0,0,hc,val,path[:k]+[flip(path[k])]+path[k+1:])!=U
    print("D",D.hex(),"\nU",U.hex())
    print("Alle 1024 Pfade, beide Zweige und Grenzfälle geprüft.")
    return U,chain(D,0,tail(D,0),STEPS,1)

def device_tests(U,x):
    e=E0
    tx=base([pay(0),pay(1)])
    out=bytes(range(36))
    v=le(4000,8)+fld(b'\x60\x28'+U)
    b=bytes(range(32))
    m=intent(e,tx,v,b)
    for i in range(len(tx)):
        assert intent(e,tx[:i]+flip(tx[i:]),v,b)!=m
    for i in range(len(v)):
        assert intent(e,tx,v[:i]+flip(v[i:]),b)!=m
    assert intent(e+1,tx,v,b)!=m and intent(e,tx,v,flip(b))!=m and intent(e,tx,v,b,2)!=m
    first=record(D,e,out,x,m)
    second=record(D,e,out,x,intent(e,base([pay(1),pay(0)]),v,b))
    otherout=flip(out)
    m2=intent(e,tx[:5]+otherout+tx[41:],v,b)
    same_program=record(D,e,otherout,x,m2)
    foreign=record(ctx(E0,flip(P)),e,otherout,flip(x),m2)
    assert first!=second!=foreign and first!=same_program
    bad=(second[0],first[1])
    # Keine Öffnung ohne bestätigte, genau eine passende Absicht.
    for own in [first,second]:
        assert not allow(D,e,x,own,[own],False)
        assert not allow(D,e,x,own,[],True)
        assert not allow(D,e,x,own,[first,second],True)
        assert not allow(D,e,x,own,[same_program,own],True)
        assert allow(D,e,x,own,[bad,foreign,own,own],True)
    assert not allow(D,e,x,second,[first],True)
    assert not allow(D,e,x,same_program,[first,same_program],True)
    # Gegenprobe: Nur U zu prüfen würde die zweite Anmeldung nicht erkennen.
    def narrow(op,a):return h("narrow",D,le(e,8),op,x,a,n=32)
    assert narrow(out,same_program[0])!=narrow(otherout,same_program[0])
    assert scan(D,e,x,same_program[0])==same_program[1]
    # Ein Gerät, das eine unvollständige Sicht als vollständig ansieht, ist unsicher.
    assert allow(D,e,x,first,[first],True)
    assert not allow(D,e,x,first,[first,second],True)
    print("A",first[0].hex(),"\nScan",first[1].hex())
    print("Digeständerungen, Konflikte je Programm statt je Outpoint, unvollständige Geräteansichten geprüft.")


@dataclass(frozen=True)
class Size:
    raw:int
    wu:int
    @property
    def vb(self):return (self.wu+3)//4
    def row(self):return self.raw,self.wu,self.vb
def tx(n,outputs):
    stripped=base(outputs)
    s=stripped[:4]+b'\x00\x01'+stripped[4:-4]+cs(1)+fld(bytes(n))+stripped[-4:]
    return Size(len(s),3*len(stripped)+len(s))
def payment(n):return tx(n,[pay(0),pay(1)])
def normal(d=10,separate=False):
    return payment(1+32+64+4+40+40*d+2+40*int(separate))
def emergency(d=10,pk=64,sig=29792):
    return payment(1+32+64+4+pk+sig+40*d)
def lines():
    assert len(base([pay(0),pay(1)]))==153
    c=normal()
    assert c.row()==(702,1161,291)
    assert normal(10,True).vb==301 and normal(21,True).vb==411
    assert emergency().vb==7744
    print("C-Profil                           Byte      WU      vB")
    for name,q in [("Merkle 21 plus Reserve",normal(21,True)),
                   ("Segmente 10 plus Reserve",normal(10,True)),
                   ("Integriert 10",c),("Integriert 9",normal(9)),
                   ("Reserve bisher",emergency(1)),("Reserve neu",emergency()),
                   ("Reserve Tiefe 3",emergency(3)),("Reserve SHRINCS lang",emergency(10,48,5777)),
                   ("SHRINCS d21 direkt",payment(97+48+870))]:
        print(f"{name:32}",*(f"{v:7}" for v in q.row()))
    print("Marker/Push/Output | A mit 34B-Skript | A mit 42B-Skript | Gesamt marginal / A34 / A42")
    for nt in [0,16,31,32,40]:
        op=data_out(bytes(40),bytes(nt))
        assert op[9]==0x6a
        assert len(op)==9+1+payload_size(44+nt)+44+nt
        a34=tx(64,[op,pay(1,32)])
        a42=tx(64,[op,pay(1,40)])
        print(nt,44+nt,len(op),a34.row(),a42.row(),c.vb+len(op),c.vb+a34.vb,c.vb+a42.vb)
    op=data_out(bytes(40),bytes(32))
    assert op[9:12]==bytes.fromhex("6a4c4c") and len(op)==88
    assert tx(64,[op,pay(1,40)]).row()==(258,828,207)
    assert tx(64,[op,pay(1,32)]).vb+c.vb==490
    a=tx(64,[op,pay(1,40)])
    print("Komplett A42+C",a.raw+c.raw,a.wu+c.wu,a.vb+c.vb)
    assert (a.wu+c.wu+3)//4==498
    print("Finanzierung mit OP_RETURN und 42-B-Wechselgeld, vB")
    for name,n in [("P2TR",64),("Direkt SHRINCS min",97+48+548),
                   ("Direkt SQIsign V",97+169+406),("SLH-Reserve QD3",101+400+64+29792)]:
        a=tx(n,[op,pay(1)])
        print(name,a.vb,"plus C",a.vb+c.vb)
    maxper=1_000_000//len(op)
    assert 3*maxper<=65536
    print("Max. Einträge je Block",maxper,"je Periode",3*maxper,"Puffer 6 Blöcke",6*maxper*72)
    print("Obergrenze Zeitpfad, 1 Output",LIMIT//tx(543,[pay(0)]).wu,
          "C mit zwei Outputs",LIMIT//c.wu)
    print("T    Segmente nötig   Tiefe   C vB mit Reserveblatt")
    for t in (1,256,512,1024,2048,4096,8192):
        m=ceil(Y*100/t)
        d=ceil(log2(m+1))
        print(t,m,d,normal(d).vb)
    assert 166*2+691+1==1024
    print("Kürzerer Pfad bis Zeitindex",166*2048-1)
    for num in (857,896,960,1023):
        print(num,"Segmente, Modelljahre",round(num*2048/Y,5))
    print("Keygen Hashaufrufe inkl. D und U",N+2*NSEG+1+1023+2)
    assert 4*190+76==836 and tx(72,[op,pay(1)]).vb==209
    assert tx(73,[op,pay(1)]).vb==210
    assert tx(274,[op]).vb==209 and tx(275,[op]).vb==210
    print("BIP340 Standardträger, 1 In, 2 x 34B-Skript und OP",tx(64,[pay(1,32),pay(2,32),op]).row())
    print("A jeweils mit einem geschützten Rückgeld, mehrere unterschiedliche Programme")
    for label,sz in [('SHRINCS d1',97+48+548),('SLH-Reserve',101+400+64+29792)]:
        overhead=tx(sz,[pay(1)]).vb
        n=ceil(overhead/(500-291-88))
        def allin(n):
            a=tx(sz,[pay(1)]+[op]*n)
            return (a.vb+n*c.vb)/n
        assert allin(n)<=500<allin(n-1)
        print(label,"Fix",overhead,"n",n,"je Zahlung",allin(n),"A",tx(sz,[pay(1)]+[op]*n).row())
    # Keine Profil-Empfehlung: zusätzliche Isogenieannahme, höhere Prüflast, kein Wechselgeld.
    assert tx(97+83+200,[op]).vb+normal(7).vb==497
    assert 127*16384>=100*Y+GRID
    # Zwei normale Ausgaben des Trägers plus OP_RETURN, zusätzlich zur eigentlichen C.
    assert tx(64,[pay(1,32),pay(2,32),op]).vb+c.vb==533
    print("Vergleich d7 und externe Direktfinanzierung SQ-I ohne Rückgeld",
          tx(97+83+200,[op]).row(),normal(7).row())
    print("Sicht je Programm, Beweisgrößen und Kosten geprüft.")
    print("Alle Modellprüfungen erfolgreich.")
if __name__=="__main__":
    if not __debug__:raise RuntimeError('Assertions einschalten')
    calendar_tests()
    device_tests(*proof_tests())
    lines()
