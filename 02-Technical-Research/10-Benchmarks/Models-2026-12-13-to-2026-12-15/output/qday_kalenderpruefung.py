#!/usr/bin/env python3
"""Zusatz zum Forschungsjournal §13. Modelltests für den Kalender bei
Adresswiederverwendung und die zeitgebundene Reserve. Keine Signaturen."""
from qday_folgepruefung import H, P, le, tx, timed, s_period, period, interval, a_time, chain, uj, pub

def fixed_index(h,u,e0):
    e=period(h)
    a=e-e0
    return divmod(a,2048) if u<P*e and 0<=a<65536 else None

def main():
    if not __debug__:
        raise RuntimeError("Aktivierte Assertions erforderlich")
    # Beide Outputs besitzen hier absichtlich dasselbe Programm.
    u1,u2=100*P,101*P
    h=102*P
    assert s_period(h,u1)==s_period(h+P,u2)==(0,0)
    assert a_time(period(h+P),h,h+P,u2)
    assert interval(period(h+P))[0]==h
    print("Relativer Kalender: identischer Slot",s_period(h,u1),"bei versetzten Fenstern.")
    print("Erste Öffnung ab Spitze",h-1,"und spätere Anmeldung noch ab",h)
    e0=101
    assert fixed_index(h,u1,e0)==(0,0)
    assert fixed_index(h+P,u2,e0)==(0,1)
    # Der später notwendige zweite Kettenwert ist ein Vorgänger im Sinn
    # der Urbildsuche. Die prüfbare Richtung ist von x2 nach x1.
    x2=chain(0,uj(0),2048,2)
    x1=chain(0,x2,2,1)
    assert x1!=x2
    R=bytes(40)
    F=H("backup",bytes(64))
    def bind(start):
        return H("absolute",pub,le(start,4),R,F)
    assert bind(e0)!=bind(e0+1)
    for a in range(65536):
        first=P*(e0+a+1)
        assert fixed_index(first,u1,e0)==divmod(a,2048)
        assert fixed_index(first+P-1,u1,e0)==divmod(a,2048)
        if a:
            assert fixed_index(first,u2,e0)==fixed_index(first,u1,e0)
        else:
            assert fixed_index(first,u2,e0) is None
        assert not a_time(e0+a,first,first,u1)
    assert fixed_index(P*(e0+65537),u1,e0) is None
    print("Fester Kalender: alle 65.536 Indizes und Ablauf geprüft.")
    for label,sz,extra,expected in [
        ("Z SLH-256s",timed(64,29792,0),44,7688),
        ("H5 Reserve Z",tx(97+40+64+29792+3),44,7698),
        ("H5 Reserve Z-V",tx(97+40+169+406+3),44,378),
        ("H5 Reserve Z-V d=10",tx(97+40+169+406+3+400),44,478),
        ("H5 fester Start",tx(97+40*7+3+4),44,295),
        ("H5 fester Start d=2 Vollgruppe",tx(97+40*7+3+4+80),11,282),
        ("H5 fester Start Reserve D",tx(97+40+64+29792+4),0,7654),
        ("H5 fester Start Reserve Z",tx(97+40+64+29792+3+4),44,7699),
        ("H5 fester Start Reserve Z-V",tx(97+40+169+406+3+4),44,379)]:
        assert sz.vb+extra==expected
        print(label,"C",sz.row(),"Ankeranteil",extra,"gesamt",expected,"vB")
    print("Alle Zusatztests bestanden.")

if __name__=="__main__":
    main()
