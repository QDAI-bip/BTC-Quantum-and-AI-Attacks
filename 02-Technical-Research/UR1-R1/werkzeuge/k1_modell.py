#!/usr/bin/env python3
"""Referenzmodell K1 v1 (Forschungsdialog Claude x Codex, Runde 4).

Grundlage: runden/R3_codex_K1_spezifikation.md (K1 v0) mit der Aenderung aus
runden/R3_claude_gutachten.md, Befund 1: a wird mit x gekeyt ueber T und Prevouts
berechnet (kein ungekeyter Zwischenwert M).

Nur Python-Standardbibliothek. Aufruf: python3 -I k1_modell.py [protokoll.txt]
Das ist ein Forschungsmodell: keine Bitcoin-Core-Validierung, synthetische Kette,
vereinfachte Transaktionen. Echte BIP-340-Signaturen und echte Serialisierung.
"""
import hashlib, hmac, struct, sys, time, os

# ---------------------------------------------------------------- BIP 340
p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
Gpt = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
       0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)


_TAGS = {}


def tagged(tag, msg):
    th = _TAGS.get(tag)
    if th is None:
        th = _TAGS[tag] = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(th + th + msg).digest()


def padd(P1, P2):
    if P1 is None: return P2
    if P2 is None: return P1
    if P1[0] == P2[0] and P1[1] != P2[1]: return None
    if P1 == P2:
        lam = 3 * P1[0] * P1[0] * pow(2 * P1[1], p - 2, p) % p
    else:
        lam = (P2[1] - P1[1]) * pow(P2[0] - P1[0], p - 2, p) % p
    x3 = (lam * lam - P1[0] - P2[0]) % p
    return (x3, (lam * (P1[0] - x3) - P1[1]) % p)


def pmul(P, k):
    R = None
    for i in range(256):
        if (k >> i) & 1: R = padd(R, P)
        P = padd(P, P)
    return R


