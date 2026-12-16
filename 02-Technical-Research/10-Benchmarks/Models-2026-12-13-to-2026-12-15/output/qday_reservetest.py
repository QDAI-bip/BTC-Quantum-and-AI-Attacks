"""Integrationstest mit öffentlichen Labordaten, BIP-340-Vektor 0 und OpenSSL.
Eine Eingabe mit eigenen Schlüsseln ist nicht vorgesehen. Nicht konstantzeitlich.
Keine Bitcoin-Core-Implementierung, kein Wallet. Python >= 3.9 und C-Testprogramm.
"""
from hashlib import sha256
from pathlib import Path
from subprocess import Popen,PIPE
import sys
import qday_shrincs_20261215 as lab

# Rechenprüfung ausschließlich mit dem öffentlichen secp256k1-Testschlüssel 3.
p=2**256-2**32-977
n=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G=(0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
   0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
def add(a,b):
    if a is None:return b
    if b is None:return a
    x,y=a
    u,v=b
    if x==u and (y+v)%p==0:return None
    s=(3*x*x*pow(2*y,-1,p) if a==b else (v-y)*pow(u-x,-1,p))%p
    xx=(s*s-x-u)%p
    return xx,(s*(x-xx)-y)%p
def mul(k,a):
    acc=None
    while k:
        if k&1:acc=add(acc,a)
        k>>=1
        a=add(a,a)
    return acc
def be(v):return v.to_bytes(32,'big')
def num(v):return int.from_bytes(v,'big')
def tag(t,b):
    a=sha256(('BIP0340/'+t).encode('ascii')).digest()
    return sha256(a+a+b).digest()
pub=mul(3,G)
pk=be(pub[0])
def fixed_test_signature(m):
    assert not pub[1]&1
    t=be(3^num(tag('aux',bytes(32))))
    k=num(tag('nonce',t+pk+m))%n
    assert k>0
    x,y=mul(k,G)
    if y&1:k=n-k
    e=num(tag('challenge',be(x)+pk+m))%n
    return be(x)+be((k+3*e)%n)
def check_ec(m,sig):
    if len(sig)!=64:return False
    r,s=num(sig[:32]),num(sig[32:])
    if r>=p or s>=n:return False
    e=num(tag("challenge",sig[:32]+pk+m))%n
    result=add(mul(s,G),mul((-e)%n,pub))
    return result is not None and result[1]%2==0 and result[0]==r
def j(t,*a):return lab.h(t,*a,n=64)
def reserve_digests(tx,v,b,r):
    m=j('escape',lab.G,b'\x02',lab.le(r,8),b,tx,v,lab.le(0))
    return lab.h('classic',m,n=32),j('second',m)
def lookup(blocks):
    head=bytes(8)+bytes.fromhex("4f6a4c4c")+lab.TAG
    return [(v[-72:-32],v[-32:]) for block in blocks for v in block
            if len(v)==88 and v.startswith(head)]
def normal_roundtrip(d,tree,U):
    # Ein synthetischer Satz von TxOuts pro Höhe, keine Bitcoin-Blockdateien.
    u=3*lab.E0
    e=lab.E0+29
    h=3*e+3
    b=bytes(range(32))
    tx=lab.base([lab.pay(0),lab.pay(1)])
    v=lab.le(4000,8)+lab.fld(b'\x60\x28'+U)
    m=lab.intent(e,tx,v,b)
    idx,r=lab.slot(lab.E0,u,h)
    x=lab.chain(d,idx,lab.tail(d,idx),2048,r+1)
    a,t=lab.record(d,e,tx[5:41],x,m)
    entry=lab.data_out(a,t)
    direct=lab.data_out(bytes(40),bytes(32))
    blocks=[[lab.pay(1),direct],[entry],[lab.pay(2)]]
    assert lab.allow(d,e,x,(a,t),lookup(blocks),True)
    sig=fixed_test_signature(lab.h('classic',m,n=32))
    wit=b'\x01'+pk+sig+lab.le(lab.E0)+x+b''.join(lab.proof(tree,idx))+lab.le(1,2)
    assert len(wit)==543
    def valid(height,w,outs,base):
        if len(w)!=543 or w[:33]!=b'\x01'+pk:return False
        e0=int.from_bytes(w[97:101],'little')
        dx=lab.ctx(e0,pk)
        path=[w[i:i+40] for i in range(141,541,40)]
        if lab.opener(dx,e0,u,height,w[101:141],path)!=U:return False
        m0=lab.intent(height//3-1,base,v,b)
        if not check_ec(lab.h("classic",m0,n=32),w[33:97]):return False
        loc=int.from_bytes(w[-2:],'little')
        visible=lookup(outs)
        return loc<len(visible) and visible[loc]==lab.record(dx,height//3-1,base[5:41],w[101:141],m0)
    assert all(valid(h+i,wit,blocks,tx) for i in range(3))
    assert all(not valid(h+i,wit,blocks,tx) for i in (-1,3))
    for i in (0,1,33,97,101,141,540,541,542):
        assert not valid(h,wit[:i]+lab.flip(wit[i:]),blocks,tx)
    for i in (8,9,10,11,12,16,56,87):
        mutated=entry[:i]+lab.flip(entry[i:])
        assert not valid(h,wit,[blocks[0],[mutated],blocks[2]],tx)
    # Voll kompromittierter Klassikfaktor: andere Zahlung mit korrekter neuer EC-Signatur.
    alt=lab.base([lab.pay(1),lab.pay(0)])
    m2=lab.intent(e,alt,v,b)
    s2=fixed_test_signature(lab.h("classic",m2,n=32))
    assert check_ec(lab.h("classic",m2,n=32),s2)
    assert not valid(h,wit[:33]+s2+wit[97:],blocks,alt)
    print("C: 3 gültige Höhen, Ablauf, Witness- und OP_RETURN-Änderungen geprüft.")
    print("Alternative Zahlung mit gültiger neuer BIP-340-Signatur ohne zugehörigen Anker abgelehnt.")
def main(exe):
    assert pk.hex()=='f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9'
    s0=fixed_test_signature(bytes(32))
    assert s0.hex()==('e907831f80848d1069a5371b402410364bdf1c5f8307b0084c55f1ce2dca8215'
                      '25f66a4a85ea8b71e482a74f382d2ce5ebeee8fdb2172f477df4900d310536c0')
    assert check_ec(bytes(32),s0)
    print("BIP-340-Testvektor 0 stimmt überein.")
    with Popen([str(Path(exe).resolve())],stdin=PIPE,stdout=PIPE) as signer:
        q=signer.stdout.read(64)
        if len(q)!=64:raise RuntimeError('Kein öffentlicher Testschlüssel')
        lab.Q=q
        d=lab.ctx(lab.E0,pk)
        tree=lab.build(d)
        U=lab.h("root",d,tree[-1][0])
        normal_roundtrip(d,tree,U)
        backup=lab.le(lab.E0)+b''.join(lab.proof(tree,1023))
        # Ab hier kein Zugriff auf den Baum oder die zeitgebundenen Testwerte.
        del tree,lab.SEED,lab.Q
        e0=int.from_bytes(backup[:4],'little')
        siblings=[backup[i:i+40] for i in range(4,len(backup),40)]
        assert lab.reconstruct(d,1023,lab.reserve(d,q),siblings)==U
        assert lab.reconstruct(d,1023,lab.reserve(d,lab.flip(q)),siblings)!=U
        v=lab.le(4000,8)+lab.fld(b'\x60\x28'+U)
        tx=lab.base([lab.pay(0),lab.pay(1)])
        altered=lab.base([lab.pay(1),lab.pay(0)])
        h=3*(e0+lab.N+100)
        assert lab.slot(e0,3*e0,h) is None
        b=bytes(range(32))
        s,m=reserve_digests(tx,v,b,h//144)
        s_other,m_other=reserve_digests(altered,v,b,h//144)
        assert reserve_digests(tx,v,b,h//144+1)!=(s,m)
        ec=fixed_test_signature(s)
        assert check_ec(s,ec) and not check_ec(s_other,ec)
        tau,_=signer.communicate(m+m_other,timeout=120)
        if signer.returncode or len(tau)!=29792:raise RuntimeError('SLH-DSA-Test fehlgeschlagen')
        wit=b'\x02'+pk+ec+backup[:4]+q+tau+backup[4:]
        wire=tx[:4]+b'\x00\x01'+tx[4:-4]+b'\x01'+lab.fld(wit)+tx[-4:]
        size=lab.Size(len(wire),3*len(tx)+len(wire))
        assert size.row()==lab.emergency().row()
        print("Zweiter Test-U, Programm",U.hex())
        print("Öffentlicher SLH-Schlüssel",q.hex())
        print("Testhöhe",h,"Kalender abgelaufen. Öffentliche Backupdaten",len(backup),"B.")
        print("SLH-DSA-SHAKE-256s aus Testseed erneut erzeugt, öffentliche Prüfung bestanden.")
        print("Geänderte Outputreihenfolge und geänderte SLH-Signatur abgelehnt.")
        print("Signaturlängen",len(ec),len(tau),"Reserve-Tx in Byte, WU, vB",size.row())
        print("SHA256 der synthetischen Testserialisierung",sha256(wire).hexdigest())
if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:raise SystemExit("Aufruf: python3 -B output/qday_reservetest.py tmp/qday_slh_test")
    main(sys.argv[1])
