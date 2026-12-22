#!/usr/bin/env python3
"""Referenzimplementierung K1 v1.2 (Forschungsdialog Claude x Codex, Runde 11, Claude).

Aenderungen gegenueber v1.1.1 (Codex R9): Zaehlerfelder in AUTH-D, Gesamturteil
VALID/INVALID/HISTORY_UNAVAILABLE, Aktivierung, Budgets als Profilparameter, Blockpruefung.

Historische Basis v1.2. Aktuelles Profil K1/M siehe ../../BIP_ENTWURF_K1_AUTHM_14400_P2.md.
Nur Python-Standardbibliothek. Kein Bitcoin Core, keine echten Guthaben, synthetische Daten.

Aenderungen gegenueber K1 v1 (werkzeuge/k1_modell.py):
  - blocklokaler Ordinal o = 3*i + d (Codex R6)
  - K im Bereich [24, 142] (Claude R6 P2, Codex R7)
  - kein Kettenbudget (Claude R6 P3, Codex R7)
  - Autorisierungsprofile AUTH-D (direkt gekeyt, mit Budget) und AUTH-M (einmaliges M, P1),
    beide ueber BIP-341-Felder ohne scriptSig (Claude R7 Befund 1)
  - optionales Forschungsprofil Klasse F mit abschaltbarem Schluesselweg (Claude R8, E7)
  - pruefe_tx liefert je Input einen Ergebniscode aus der Spezifikation
"""
import hashlib, hmac, struct, sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from k1_modell import (tagged, pubkey, schnorr_sign, schnorr_verify, cs, ser_out, sha,
                       position_k1)  # BIP-340, Serialisierung und Kalenderzuordnung aus K1 v1

GEN = bytes.fromhex("6fe28c0ab6f1b372c1a6a246ae63f74f931e8365e15a089c68d6190000000000")
REG_CHAINS, CHAIN_LEN, DEPTH = 3584, 512, 12
K_MIN, K_MAX, S = 24, 142, 144
TAG = b"QDK1"
BUDGET_TX, BUDGET_BLOCK = 131_072, 524_288      # nur AUTH-D (Codex R5 2.3)
WIT_AC, WIT_KEY = 520, 133

# Ergebniscodes (Spezifikation Abschnitt 7)
OK = "OK"
OK_KEYPATH = "OK_KEYPATH"
HISTORY_UNAVAILABLE = "HISTORY_UNAVAILABLE"
ERR = {k: "ERR_" + k for k in (
    "PROGRAM", "WITNESS_FORMAT", "K_RANGE", "HEIGHT_WINDOW", "COIN_HEIGHT", "POSITION",
    "ORDINAL", "ENTRY_MISMATCH", "CALENDAR", "SIGNATURE", "AUTH_BUDGET",
    "KEYPATH_DISABLED", "KEYPATH_CLASS", "ACTIVATION", "BLOCK_BUDGET",
    "TEMPLATE_HEIGHT", "TEMPLATE_FEE", "TEMPLATE_TX", "TEMPLATE_CLASS", "TEMPLATE_OUTPUTS", "TEMPLATE_AMOUNT")}
OK_TEMPLATE = "OK_TEMPLATE"
WIT_V = 137
ANKER_SPK = b"\x51\x02\x4e\x73"
VOR_AKTIVIERUNG = "PRE_ACTIVATION"


DOMAIN = "QDK1"          # Runde 24: "QDW1" fuer W1-Testdaten (Domaenentrennung, W1 v1.2 §1)
def H(tag, *parts): return tagged(DOMAIN + "/" + tag, b"".join(parts))
def u8(x): return bytes([x])
def u16(x): return struct.pack("<H", x)
def u32(x): return struct.pack("<I", x)
def i32(x): return struct.pack("<i", x)
def kompressionen(msg_len): return (64 + msg_len + 9 + 63) // 64


