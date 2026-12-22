"""Unabhaengige Pruefung der BIP-Anhangsvektoren (K1, AUTH-M, S=14400) gegen ref.py.
Aufruf: python3.10 -B bip_anhang_vektoren.py <pfad/zu/P7.1/werkzeuge/k1v12>"""
import hashlib
import sys

sys.path.insert(0, sys.argv[1])
import ref  # noqa: E402

ref.DOMAIN = "QDK1"
GEN = bytes.fromhex("6fe28c0ab6f1b372c1a6a246ae63f74f931e8365e15a089c68d6190000000000")
ref.GEN = GEN
EXP = dict(
    prog="f3c9c1b5ab8eaabcd9c4fb6c545619ae6af23e640e559c1b875098543c81e44c",
    x="c84159850e3bb44a4e024e053fdf803c1c10dc20a8baaacea056583501a63a40",
    Mpair="e6a45957ffda767abb938a31e33ac29a5989aa5a8846bd6496eefa103544911c2f14544b95fa24f6",
    Mmsg="bd9b8233b397e00c08f399cd8186601ff4eeca6c15c55e9369fb23fd6d826393",
    Dpair="29b29cd981d52d4ee3a0497a9c43e78f01f8ce4cfc5b63112d38928ca2f418abda57d57b89d62f79",
)
e0, K, e, b, h0 = 240, 24, 256, 768, 795
results = []


def chk(name, got, want):
    ok = got == want
    results.append(ok)
    print(f"{'OK ' if ok else 'FAIL'} {name}: {got}" + ("" if ok else f" (erwartet {want})"))


cal = None
for label, zf in (("sha256", lambda s: hashlib.sha256(s).digest()), ("H-tagged", lambda s: ref.H(s.decode()))):
    z, zR = zf(b"test z"), zf(b"test zR")
    c = ref.Kalender(3, z, zR, e0, K)
    print(f"Seed-Variante {label}: prog={c.prog.hex()}")
    if c.prog.hex() == EXP["prog"]:
        cal = c
        break
assert cal is not None, "keine Seed-Variante reproduziert prog"
chk("P", cal.P.hex(), "f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9")
chk("prog", cal.prog.hex(), EXP["prog"])
j, r = cal.pos(e)
chk("(j,r)", (j, r), (16, 1))
x = cal.x(j, r)
chk("x", x.hex(), EXP["x"])

txid = bytes.fromhex("b3a1984ba0b1d8ad7f9dc881dfd9c9dc78c76c647a7692fbbfd6fcdcb9d9a121")
outs = [(600000, bytes.fromhex("5120290798c2b6476830da12fe02287e9e777aa3fba1c355b17a722d362f84614fba")),
        (399000, bytes.fromhex("5120af3c423a95d9f5b3054754efa150ac39cd29552fe360257362dfdecef4053b45"))]
spent = [(1000000, b"\x60\x20" + cal.prog)]
tx = ref.Tx([(txid, 0, 4294967293)], outs, 2, 0)
a, t8, _ = ref.auth("M", cal.prog, e, x, tx, spent)
chk("M pair", (a + t8).hex(), EXP["Mpair"])
msg = ref.sig_msg_ac(tx, 0, spent, e, a)
chk("M msg", msg.hex(), EXP["Mmsg"])
aD, t8D, kD = ref.auth("D", cal.prog, e, x, tx, spent)
chk("D pair (Vergleich)", (aD + t8D).hex(), EXP["Dpair"])
chk("D charge", kD, 5)

sig = ref.schnorr_sign(msg, 3, bytes(32))
wit = ref.witness_stack_ac(cal.P, e0, K, e, 0, x, cal.path(j), sig, extended=True)
chk("Witness-Laengen", [len(w) for w in wit], [457, 64])
chk("l-Kodierung", wit[0][37:39].hex(), "0001")


def reg_block(pair):
    return [ref.Tx([(b"\x11" * 32, 0, 0xFFFFFFFF)], [(0, ref.entry_spk(pair[:32], pair[32:]))])]


def run(name, want, h=h0, w=None, coin_h=767, act=None, hist="ok"):
    t = ref.Tx([(txid, 0, 4294967293)], outs, 2, 0, wit=[w if w is not None else wit])
    blocks = {}
    if hist == "ok":
        blocks[b] = reg_block(a + t8)
    elif hist == "empty":
        blocks[b] = []
    elif hist == "marker":
        blocks[b] = reg_block(a + t8[:-1] + bytes([t8[-1] ^ 1]))
    prof = ref.Profil(auth="M", aktivierung=act)
    assert prof.extended and prof.spend_window == 14400
    codes, _ = ref.pruefe_tx(t, spent, [coin_h], h, blocks, prof)
    chk(name, codes[0], want)


run("positiv h=795", "OK")
run("h=1563 (historischer Abstand 768)", "OK", h=1563)
run("h=15194 (letzte Hoehe)", "OK", h=15194)
run("h=794 (zu frueh)", "ERR_HEIGHT_WINDOW", h=794)
run("h=15195 (zu spaet)", "ERR_HEIGHT_WINDOW", h=15195)
run("l=8192 (00 20)", "ERR_WITNESS_FORMAT", w=[wit[0][:37] + b"\x00\x20" + wit[0][39:], wit[1]])
run("alte 1x520-Form", "ERR_WITNESS_FORMAT",
    w=[ref.witness_ac(cal.P, e0, K, e, 0, x, cal.path(j), sig)])
run("H_act=769", "ERR_ACTIVATION", act=769)
run("coin_h=768", "ERR_COIN_HEIGHT", coin_h=768)
run("Liste bei 768 fehlt", "HISTORY_UNAVAILABLE", hist="none")
run("leere Liste bei 768", "ERR_ORDINAL", hist="empty")
run("Marker letztes Byte", "ERR_ENTRY_MISMATCH", hist="marker")
# Zusatz (nicht im Anhang): Alias-Grenzfaelle der Dekodierung
run("K=23 (K_RANGE)", "ERR_K_RANGE", w=[wit[0][:36] + bytes([23]) + wit[0][37:], wit[1]])
run("drittes Witness-Element", "ERR_WITNESS_FORMAT", w=wit + [b""])
print(f"\n{sum(results)}/{len(results)} bestanden")
sys.exit(0 if all(results) else 1)