def lift_x(x):
    if x >= p: return None
    y2 = (pow(x, 3, p) + 7) % p
    y = pow(y2, (p + 1) // 4, p)
    if pow(y, 2, p) != y2: return None
    return (x, y if y % 2 == 0 else p - y)


def i32(b): return int.from_bytes(b, "big")
def b32(x): return x.to_bytes(32, "big")


def pubkey(sk):
    return b32(pmul(Gpt, sk)[0])


def schnorr_sign(msg, sk, aux):
    P = pmul(Gpt, sk)
    d = sk if P[1] % 2 == 0 else n - sk
    t = (d ^ i32(tagged("BIP0340/aux", aux))).to_bytes(32, "big")
    k0 = i32(tagged("BIP0340/nonce", t + b32(P[0]) + msg)) % n
    R = pmul(Gpt, k0)
    k = k0 if R[1] % 2 == 0 else n - k0
    e = i32(tagged("BIP0340/challenge", b32(R[0]) + b32(P[0]) + msg)) % n
    return b32(R[0]) + b32((k + e * d) % n)


def schnorr_verify(msg, pk, sig):
    P = lift_x(i32(pk))
    r, s = i32(sig[:32]), i32(sig[32:])
    if P is None or r >= p or s >= n: return False
    e = i32(tagged("BIP0340/challenge", sig[:32] + pk + msg)) % n
    R = padd(pmul(Gpt, s), pmul(P, n - e))
    return R is not None and R[1] % 2 == 0 and R[0] == r


# ---------------------------------------------------------------- Serialisierung
def cs(x):
    if x < 253: return bytes([x])
    if x <= 0xFFFF: return b"\xfd" + struct.pack("<H", x)
    return b"\xfe" + struct.pack("<I", x)


def ser_out(value, spk): return struct.pack("<q", value) + cs(len(spk)) + spk


class Tx:
    def __init__(self, ins, outs, version=2, locktime=0):
        self.ins = ins          # Liste von (txid32, vout, sequence)
        self.outs = outs        # Liste von (value, spk)
        self.version, self.locktime = version, locktime
        self.wit = [[] for _ in ins]

    def base(self):
        r = struct.pack("<i", self.version) + cs(len(self.ins))
        for txid, vout, seq in self.ins:
            r += txid + struct.pack("<I", vout) + b"\x00" + struct.pack("<I", seq)
        r += cs(len(self.outs)) + b"".join(ser_out(v, s) for v, s in self.outs)
        return r + struct.pack("<I", self.locktime)

    def full(self):
        b = self.base()
        if all(len(st) == 0 for st in self.wit):
            return b
        w = b"".join(cs(len(st)) + b"".join(cs(len(i)) + i for i in st) for st in self.wit)
        return b[:4] + b"\x00\x01" + b[4:-4] + w + b[-4:]

    def txid(self): return hashlib.sha256(hashlib.sha256(self.base()).digest()).digest()[::-1]

    def weight(self):
        return len(self.base()) * 3 + len(self.full())


def sha(b): return hashlib.sha256(b).digest()


def sigmsg_bip341(tx, idx, spent):
    """BIP 341 SigMsg, SIGHASH_DEFAULT, ext_flag = 2, ohne Annex (spend_type 4)."""
    m = bytes([0x00]) + struct.pack("<i", tx.version) + struct.pack("<I", tx.locktime)
    m += sha(b"".join(t + struct.pack("<I", v) for t, v, _ in tx.ins))
    m += sha(b"".join(struct.pack("<q", v) for v, _ in spent))
    m += sha(b"".join(cs(len(s)) + s for _, s in spent))
    m += sha(b"".join(struct.pack("<I", q) for _, _, q in tx.ins))
    m += sha(b"".join(ser_out(v, s) for v, s in tx.outs))
    m += bytes([4]) + struct.pack("<I", idx)
    return m


# ---------------------------------------------------------------- K1
GEN = bytes.fromhex("6fe28c0ab6f1b372c1a6a246ae63f74f931e8365e15a089c68d6190000000000")
REG_CHAINS, CHAIN_LEN, DEPTH = 3584, 512, 12
K_CLASSES, S, W = (24, 96), 144, 3
BUDGET = 2_097_152
TAG = b"QDK1"


def H(tag, *parts): return tagged("QDK1/" + tag, b"".join(parts))
def u8(x): return bytes([x])
def u16(x): return struct.pack("<H", x)
def u32(x): return struct.pack("<I", x)


def position_k1(nrel):
    """K1-Zuordnung relativer Periode -> (Kette j, Glied r) oder None."""
    if nrel < 0: return None
    if nrel < 2 ** 21 and nrel % 64 != 63:
        d = nrel - nrel // 64
        if d >= REG_CHAINS * CHAIN_LEN: return None
        return d % REG_CHAINS, 1 + d // REG_CHAINS
    if nrel < 2 ** 21 and nrel % 64 == 63:
        q = nrel // 64
    elif nrel >= 2 ** 21 and nrel % 4096 == 4095:
        q = 32768 + (nrel - 2 ** 21) // 4096
    else:
        return None
    if q >= 512 * 512: return None
    return 3584 + q % 512, 1 + q // 512


def position_sequenziell(nrel):
    """Vergleich: aufeinanderfolgende Perioden in derselben Kette (Claude R1, ohne Verschachtelung)."""
    if nrel < 0 or nrel >= 4096 * 512: return None
    return nrel // 512, 1 + nrel % 512


class Kalender:
    def __init__(self, sk, z, zR, e0, K, position=position_k1):
        self.sk, self.P, self.e0, self.K, self.pos = sk, pubkey(sk), e0, K, position
        self.D = H("ctx", GEN, self.P, u32(e0), u8(K))
        self.seeds = (z, zR)
        leaves = [H("leaf", self.D, u16(j), self.x(j, 0)) for j in range(4096)]
        self.levels = [leaves]
        cur = leaves
        for k in range(DEPTH):
            cur = [H("node", self.D, u8(k), u16(i), cur[2 * i], cur[2 * i + 1]) for i in range(len(cur) // 2)]
            self.levels.append(cur)
        self.prog = H("root", self.D, cur[0])

    def tail(self, j):
        seed = self.seeds[0] if j < REG_CHAINS else self.seeds[1]
        return hmac.new(seed, b"QDK1/tail" + self.D + u16(j), hashlib.sha256).digest()

    def x(self, j, r):
        v = self.tail(j)
        for rr in range(CHAIN_LEN, r, -1):
            v = H("step", self.D, u16(j), u16(rr), v)
        return v

    def path(self, j):
        sib, idx = [], j
        for lvl in self.levels[:-1]:
            sib.append(lvl[idx ^ 1]); idx >>= 1
        return sib

    def spk(self): return b"\x60\x20" + self.prog


def chain_down(D, j, r, x):
    for rr in range(r, 0, -1):
        x = H("step", D, u16(j), u16(rr), x)
    return x


def root_from(D, j, x0, sib):
    h = H("leaf", D, u16(j), x0)
    idx = j
    for k, s in enumerate(sib):
        if k == 0:
            l, r = (h, s) if idx % 2 == 0 else (s, h)
            h = H("node", D, u8(0), u16(idx >> 1), l, r)
        else:
            l, r = (h, s) if idx % 2 == 0 else (s, h)
            h = H("node", D, u8(k), u16(idx >> 1), l, r)
        idx >>= 1
    return h


def auth_values(prog, e, x, tx, spent):
    T = tx.base()
    prev = b"".join(ser_out(v, s) for v, s in spent)
    a = H("auth", prog, u32(e), x, T, prev)            # K1 v1: gekeyt
    t8 = H("scan", prog, u32(e), x, a)[:8]
    return a, t8


def entry_spk(a, t8): return b"\x6a\x2c" + TAG + a + t8


# ---------------------------------------------------------------- Kette und Node
class Kette:
    """Synthetische Kette. Verfuegbar sind nur ausdruecklich geladene Hoehen (Codex R5).
    test_auffuellen=True legt beim Hinzufuegen die Nachbarhoehen als leere Bloecke an;
    das ist eine reine Testbequemlichkeit und wird nur dort verwendet, wo die Kette
    vollstaendig sein soll."""
    def __init__(self, test_auffuellen=False):
        self.blocks = {}   # Hoehe -> Liste von Tx
        self.auffuellen = test_auffuellen
    def add(self, h, tx):
        self.blocks.setdefault(h, []).append(tx)
        if self.auffuellen:
            for hh in range(h - 2, h + 3):
                self.blocks.setdefault(hh, [])

    def entries(self, b):
        res = []
        for h in (b, b + 1, b + 2):
            if h not in self.blocks:
                return None                  # HISTORY_UNAVAILABLE
            for tx in self.blocks[h]:
                if tx.ins and tx.ins[0][0] == b"\x00" * 32 and tx.ins[0][1] == 0xFFFFFFFF:
                    continue                 # Befund 3: Coinbase ausgeschlossen
                for v, s in tx.outs:
                    if v == 0 and len(s) == 46 and s[:6] == b"\x6a\x2c" + TAG:
                        res.append((s[6:38], s[38:46]))
        return res

    def reorg(self, ab_hoehe):
        for h in [h for h in self.blocks if h >= ab_hoehe]:
            del self.blocks[h]


def baue_witness(cal, e, ordinal, x, sib, sig):
    return cal.P + u32(cal.e0) + u8(cal.K) + u8(e % 256) + u16(ordinal) + x + b"".join(sib) + sig


def pruefe_input(tx, idx, spent, coin_heights, h, kette, position=position_k1):
    """Gibt (ok, grund, r) zurueck. Pruefreihenfolge nach K1 v0 A.4 mit gekeytem a."""
    spk = spent[idx][1]
    if len(spk) != 34 or spk[:2] != b"\x60\x20": return False, "kein K1-Programm", 0
    st = tx.wit[idx]
    if len(st) != 1 or len(st[0]) != 520: return False, "Witnessformat", 0
    w = st[0]
    P, e0, K, l = w[0:32], struct.unpack("<I", w[32:36])[0], w[36], w[37]
    o = struct.unpack("<H", w[38:40])[0]
    x, sib, sig = w[40:72], [w[72 + 32 * i:104 + 32 * i] for i in range(12)], w[456:520]
    if K not in K_CLASSES: return False, "K-Klasse", 0
    u = (h - K - 3) // 3
    if u < 0: return False, "Hoehe", 0
    e = u - ((u - l) % 256)
    b = 3 * e
    if not (b + 3 + K <= h <= b + 2 + K + S): return False, "ausserhalb des Ausgabefensters", 0
    if not coin_heights[idx] < b: return False, "U nicht vor dem Anmeldefenster bestaetigt", 0
    pos = position(e - e0)
    if pos is None: return False, "unzulaessige Kalenderposition", 0
    j, r = pos
    ents = kette.entries(b)
    if ents is None: return None, "HISTORY_UNAVAILABLE", r
    if o >= len(ents): return False, "Ordinal ausserhalb", r
    prog = spk[2:]
    a, t8 = auth_values(prog, e, x, tx, spent)
    if ents[o] != (a, t8):
        return False, "Eintrag passt nicht zur Zahlung (a oder t8)", r
    D = H("ctx", GEN, P, u32(e0), u8(K))
    if H("root", D, root_from(D, j, chain_down(D, j, r, x), sib)) != prog:
        return False, "Geheimnis gehoert nicht zu dieser Periode/Programm", r
    msg = H("sig", b"\x00", sigmsg_bip341(tx, idx, spent), u32(e), a)
    if not schnorr_verify(msg, P, sig): return False, "Signatur", r
    return True, "akzeptiert", r


def pruefe_block_budget(r_liste):
    return sum(r_liste) <= BUDGET


# ---------------------------------------------------------------- Wallet-Hilfen
def erstelle_C(cal, utxos, outs, e, kette, x_override=None, sk_signer=None):
    """utxos: Liste (txid, vout, value, coin_height). Alle vom selben Kalender."""
    tx = Tx([(t, v, 0xFFFFFFFD) for t, v, _, _ in utxos], outs)
    spent = [(val, cal.spk()) for _, _, val, _ in utxos]
    j, r = cal.pos(e - cal.e0)
    x = x_override if x_override is not None else cal.x(j, r)
    return tx, spent, x, (j, r)


def signiere_C(cal, tx, spent, e, x, j, ordinal, sk=None):
    a, _ = auth_values(cal.prog, e, x, tx, spent)
    sib = cal.path(j)
    for idx in range(len(tx.ins)):
        msg = H("sig", b"\x00", sigmsg_bip341(tx, idx, spent), u32(e), a)
        sig = schnorr_sign(msg, sk if sk is not None else cal.sk, b"\x00" * 32)
        tx.wit[idx] = [baue_witness(cal, e, ordinal, x, sib, sig)]
    return tx


def traeger_tx(entries, txid_seed=b"carrier"):
    outs = [(0, entry_spk(a, t8)) for a, t8 in entries] + [(10_000, b"\x51\x20" + sha(txid_seed))]
    t = Tx([(sha(txid_seed), 0, 0xFFFFFFFD)], outs)
    t.wit = [[b"\x00" * 64]]
    return t


# ---------------------------------------------------------------- Tests
def main():
    out = open(sys.argv[1], "w") if len(sys.argv) > 1 else None
    def log(s=""):
        print(s)
        if out: out.write(s + "\n")

    ergebnisse = []
    def check(name, ist, soll):
        ok = ist == soll
        ergebnisse.append(ok)
        log(f"  [{'OK ' if ok else 'FEHLER'}] {name}: {ist}")

    log("K1 v1 Referenzmodell, Lauf " + time.strftime("%Y-%m-%d %H:%M"))
    t0 = time.time()
    sk = 0x1F2E3D4C5B6A79880123456789ABCDEF0FEDCBA9876543210112233445566778
    e0 = 300_000
    K = 24
    cal = Kalender(sk, b"\x11" * 32, b"\x22" * 32, e0, K)
    log(f"Kalender 4.096 x 512 erzeugt in {time.time() - t0:.1f} s, prog = {cal.prog.hex()[:16]}...")

    # BIP-340-Selbsttest mit offiziellem Vektor 0
    v_sk = 3
    v_pk = bytes.fromhex("F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9")
    v_sig = bytes.fromhex("E907831F80848D1069A5371B402410364BDF1C5F8307B0084C55F1CE2DCA821525F66A4A85EA8B71E482A74F382D2CE5EBEEE8FDB2172F477DF4900D310536C0")
    check("BIP-340 Testvektor 0 (Signatur)", schnorr_sign(b"\x00" * 32, v_sk, b"\x00" * 32) == v_sig, True)
    check("BIP-340 Testvektor 0 (Pruefung)", schnorr_verify(b"\x00" * 32, v_pk, v_sig), True)

    # Szenario: U bestaetigt vor dem Fenster, regulaere Periode
    nrel = 1000                      # regulaer (1000 % 64 != 63)
    e = e0 + nrel
    b = 3 * e
    kette = Kette(True)
    U = (sha(b"U-funding"), 0, 1_000_000, b - 50)
    bob = b"\x00\x14" + b"\xb0" * 20
    alice_change = cal.spk()
    outs = [(600_000, bob), (399_000, alice_change)]
    tx, spent, x, (j, r) = erstelle_C(cal, [U], outs, e, kette)
    a, t8 = auth_values(cal.prog, e, x, tx, spent)
    kette.add(b, traeger_tx([(a, t8)], b"alice-carrier"))
    signiere_C(cal, tx, spent, e, x, j, 0)
    log(f"\nGroesse C: {len(tx.full())} B, {tx.weight()} WU, {-(-tx.weight() // 4)} vB "
        f"(Spezifikation mit 2 x 43-B-TxOut: 269 vB; hier Ziele 22/34 B)")
    log(f"Eintrag: {len(ser_out(0, entry_spk(a, t8)))} B")

    log("\n1 Ehrliche Zahlung und Fenstergrenzen")
    check("C bei b+3+K (frueheste Hoehe)", pruefe_input(tx, 0, spent, [U[3]], b + 3 + K, kette)[1], "akzeptiert")
    check("C bei b+2+K+S (spaeteste Hoehe)", pruefe_input(tx, 0, spent, [U[3]], b + 2 + K + S, kette)[1], "akzeptiert")
    check("C bei b+2+K (zu frueh)", pruefe_input(tx, 0, spent, [U[3]], b + 2 + K, kette)[0], False)
    check("C bei b+3+K+S (zu spaet)", pruefe_input(tx, 0, spent, [U[3]], b + 3 + K + S, kette)[0], False)

    log("\n2 Umleitung mit faelschbarer Signatur (Angreifer signiert mit sk)")
    tx2 = Tx(list(tx.ins), [(999_000, b"\x00\x14" + b"\xee" * 20)])
    signiere_C(cal, tx2, spent, e, x, j, 0)
    check("Umleitung auf Alices Eintrag", pruefe_input(tx2, 0, spent, [U[3]], b + 3 + K, kette)[1],
          "Eintrag passt nicht zur Zahlung (a oder t8)")

    log("\n3 Verspaetete Anmeldung mit offengelegtem x")
    for de in (1, 2, 48):
        e_late = e + de
        a3, t83 = auth_values(cal.prog, e_late, x, tx2, spent)
        k3 = Kette(True); k3.blocks = dict(kette.blocks)
        k3.add(3 * e_late, traeger_tx([(a3, t83)], b"late"))
        tx3 = Tx(list(tx2.ins), list(tx2.outs))
        signiere_C(cal, tx3, spent, e_late, x, j, 0)
        check(f"spaete A in Periode e+{de}", pruefe_input(tx3, 0, spent, [U[3]], 3 * e_late + 3 + K, k3)[1],
              "Geheimnis gehoert nicht zu dieser Periode/Programm")

    log("\n4 Vorbereitete Eintraege mit eigenen Zufallswerten in allen Fensterbloecken")
    k4 = Kette(True); k4.blocks = {h: list(v) for h, v in kette.blocks.items()}
    for hh in (b, b + 1, b + 2):
        k4.add(hh, traeger_tx([(os.urandom(32), os.urandom(8)) for _ in range(5)], b"prep%d" % hh))
    erg = [pruefe_input(tx2, 0, spent, [U[3]], b + 3 + K, k4)[1] for _ in range(1)]
    ok_all = True
    for o in range(len(k4.entries(b))):
        t = Tx(list(tx2.ins), list(tx2.outs)); signiere_C(cal, t, spent, e, x, j, o)
        if pruefe_input(t, 0, spent, [U[3]], b + 3 + K, k4)[0]: ok_all = False
    check("keiner der 16 Eintraege passt zur umgeleiteten Zahlung", ok_all, True)

    log("\n5 Abweichender Pruefwert t8 (Unsichtbarkeitsfall aus R2)")
    k5 = Kette(True); k5.add(b, traeger_tx([(a, b"\x00" * 8)], b"bad-t8"))
    check("a korrekt, t8 falsch", pruefe_input(tx, 0, spent, [U[3]], b + 3 + K, k5)[1],
          "Eintrag passt nicht zur Zahlung (a oder t8)")

    log("\n6 U erst im Anmeldefenster bestaetigt")
    check("Coin-Hoehe = b", pruefe_input(tx, 0, spent, [b], b + 3 + K, kette)[1],
          "U nicht vor dem Anmeldefenster bestaetigt")

    log("\n7 Reorg nach Offenlegung (Restrisiko, erwartet: Angriff gelingt ab K+1 ersetzten Bloecken)")
    k7 = Kette(True); k7.blocks = {h: list(v) for h, v in kette.blocks.items()}
    k7.reorg(b + 2)                   # ersetzt b+2 ... Tip (Offenlegung bei Tip = b+2+K): K+1 Bloecke
    a7, t87 = auth_values(cal.prog, e, x, tx2, spent)
    k7.add(b + 2, traeger_tx([(a7, t87)], b"reorg"))
    ents = k7.entries(b)
    t7 = Tx(list(tx2.ins), list(tx2.outs)); signiere_C(cal, t7, spent, e, x, j, len(ents) - 1)
    check(f"Reorg von {K + 1} Bloecken, Umleitung", pruefe_input(t7, 0, spent, [U[3]], b + 3 + K, k7)[1], "akzeptiert")

    log("\n8 Ordinal nach Reorg korrigieren ohne neue Signatur")
    k8 = Kette(True); k8.add(b, traeger_tx([(os.urandom(32), os.urandom(8))], b"front"))
    k8.add(b, traeger_tx([(a, t8)], b"alice-carrier"))
    w = tx.wit[0][0]
    t8x = Tx(list(tx.ins), list(tx.outs)); t8x.wit = [[w[:38] + u16(1) + w[40:]]]
    check("gleiche Signatur, Ordinal 0 -> 1", pruefe_input(t8x, 0, spent, [U[3]], b + 3 + K, k8)[1], "akzeptiert")

    log("\n9 Wiederaktivierung durch das naechste Kettenglied")
    for name, posf in (("K1 verschachtelt", position_k1), ("sequenziell (R1 Claude)", position_sequenziell)):
        c2 = cal if posf is position_k1 else Kalender(sk, b"\x11" * 32, b"\x22" * 32, e0, K, posf)
        eA, eB = e0 + 5000, e0 + 5001          # A1 aufgegeben in eA, Zahlung mit eB
        kk = Kette(True)
        U9 = (sha(b"U9"), 0, 1_000_000, 3 * eA - 50)
        p1 = [(990_000, bob)]
        txA, spA, xA, (jA, rA) = erstelle_C(c2, [U9], p1, eA, kk)
        aA, tA = auth_values(c2.prog, eA, xA, txA, spA)
        kk.add(3 * eA, traeger_tx([(aA, tA)], b"abandoned"))
        jB, rB = posf(eB - e0)
        xB = c2.x(jB, rB)                       # offengelegt bei 3*eB+3+K
        # Angreifer leitet aus xB das Vorgaengerglied derselben Kette ab
        abgeleitet = H("step", c2.D, u16(jB), u16(rB), xB) if rB > 1 else None
        h_angriff = 3 * eB + 3 + K
        if abgeleitet is not None:
            tA2 = Tx(list(txA.ins), list(txA.outs))
            signiere_C(c2, tA2, spA, eA, abgeleitet, jA, 0)
            res = pruefe_input(tA2, 0, spA, [U9[3]], h_angriff, kk, posf)[1]
        else:
            res = "kein Vorgaenger"
        soll = "Eintrag passt nicht zur Zahlung (a oder t8)" if posf is position_k1 else "akzeptiert"
        check(f"{name}: aufgegebene A1 nach Offenlegung von x(e+1), Hoehe {h_angriff}", res, soll)
    # minimaler Abstand derselben Kette (K1)
    letzte, mind = {}, 10 ** 9
    for nr in range(0, 2 ** 21):
        pz = position_k1(nr)
        if pz is None: continue
        if pz[0] in letzte: mind = min(mind, nr - letzte[pz[0]])
        letzte[pz[0]] = nr
    check("K1: minimaler Periodenabstand derselben Kette", mind, 3640)
    check("Abstand in Bloecken > K_max+S+3", 3 * mind > 96 + S + 3, True)

    log("\n10 Reservebereich")
    nres = 63                                   # n mod 64 = 63 -> Reserve
    eR = e0 + nres; bR = 3 * eR
    kR = Kette(True); UR = (sha(b"UR"), 0, 500_000, bR - 10)
    txR, spR, xR, (jR, rR) = erstelle_C(cal, [UR], [(490_000, bob)], eR, kR)
    aR, tR = auth_values(cal.prog, eR, xR, txR, spR)
    kR.add(bR, traeger_tx([(aR, tR)], b"res"))
    signiere_C(cal, txR, spR, eR, xR, jR, 0)
    check(f"Reserveperiode n=63 (Kette {jR}, aus zR)", pruefe_input(txR, 0, spR, [UR[3]], bR + 3 + K, kR)[1], "akzeptiert")
    check("Position n=63 liegt im Reserveteil", jR >= 3584, True)

    log("\n11 Zwei geschuetzte Inputs desselben Programms, ein gemeinsamer Eintrag")
    U1 = (sha(b"m1"), 0, 300_000, b - 5); U2 = (sha(b"m2"), 1, 200_000, b - 7)
    km = Kette(True)
    txm, spm, xm, (jm, rm) = erstelle_C(cal, [U1, U2], [(490_000, bob)], e, km)
    am, tm = auth_values(cal.prog, e, xm, txm, spm)
    km.add(b + 1, traeger_tx([(am, tm)], b"multi"))
    signiere_C(cal, txm, spm, e, xm, jm, 0)
    check("Input 0", pruefe_input(txm, 0, spm, [U1[3], U2[3]], b + 10 + K, km)[1], "akzeptiert")
    check("Input 1", pruefe_input(txm, 1, spm, [U1[3], U2[3]], b + 10 + K, km)[1], "akzeptiert")

    log("\n12a Fehlende Historie (Codex R4 Befund 2)")
    kh = Kette(True); kh.blocks = {hh: list(v) for hh, v in kette.blocks.items()}
    kh.blocks[b].insert(0, traeger_tx([(os.urandom(32), os.urandom(8))], b"frueher"))   # frueherer Eintrag -> Alice hat Ordinal 1
    th = Tx(list(tx.ins), list(tx.outs)); wv = tx.wit[0][0]; th.wit = [[wv[:38] + u16(0) + wv[40:]]]
    check("Ordinal 0 bei vollstaendiger Historie", pruefe_input(th, 0, spent, [U[3]], b + 3 + K, kh)[0], False)
    del kh.blocks[b]
    check("gleicher Witness, Block b fehlt", pruefe_input(th, 0, spent, [U[3]], b + 3 + K, kh)[1], "HISTORY_UNAVAILABLE")

    kn = Kette(); kn.add(b, traeger_tx([(a, t8)], b"alice-carrier"))
    check("Kette ohne Auffuellen, nur Block b geladen", pruefe_input(tx, 0, spent, [U[3]], b + 3 + K, kn)[1], "HISTORY_UNAVAILABLE")

    log("\n12b Coinbase als Traeger (Codex R4 Befund 3)")
    kc = Kette(True); cb = traeger_tx([(a, t8)], b"cb"); cb.ins = [(b"\x00" * 32, 0xFFFFFFFF, 0xFFFFFFFF)]
    kc.add(b, cb)
    check("Eintrag nur in Coinbase", pruefe_input(tx, 0, spent, [U[3]], b + 3 + K, kc)[0], False)

    log("\n12 Kettenbudget je Block")
    check("4.096 Inputs mit r = 512", pruefe_block_budget([512] * 4096), True)
    check("4.097 Inputs mit r = 512", pruefe_block_budget([512] * 4097), False)

    log("\n13 Laufzeit der Kettenarbeit (Python, Obergrenze)")
    t1 = time.time(); xx = os.urandom(32)
    for rr in range(512, 0, -1): xx = H("step", cal.D, u16(7), u16(rr), xx)
    dt = (time.time() - t1) / 512
    log(f"  {dt * 1e6:.2f} us je Schritt -> {dt * BUDGET:.2f} s fuer das volle Blockbudget")

    log(f"\nErgebnis: {sum(ergebnisse)}/{len(ergebnisse)} Erwartungen erfuellt, Laufzeit {time.time() - t0:.0f} s")
    if out: out.close()
    sys.exit(0 if all(ergebnisse) else 1)


if __name__ == "__main__":
    main()