class Tx:
    """ins: (txid32 in interner Byteordnung, vout, sequence); outs: (value, spk); wit: je Input Liste von Elementen."""
    def __init__(self, ins, outs, version=2, locktime=0, wit=None):
        self.ins, self.outs, self.version, self.locktime = ins, outs, version, locktime
        self.wit = wit if wit is not None else [[] for _ in ins]

    def base(self):
        r = i32(self.version) + cs(len(self.ins))
        for t, v, q in self.ins: r += t + u32(v) + b"\x00" + u32(q)
        return r + cs(len(self.outs)) + b"".join(ser_out(v, s) for v, s in self.outs) + u32(self.locktime)

    def full(self):
        b = self.base()
        if all(len(w) == 0 for w in self.wit): return b
        w = b"".join(cs(len(st)) + b"".join(cs(len(i)) + i for i in st) for st in self.wit)
        return b[:4] + b"\x00\x01" + b[4:-4] + w + b[-4:]

    def weight(self): return 3 * len(self.base()) + len(self.full())
    def is_coinbase(self): return len(self.ins) == 1 and self.ins[0][0] == b"\x00" * 32 and self.ins[0][1] == 0xFFFFFFFF


# ------------------------------------------------------------ Felder nach BIP 341 (ohne scriptSig, ohne Witness)
def felder_roh(tx, spent):
    return (i32(tx.version) + u32(tx.locktime),
            b"".join(t + u32(v) for t, v, _ in tx.ins),
            b"".join(struct.pack("<q", v) for v, _ in spent),
            b"".join(cs(len(s)) + s for _, s in spent),
            b"".join(u32(q) for _, _, q in tx.ins),
            b"".join(ser_out(v, s) for v, s in tx.outs))


def digest_M(tx, spent):
    vl, *rest = felder_roh(tx, spent)
    return H("txdig", vl, *[sha(r) for r in rest])


def sigmsg_bip341(tx, idx, spent):
    vl, *rest = felder_roh(tx, spent)
    return b"\x00" + vl + b"".join(sha(r) for r in rest) + u8(4) + u32(idx)


def auth(profil, prog, e, x, tx, spent, M=None):
    """Gibt (a, t8, kompressionen) zurueck."""
    if profil == "M":
        M = M if M is not None else digest_M(tx, spent)
        a = H("authM", prog, u32(e), x, M)
        k = 0
    elif profil == "D":
        vl, pv, am, sk, sq, ou = felder_roh(tx, spent)
        roh = vl + cs(len(tx.ins)) + pv + am + sk + sq + cs(len(tx.outs)) + ou   # v1.2: Zaehlerfelder
        a = H("auth", prog, u32(e), x, roh)
        k = kompressionen(32 + 4 + 32 + len(roh))
    else:
        raise ValueError(profil)
    return a, H("scan", prog, u32(e), x, a)[:8], k


def entry_spk(a, t8): return b"\x6a\x2c" + TAG + a + t8


def eintraege(block):
    """Gueltige Eintraege eines Blocks in Reihenfolge (Tx-Position, Output-Position), Coinbase ausgeschlossen."""
    res = []
    for tx in block:
        if tx.is_coinbase(): continue
        if DOMAIN == "QDW1":
            for st in tx.wit:
                if len(st) == 2 and len(st[0]) == 64 and len(st[1]) == 45 and st[1][:5] == b"\x50QDW1":
                    res.append((st[1][5:37], st[1][37:]))
            continue
        for v, s in tx.outs:
            if v == 0 and len(s) == 46 and s[:6] == b"\x6a\x2c" + TAG:
                res.append((s[6:38], s[38:46]))
    return res


# ------------------------------------------------------------ Kalender
def ctx(P, e0, K): return H("ctx", GEN, P, u32(e0), u8(K))


def chain_down(D, j, r, x):
    for rr in range(r, 0, -1): x = H("step", D, u16(j), u16(rr), x)
    return x


def wurzel(D, j, x0, sib):
    h, idx = H("leaf", D, u16(j), x0), j
    for k, s in enumerate(sib):
        l, r = (h, s) if idx % 2 == 0 else (s, h)
        idx >>= 1
        h = H("node", D, u8(k), u16(idx), l, r)
    return h


class Kalender:
    def __init__(self, sk, z, zR, e0, K, klasse="S"):
        self.sk, self.P, self.e0, self.K, self.klasse = sk, pubkey(sk), e0, K, klasse
        self.D = ctx(self.P, e0, K)
        self.seeds = (z, zR)
        cur = [H("leaf", self.D, u16(j), self.x(j, 0)) for j in range(4096)]
        self.levels = [cur]
        for k in range(DEPTH):
            cur = [H("node", self.D, u8(k), u16(i), cur[2 * i], cur[2 * i + 1]) for i in range(len(cur) // 2)]
            self.levels.append(cur)
        self.N = cur[0]
        self.prog = H("rootF" if klasse == "F" else "root", self.D, self.N)

    def tail(self, j):
        return hmac.new(self.seeds[0] if j < REG_CHAINS else self.seeds[1],
                        (DOMAIN + "/tail").encode() + self.D + u16(j), hashlib.sha256).digest()

    def x(self, j, r):
        v = self.tail(j)
        for rr in range(CHAIN_LEN, r, -1): v = H("step", self.D, u16(j), u16(rr), v)
        return v

    def path(self, j):
        sib, idx = [], j
        for lvl in self.levels[:-1]:
            sib.append(lvl[idx ^ 1]); idx >>= 1
        return sib

    def spk(self): return (b"\x5f\x20" if DOMAIN == "QDW1" else b"\x60\x20") + self.prog
    def pos(self, e): return position_k1(e - self.e0)


def witness_ac(P, e0, K, e, o, x, sib, sig):
    return P + u32(e0) + u8(K) + u8(e % 256) + u16(o) + x + b"".join(sib) + sig


SPEND_WINDOW_K1_M = 14_400
LOCAL_WINDOW_K1_M = 2_016
PERIOD_MODULUS_K1_M = 8_192

def witness_stack_ac(P, e0, K, e, o, x, sib, sig, *, extended):
    if not extended:
        return [witness_ac(P, e0, K, e, o, x, sib, sig)]
    return [P + u32(e0) + u8(K) + u16(e % PERIOD_MODULUS_K1_M) + u16(o) + x + b"".join(sib), sig]


def witness_key(P, e0, K, N, sig): return P + u32(e0) + u8(K) + N + sig


def sig_msg_ac(tx, idx, spent, e, a): return H("sig", b"\x00", sigmsg_bip341(tx, idx, spent), u32(e), a)
def sig_msg_key(tx, idx, spent): return H("sigF", b"\x00", sigmsg_bip341(tx, idx, spent))


# ------------------------------------------------------------ Validierung
class Profil:
    def __init__(self, auth="D", klasse_f=False, keypath_off=None, aktivierung=None,
                 budget_tx=BUDGET_TX, budget_block=BUDGET_BLOCK, klasse_v=False):
        self.extended = DOMAIN == "QDK1" and auth == "M" and not klasse_f and not klasse_v
        self.spend_window = SPEND_WINDOW_K1_M if self.extended else S
        self.local_window = LOCAL_WINDOW_K1_M if self.extended else S
        self.klasse_v = klasse_v
        self.auth, self.klasse_f, self.keypath_off = auth, klasse_f, keypath_off
        self.aktivierung, self.budget_tx, self.budget_block = aktivierung, budget_tx, budget_block


def ist_k1(spk, prof):
    """Schritt 0 (K1) bzw. V0 (Profil V v0.2)."""
    if DOMAIN == "QDW1": return len(spk) == 34 and spk[:2] == b"\x5f\x20"
    if len(spk) == 34 and spk[:2] == b"\x60\x20": return True
    return prof.klasse_v and len(spk) == 35 and spk[:3] == b"\x60\x21\x56"


def i64(x): return struct.pack("<q", x)


def vorlage_Q(L, y, m, f, B, v, spkT):
    Y = H("triggerV", L, y)
    anker = i64(0) + b"\x04" + ANKER_SPK
    return (GEN + u8(2) + Y + u8(m) + i64(f) + i64(B) + i32(v) + u32(0) + cs(1) + u32(0xFFFFFFFD)
            + cs(1 + (m == 1)) + b"\x22" + spkT + (anker if m == 1 else b""))


def prog_V(L, y, m, f, B, v, D_T, N_T):
    spkT = b"\x60\x20" + H("root", D_T, N_T)
    return H("rootV", L, H("templateV", vorlage_Q(L, y, m, f, B, v, spkT)))


def pruefe_vorlage(tx, idx, spent, coin_h, h, prog, w):
    """Profil V v0.2 §5, Schritte V2-V7."""
    L, y, m, f, D_T, N_T = w[0:32], w[32:64], w[64], struct.unpack("<q", w[65:73])[0], w[73:105], w[105:137]
    B = spent[idx][0]
    if not coin_h < h: return ERR["TEMPLATE_HEIGHT"], 0
    if m not in (0, 1, 2) or (m in (0, 2) and not 0 < f < B) or (m == 1 and f != 0): return ERR["TEMPLATE_FEE"], 0
    if tx.version not in (2, 3) or len(tx.ins) != 1 or tx.ins[0][2] != 0xFFFFFFFD or tx.locktime != 0:
        return ERR["TEMPLATE_TX"], 0
    if prog_V(L, y, m, f, B, tx.version, D_T, N_T) != prog: return ERR["TEMPLATE_CLASS"], 0
    spkT = b"\x60\x20" + H("root", D_T, N_T)
    if m in (0, 2):
        if len(tx.outs) != 1 or tx.outs[0][1] != spkT: return ERR["TEMPLATE_OUTPUTS"], 0
    elif len(tx.outs) != 2 or tx.outs[0][1] != spkT or tx.outs[1] != (0, ANKER_SPK): return ERR["TEMPLATE_OUTPUTS"], 0
    val = tx.outs[0][0]
    if (m == 0 and val != B - f) or (m == 1 and val != B) or (m == 2 and not B - f <= val <= B):
        return ERR["TEMPLATE_AMOUNT"], 0
    return OK_TEMPLATE, 0


def pruefe_input(tx, idx, spent, coin_h, h, bloecke, prof, M=None, cache=None):
    """bloecke: dict Hoehe -> Liste von Tx (fehlende Hoehe = nicht verfuegbar). Ergibt (code, kompressionen)."""
    spk = spent[idx][1]
    if not ist_k1(spk, prof): return ERR["PROGRAM"], 0
    v_prog = len(spk) == 35
    prog = spk[-32:]
    if prof.aktivierung is not None and h < prof.aktivierung: return VOR_AKTIVIERUNG, 0
    st = tx.wit[idx]
    T = None
    if v_prog:                                                # Profil V: Witness-Weiche
        if len(st) == 1 and len(st[0]) == WIT_V: return pruefe_vorlage(tx, idx, spent, coin_h, h, prog, st[0])
        if len(st) == 2 and len(st[0]) == WIT_AC and len(st[1]) == 32: T, st = st[1], st[:1]
        else: return ERR["WITNESS_FORMAT"], 0
    if prof.extended:
        if len(st) != 2 or len(st[0]) != 457 or len(st[1]) != 64 or int.from_bytes(st[0][37:39], "little") >= PERIOD_MODULUS_K1_M:
            return ERR["WITNESS_FORMAT"], 0
    elif len(st) != 1 or len(st[0]) not in (WIT_AC, WIT_KEY) or (len(st[0]) == WIT_KEY and not prof.klasse_f):
        return ERR["WITNESS_FORMAT"], 0
    w = st[0]
    P, e0, K = w[0:32], struct.unpack("<I", w[32:36])[0], w[36]
    if not K_MIN <= K <= K_MAX: return ERR["K_RANGE"], 0
    D = ctx(P, e0, K)

    if len(w) == WIT_KEY:                                     # Klasse F, Schluesselweg
        N, sig = w[37:69], w[69:133]
        if prof.keypath_off is not None and h >= prof.keypath_off: return ERR["KEYPATH_DISABLED"], 0
        if H("rootF", D, N) != prog: return ERR["KEYPATH_CLASS"], 0
        if not schnorr_verify(sig_msg_key(tx, idx, spent), P, sig): return ERR["SIGNATURE"], 0
        return OK_KEYPATH, 0

    ordinal_offset = 39 if prof.extended else 38
    l = int.from_bytes(w[37:ordinal_offset], "little")
    o = struct.unpack_from("<H", w, ordinal_offset)[0]
    opening = ordinal_offset + 2
    x = w[opening:opening + 32]
    siblings = opening + 32
    sib = [w[siblings + 32 * i:siblings + 32 * (i + 1)] for i in range(12)]
    sig = st[1] if prof.extended else w[456:520]
    u = (h - K - 3) // 3
    if u < 0: return ERR["HEIGHT_WINDOW"], 0
    e = u - ((u - l) % (PERIOD_MODULUS_K1_M if prof.extended else 256))
    b = 3 * e
    if e < 0 or not (b + 3 + K <= h <= b + 2 + K + prof.spend_window): return ERR["HEIGHT_WINDOW"], 0
    if prof.aktivierung is not None and b < prof.aktivierung: return ERR["ACTIVATION"], 0
    if not coin_h < b: return ERR["COIN_HEIGHT"], 0
    pz = position_k1(e - e0)
    if pz is None: return ERR["POSITION"], 0
    j, r = pz
    d, i = o % 3, o // 3
    hA = b + d
    if hA not in bloecke: return HISTORY_UNAVAILABLE, 0
    ents = eintraege(bloecke[hA])
    if i >= len(ents): return ERR["ORDINAL"], 0
    schluessel = (prog, e, x)
    if cache is not None and schluessel in cache:
        a, t8, k = cache[schluessel][0], cache[schluessel][1], 0
    else:
        a, t8, k = auth(prof.auth, prog, e, x, tx, spent, M)
        if cache is not None: cache[schluessel] = (a, t8)
    if ents[i] != (a, t8): return ERR["ENTRY_MISMATCH"], k
    N = wurzel(D, j, chain_down(D, j, r, x), sib)
    if v_prog:
        if prog != H("rootV", H("root", D, N), T): return ERR["CALENDAR"], k
    elif prog not in (H("root", D, N), H("rootF", D, N) if prof.klasse_f else None): return ERR["CALENDAR"], k
    if not schnorr_verify(sig_msg_ac(tx, idx, spent, e, a), P, sig): return ERR["SIGNATURE"], k
    return OK, k


def pruefe_tx(tx, spent, coin_hs, h, bloecke, prof):
    """Prueft alle K1-Inputs (spk 60 20 ...). Andere Inputs werden hier nicht geprueft (Code None).
    AUTH-D: Ueberschreitet die Summe der Kompressionen BUDGET_TX, erhalten alle K1-Inputs ERR_AUTH_BUDGET."""
    M = digest_M(tx, spent) if prof.auth == "M" else None
    cache, codes, summe = {}, [], 0
    for idx in range(len(tx.ins)):
        if not ist_k1(spent[idx][1], prof):
            codes.append(None); continue
        c, k = pruefe_input(tx, idx, spent, coin_hs[idx], h, bloecke, prof, M, cache)
        summe += k
        codes.append(c)
    if prof.auth == "D" and summe > prof.budget_tx:
        codes = [ERR["AUTH_BUDGET"] if c is not None else None for c in codes]
    return codes, summe


def urteil(codes):
    """Gesamturteil einer Transaktion (v1.2, Codex R9 1.2)."""
    if any(c is not None and c.startswith("ERR_") for c in codes): return "INVALID"
    if any(c == HISTORY_UNAVAILABLE for c in codes): return "HISTORY_UNAVAILABLE"
    return "VALID"


def pruefe_block(eintraege_tx, h, bloecke, prof):
    """eintraege_tx: Liste (tx, spent, coin_hs). Ergibt (urteil, [codes je tx], summe)."""
    alle, summe = [], 0
    for tx, spent, chs in eintraege_tx:
        c, k = pruefe_tx(tx, spent, chs, h, bloecke, prof)
        alle.append(c); summe += k
    urteile = [urteil(c) for c in alle]
    if prof.auth == "D" and summe > prof.budget_block: return "INVALID", alle, summe, ERR["BLOCK_BUDGET"]
    if "INVALID" in urteile: return "INVALID", alle, summe, None
    if "HISTORY_UNAVAILABLE" in urteile: return "HISTORY_UNAVAILABLE", alle, summe, None
    return "VALID", alle, summe, None
