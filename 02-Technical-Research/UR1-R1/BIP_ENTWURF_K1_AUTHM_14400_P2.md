**Research draft · K1 + AUTH-M · UR1-R1 · P2 / Section 7**

This draft describes the P2 and Section 7 reference rules used by UR1-R1. Earlier specifications and historical evidence apply to their respective prototype versions.

# Delayed payment authorization with a committed hash calendar

**Deutsche Lesehilfe.** Dieser Forschungsentwurf beschreibt Klasse S. Ein geschützter Output U bindet einen Kalender. Die Wallet meldet eine konkrete Zahlung mit A an und legt erst nach einer Wartezeit in C das passende Geheimnis offen. K1 ist der bevorzugte Träger für die Referenzimplementierung mit AUTH-M. W1 bleibt als deutlich datensparsamere Alternative dokumentiert. Die abschließende Sicherheitsprüfung beider Varianten steht aus. AUTH-D bleibt als untersuchte Alternative dokumentiert. Nur native Programme sind geschützt. P2SH-Verpackungen sind ausgeschlossen. Die Versionszuweisungen und Grenzwerte sind Versuchsparameter. Das konsensrechtliche Ausgabefenster S beträgt 14.400 Blöcke. Die reguläre lokale Vorhaltung orientiert sich an 2.016 Blöcken zuzüglich technischer Reserven. Benötigte ältere Vorfahrenblöcke werden bei Bedarf regulär bezogen und überprüft. Die Entscheidung über einen Einsatz steht aus.

## Preamble

| Field | Value |
|---|---|
| Title | Delayed payment authorization with a committed hash calendar |
| Authors | Attribution pending |
| Layer | Consensus (proposed soft fork) |
| Type | Standards Track |
| Status | Research draft, BIP number unassigned |
| Scope | Class S, synthetic fixtures and isolated regtest only |
| Dependencies | BIP 141, BIP 340, BIP 341 |
| License | CC0 1.0 Universal for original project material to the extent the project holds the applicable rights |

## Abstract

A new native witness program commits to a public key and a calendar of one-way hash chains. To spend an output, a wallet first publishes a commitment to the intended payment during a three-block interval. After a delay it reveals the corresponding chain value, a Merkle path and a Schnorr signature. Validators check an indexed entry in a specific ancestor of the candidate block. The reference implementation follows K1 with AUTH-M, subject to independent security review. W1 remains documented as an alternative with substantially lower marginal registration weight. Appendix A records the studied AUTH-D alternative. It introduces no post-quantum signature in the regular spending path.

## Motivation

A future adversary may derive a signing key from a public key as soon as a payment is shared. A conventional signature would then fail to distinguish the intended recipient from a substitute. For long-term holdings, a user may accept delay in exchange for fixing the payment before revealing the secret needed to authorize it.

The objective is to prevent payment substitution on a branch whose registration history remains intact, under the assumptions below. The mechanism does not promise immediate liquidity, miner inclusion or protection of ordinary coins. Opt-in occurs when creating the output. A later spender cannot waive the condition.

## Specification

The words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY specify requirements of this draft. Consensus rules apply to validators. The subsection on wallets applies to conforming wallets only. Ordinary Bitcoin validity rules continue to apply. Section 6 defines the ordered checks and diagnostics for an individual input. Section 7 defines the final aggregate verdict for the transaction and block. The budget override applies to the AUTH-D comparison profile in Appendix A.

### 1. Profile and encoding

The preferred research profile combines the K1 carrier with AUTH-M. Section 4.2 documents W1, and Appendix A records the AUTH-D comparison profile. A deployment MUST fix one carrier, one authorization function, the genesis hash GEN, the activation rule, K bounds, the spend interval S and the corresponding witness encoding. The AUTH-D budgets belong to Appendix A. Validators MUST NOT try another carrier or function after a failure. With the period encoding in section 6, S MUST be in [1, 3 × period modulus] (upper bound 24,576 for modulus 8,192, with S fixed at 14,400 in K1/AUTH-M) so that spend intervals for the same encoded period value remain disjoint. The following values instantiate the research profiles only. See Open Questions O1–O7.

| Symbol | Meaning | Research value |
|---|---|---|
| W | Registration length | 3 blocks |
| S | Consensus spend interval length | 14,400 blocks (about 100 days on average) |
| S_local | Local retention parameter before delay and reorg reserve | 2,016 blocks (about 14 days on average) |
| K | Delay committed per output | u8 in [K_MIN, K_MAX], final range TBD, tests 24 through 142 |
| H_act | First active height on the candidate branch, if activated | Deployment TBD, fixed-height fixture default 0 |
| GEN | Genesis block hash in internal byte order | Network-specific, fixed example below |

Let U be a spent output, A a transaction carrying an entry, and C the spending transaction. All indices start at zero. Heights are in [0, 2^31−1]. Arithmetic MUST use exact intermediates without wraparound, floor division and nonnegative remainder. Ranges of heights are inclusive. Byte slices [i:j] exclude j. Literals in formulas such as `00`, `04`, `6a` are hexadecimal bytes. Quoted strings are ASCII without terminators. `||` concatenates bytes.

`u8`, `u16`, `u32`, `u64`, `i32` and `i64` encode fixed-width little-endian integers, signed values in two's complement. Values are in satoshis. Hashes and outpoint transaction identifiers use raw bytes without display reversal. Public keys and signatures use BIP 340 encodings. CS is canonical CompactSize.

```text
CS(n) = u8(n)             for 0 <= n < 253
      = fd || u16(n)      for 253 <= n < 2^16
      = fe || u32(n)      for 2^16 <= n < 2^32
      = ff || u64(n)      for 2^32 <= n < 2^64
B(v) = CS(len(v)) || v
H(v) = SHA256(v)
HH(v) = H(H(v))
Tag(t,v) = H(H(t) || H(t) || v)
H_name(v) = Tag(domain || "/" || ASCII(name), v)
```

The carrier defines `domain`. Bitcoin's own tags, including those of BIP 340 and BIP 341, remain unchanged.

### 2. Output and calendar

P is a 32-byte x-only public key. e0 is the first period. A generating wallet MUST use independent secret 32-byte seeds z and zR. For j from 0 to 4095 use z for j < 3584 and zR otherwise. Build the following calendar.

```text
D = H_ctx(GEN || P || u32(e0) || u8(K))
x[j,512] = HMAC-SHA256(key=seed, data=domain || "/tail" || D || u16(j))
x[j,r-1] = H_step(D || u16(j) || u16(r) || x[j,r])       r = 512 down to 1
node[0,j] = H_leaf(D || u16(j) || x[j,0])
node[k+1,i] = H_node(D || u8(k) || u16(i) || node[k,2i] || node[k,2i+1])
N = node[12,0]
prog = H_root(D || N)
scriptPubKey(U) = prefix || prog
```

For k from 0 to 11, parent indices i run from 0 through 2^(11−k)−1. The spending proof reveals only `x = x[j,r]` and twelve siblings. Validators MUST apply steps r down to 1 to recover x[j,0]. Starting with t=j and its leaf, combine the current hash with sibling k on the right when t is even, on the left otherwise. Use parent index floor(t/2) for i, then set t=i at each level.

For period e let b=3e and n=e−e0. The position function MUST use exactly these cases. An exhausted regular slot does not fall back to the reserve.

```text
if n < 0: fail
if n < 2^21 and n mod 64 != 63:
    g = n - floor(n/64)
    if g >= 3584*512: fail
    return (g mod 3584, 1 + floor(g/3584))
if n < 2^21:
    q = floor(n/64)
else if n mod 4096 == 4095:
    q = 32768 + floor((n - 2^21)/4096)
else:
    fail
if q >= 512*512: fail
return (3584 + (q mod 512), 1 + floor(q/512))
```

### 3. Payment fields

For every input of C, including ordinary inputs, obtain its spent amount and full spent script from the candidate branch. In the following formulas concat traverses all inputs or all outputs in transaction order, without a count. No scriptSig or witness is included directly.

```text
vl        = i32(version) || u32(locktime)
prevouts  = concat(txid[32] || u32(vout))
amounts   = concat(i64(spent_value))
spks      = concat(B(spent_scriptPubKey))
sequences = concat(u32(sequence))
outputs   = concat(i64(value) || B(scriptPubKey))
J         = vl || H(prevouts) || H(amounts) || H(spks) || H(sequences) || H(outputs)
T         = prog || u32(e) || x
```

T is 68 bytes. Its first 32 bytes exclude the program prefix. `spks` includes that prefix where present.

#### 3.1 Preferred authorization function (AUTH-M)

```text
M = H_txdig(J)
a = H_authM(T || M)
```

Validators SHOULD compute M once per transaction, using the ordered payment fields and all spent amounts and scripts resolved on the candidate branch. The same M is used in each protected input's authorization. AUTH-M does not use the compression budgets in Appendix A.

#### 3.2 Shared marker and spend signature

```text
t8  = H_scan(T || a)[0:8]
msg = H_sig(00 || 00 || J || 04 || u32(idx) || u32(e) || a)
```

Here idx is the input index in C. The first bytes are epoch zero and hash type zero. Spend type 04 specifies extension flag 2 without an annex in this message. The signature MUST verify under BIP 340 with P over msg. The ordinal is excluded. It MAY be changed to reference another identical pair in the same period.

### 4. Registration carriers

An entry is the 40-byte pair `a || t8`. Each block has its own ordered list. Validators MUST exclude the coinbase, process transactions in block order, count every matching occurrence including duplicates and skip all other items. No identity or ownership relationship between A and U is required. One transaction MAY carry entries for several payments.

#### 4.1 Preferred carrier K1

Use `domain = "QDK1"` and the experimental native witness version 16, `prefix = 60 20`. Within each transaction enumerate outputs in index order. An output MUST count exactly when its value is zero and its entire 46-byte script is

```text
6a 2c || "QDK1" || a[32] || t8[8]
```

Equivalent push encodings and trailing bytes do not match. Witness stacks do not contribute entries.

#### 4.2 Alternative W1

Use `domain = "QDW1"` and the experimental native witness version 15, `prefix = 5f 20`. Within each transaction enumerate inputs in index order. An input MUST count exactly when its entire serialized witness stack is

```text
02 40 || s_A[64] || 2d 50 || "QDW1" || a[32] || t8[8]
```

The two elements contain 64 and 45 bytes. The first may contain any 64 bytes for historical extraction. Validators MUST NOT require an additional historical prevout or carrier signature check for this list. Ordinary validation of the ancestor remains mandatory. OP_RETURN outputs do not contribute entries.

A wallet creating its own W1 carrier MUST use a native P2TR key-path spend with spent script `51 20 || Q[32]`, empty scriptSig and SIGHASH_DEFAULT. Compute J for A using all its spent outputs. For the carrier input index i, s_A MUST verify under BIP 340 with output key Q over

```text
annex = 50 || "QDW1" || a || t8
msg_A = Tag("TapSighash", 00 || 00 || J || 01 || u32(i) || H(B(annex)))
```

##### W1 annex and state tests (B5 and B6)

**B5 (annex negative tests).** The Phase 7 regtest evidence covers rejection of annexes with an incorrect identifier or incorrect length. Negative relay-policy coverage remains open for an additional witness stack element, a Taproot script-path spend, and a W1-shaped annex on a non-P2TR input. These cases are deferred for the current phase while development focuses on K1 with AUTH-M. They remain an open development and testing task for developers who wish to continue W1 independently. The W1 specification and existing regtest evidence provide the starting point. Phase 7 findings

**B6 (direct consensus comparisons).** For seven of the 663 W1 state events, the Phase 7 tests directly compared the expected consensus verdict with Bitcoin Core's result. The suite also checks the chain tip and other state. Developers reviewing or extending W1 independently should add direct consensus comparisons for more of the state events. This recommendation applies to future W1 work. Phase 7 findings

#### 4.3 Ordinal

For an entry at zero-based index i in the block at height hA=b+d, d in {0,1,2}, encode `o = 3*i+d` as u16. Lookup MUST use `d = o mod 3` and `i = floor(o/3)`. The block's actual list determines whether i exists.

### 5. Historical data

For a candidate at height h, the maximum required historical distance MUST be computed as `L_hist = 2 + K_MAX + S`. The selected registration has height `hA = b + d`. Step 4 implies `h − hA ≤ 2 + K + S − d ≤ L_hist`. The bound is attained for d=0 at the last spend height with K=K_MAX. The inclusive ancestor range is `[max(0, h − L_hist), h − 1]`. A validating node MUST be able to retain or obtain each required authenticated list in this range. With K_MAX = 142 and S = 14,400, L_hist is 14,544 blocks. Only the list selected by each input is required for its consensus check. An unrelated gap MUST NOT by itself delay the verdict. Section 8 separately requires the wallet to scan the entire registration period.

All heights, coins and entry lists MUST refer to the branch ending at the candidate. A validator MAY reuse a complete list derived from a validated block, keyed by block identity and profile. It MUST NOT identify a block by height or carrier TXID alone. On a branch change it MUST re-evaluate affected inputs and activation, including budget calculations when applying Appendix A.

For a fresh historical delivery, the validator MUST authenticate the ancestor header and the full ordered TXID list including exactly one coinbase in first position. TXID is HH of the ordinary non-witness serialization. Verify the header Merkle root, rejecting mutated TXID trees. At each level before odd-leaf duplication, equal real siblings in a pair indicate mutation. Hash pairs with HH, duplicating the last hash at odd widths above one. A single leaf is its own root. K1 can extract from these authenticated base transactions of a previously validated ancestor.

W1 additionally requires complete witness information. A missing witness field MUST NOT be interpreted as a known empty stack. Select the highest-index coinbase output whose script is at least 38 bytes long and begins `6a 24 aa 21 a9 ed`. If none exists, only a fully known block with all stacks empty supplies a usable empty list. Otherwise the coinbase input MUST have exactly one 32-byte witness item R. Compute WR using the same Merkle pairing with a zero 32-byte coinbase leaf and the remaining WTXIDs in block order, without the TXID mutation test. WTXID is HH of the full BIP 141 serialization. Bytes [6:38] of the selected script MUST equal `HH(WR || R)`.

A missing or unauthenticated historical delivery yields `HISTORY_UNAVAILABLE` at lookup. A node can request the complete ancestor block by hash through Bitcoin Core's existing peer block retrieval, for example with `getblockfrompeer`. The receiving node MUST independently verify the data against the known ancestor header and the applicable commitments before extracting entries. If a delivery fails verification, discard it and keep the dependency pending. A verified empty list is available. If no conclusive failure exists, the block and any descendants depending on that decision MUST remain pending. When valid data resolve the dependency, the node MUST re-evaluate the affected branch and apply the ordinary validation and chain selection rules.

**Local storage errors (B2).** If Bitcoin Core reports required block data as locally present and reading them fails, validation MUST follow Core's normal fatal block-read error path. This is a local system error outside the consensus verdict. The history pending queue applies only to unavailable or unauthenticated deliveries. Errors in the candidate block's own commitments remain subject to ordinary Bitcoin validation.

**AssumeUTXO (B3).** Use Bitcoin Core's ordinary snapshot loading, background block synchronization and final UTXO set verification. A chainstate validating a protected spend MUST wait for any required historical authorization data and independently verify those data under this section. If a missing ancestor prevents the background chainstate from reaching the snapshot base, final snapshot validation remains pending. Retry affected candidates after the required block is obtained through Core's ordinary synchronization or existing peer block retrieval and has passed the applicable commitment checks.

### 6. Spend and ordered checks

For each recognized input the scriptSig MUST be empty under native witness rules. The witness MUST contain exactly two elements, a 457-byte proof and a 64-byte signature, in that order. No annex or trailing data is permitted.

```text
element 0 = P[32] || u32(e0) || u8(K) || u16(l) || u16(o) || x[32] ||
            sib[0][32] || ... || sib[11][32]
element 1 = sig[64]
```

The wallet sets l=e mod 8,192, so the upper three bits of its encoding are zero. At candidate height h apply the first matching terminal result in order. The step numbers preserve the research vector convention. Appendix A defines the budget override for the historical AUTH-D profile. Step 3 has no branch in class S.

| Step | Check | Result on failure |
|---|---|---|
| 0 | Spent script is exactly the selected two-byte prefix and 32 program bytes | Out of scope, null |
| 0a | The deployment is active on this branch at h (H_act exists and h ≥ H_act) | PRE_ACTIVATION, previous rules apply |
| 1 | Exact witness shape above and 0 ≤ l < 8,192 | ERR_WITNESS_FORMAT |
| 2 | K_MIN ≤ K ≤ K_MAX, then compute D | ERR_K_RANGE |
| 4 | Set u=floor((h−K−3)/3), e=u−((u−l) mod 8192), b=3e. Require u ≥ 0, 0 ≤ e < 2^32 and b+3+K ≤ h ≤ b+2+K+S | ERR_HEIGHT_WINDOW |
| 4a | b ≥ H_act | ERR_ACTIVATION |
| 5 | U was confirmed at coin_h < b | ERR_COIN_HEIGHT |
| 6 | pos(e−e0) succeeds | ERR_POSITION |
| 7 | The list at b+(o mod 3) is available | HISTORY_UNAVAILABLE |
| 8 | floor(o/3) is less than the list length | ERR_ORDINAL |
| 9 | Entry at that index equals the computed pair. For the historical AUTH-D profile, apply the charge in Appendix A | ERR_ENTRY_MISMATCH |
| 10 | Reconstruct N from the opening. Require prog = H_root(D concatenated with N) | ERR_CALENDAR |
| 11 | Verify sig over msg with P | ERR_SIGNATURE |

Success yields `OK`. Validators need only the selected list per input. The wallet rule in section 8 is deliberately more restrictive.

### 7. Aggregate result

1. For a transaction, any `ERR_` result means INVALID. Otherwise any HISTORY_UNAVAILABLE result means HISTORY_UNAVAILABLE. Otherwise the result is VALID.
2. For a block, any INVALID transaction means INVALID. Otherwise any HISTORY_UNAVAILABLE transaction means HISTORY_UNAVAILABLE. Otherwise the result is VALID under these rules.
3. The aggregate rules above determine the final verdict. A conclusive failure takes precedence over unavailable history. Validation order and the time at which a validator discovers such a failure are implementation choices. Validators MAY pause at an unresolved dependency or continue independent checks. A provisional pending status is not a final verdict. A validator MUST NOT mark a block invalid solely because of missing history and MUST NOT accept it until all required checks have succeeded. A conformance implementation MUST report complete results.

Implementation guidance (non-normative): The first diagnostic encountered across inputs or transactions can depend on the order in which the implementation performs independent checks. Prefer continuing independent checks when practical. Once a conclusive failure is known, reject the block without waiting for historical data that cannot change that verdict.

Appendix A describes the budget results used by the historical AUTH-D profile.

### 8. Wallet requirements outside consensus

- Wallets MUST verify the actual network, carrier, authorization profile and native spent script against their descriptor. Only the exact native script of section 2 is eligible. A wallet MUST NOT issue a P2SH address for this program or present a P2SH-wrapped program as protected. On import or payment review it MUST warn when a known wrapper is mistaken for protected funds and stop the protected workflow. If only a script hash is known, the wallet cannot infer its redeem script.
- Wallets MUST use a fresh P for each calendar and a fresh program for each receipt, including change. They MUST flag unsolicited reuse. They MUST separately authenticate and back up z and offline zR in independent security domains. Before first receipt they MUST test restoration of both paths, including signing material, profile, e0, K and all derivation and authentication-path data.
- Wallets MUST wait for active enforcement on the observed branch before issuing a protected receive address or registering a payment. A signal, a lock-in or a projected date is insufficient. If deployment state is uncertain, wallets MUST suspend protected receipt and release until state and branch are verified again.
- Wallets MUST distinguish ordinary and protected coins, require explicit approval for leaving protection and default to fresh class S change. They MUST NOT indicate active protection below H_act and MUST suspend release on a reorganization below activation.
- Before registration, the wallet MUST approve and freeze the payment fields, reserve each calendar period across devices and check that U predates b. It MUST encode the reserved period in the spending witness as specified in section 6. It SHOULD arrange fees before signing and establish a usable delivery path before committing to a registration period. An independently funded child may help if the selected package policy allows it. A wallet producing its own K1 entry SHOULD use a signature covering all outputs. Wallets producing W1 entries MUST follow section 4.2.
- Before **every** release of x, including sharing drafts or requesting mempool tests, the wallet MUST check each protected input against one consistent tip at height p. Require b ≥ H_act, b+2+K ≤ p ≤ b+1+K+S and all three authenticated lists at b through b+2. With the intended T, a pair (a',t') is relevant exactly if `t' = H_scan(T || a')[0:8]`. Require at least one relevant own pair and no relevant pair with a different a. Identical duplicates are harmless. A missing list, conflict or change of tip during the check MUST suspend release until a fresh successful check.
- The wallet MUST also check current coins, the chosen ordinal and the complete proposed spend. Wallets using the comparison profile also check the budgets in Appendix A. It MUST durably record disclosure before the first handoff. Rejection, rollback or device replacement MUST NOT erase that fact. A reserved opening MUST NOT be assigned to a different payment in the same period. Retry a lost registration only in a later period. A later registration does not revoke an earlier one.

## Rationale

We are focusing our development on K1 with AUTH-M to present a working procedure that integrates as closely as possible with existing Bitcoin infrastructure. K1 publishes the registration in an OP_RETURN output. In the mixed-policy regtest comparison, the node using the baseline policy accepted the K1 registration into its mempool. Carrier comparison (BEWERTUNG_K1_W1_R29.md)

W1 remains a substantially more data-efficient alternative when an existing eligible Taproot input can carry the registration in its witness annex. In the paired example, the same 444 WU transaction grows to 664 WU with K1 and to 490 WU with W1. W1 requires the witness commitment for authenticated retrieval. We welcome further study and independent development of W1 by others.

We prefer AUTH-M for further development because it hashes the payment field groups once and reuses a common transaction digest. This preference is expressly conditional on independent cryptographic review. Current research has identified no material security advantage for AUTH-D. AUTH-D remains a documented alternative. Further development of AUTH-D requires new evidence of a relevant security advantage.

AUTH-D hashes the full payment fields for each distinct T. Combining even a comparatively small number of protected UTXOs can therefore increase validation work in theory. Actual node overload under realistic operating conditions has yet to be demonstrated. Additional resource limits could be needed, and rising resource requirements could make it harder to operate a validating node and weaken decentralization over time. AUTH-M largely removes the repeated hashing and avoids B1, the block-template problem caused by the separate AUTH-D compression budget in the synthetic Phase 7 tests. Phase 7 findings

The 14,400-block spend interval gives the wallet about 100 days on average. A separate local retention parameter of 2,016 blocks limits regular storage on pruned nodes. The same authorization A applies throughout the spend interval. The local parameter influences availability and latency. It does not enter the consensus verdict. The project keeps the window open to later refinement. O7 retains removal of the time limit as an open research question.

The strict coin-height rule fixes eligibility before the registration period. The witness carries the low thirteen bits of e, so periods bearing the same residue recur every 24,576 blocks. This exceeds the spend interval for a fixed K. Separating the signature from the proof keeps each witness element within the 520-byte bound. The ordinal selects one occurrence and avoids a consensus search across three blocks. A wallet scans the entire period to detect conflicting commitments before disclosure.

## Security Considerations

**Conditional objective.** Assume an adversary can recover ordinary Schnorr signing keys from public keys, observe shared transactions and produce some blocks. Assume independent secret seeds, correct wallet behavior, an authentic view of the relevant branch, and suitable security of the hash functions, HMAC and their compositions. A replacement signature alone should not redirect the payment if no matching substitute commitment exists in the fixed registration window. Protection depends on the opening remaining unavailable until the window has closed and the delay has elapsed.

**Open security review.** Final security review is pending for both K1 and W1. If the review shows that either carrier is safer, it takes precedence regardless of data efficiency or implementation effort. Independent cryptographic assessment under E13/E17 is pending. No 128-bit post-quantum claim is established. Review must cover multiple targets, correlated chain values, earlier values exposed by later openings, tag separation, binding of field encodings, public digests in AUTH-M and the effect of repeated use. The 64-bit marker is a conservative conflict indicator. It neither authenticates a sender nor proves that a conflicting payment can be spent. Carrier signatures can cease to provide meaningful authentication under the assumed break. A confirmed list is bound by the block commitments.

**Reorganizations and censorship (D9).** A competing branch replacing registration history after disclosure can admit a different payment. A synthetic regtest demonstration confirms this possibility. K changes the required history, but gives no universal economic guarantee or theft probability. Delayed or censored inclusion can exhaust the spending interval. An isolated wallet may miss a conflict. An inclusion proof for a single entry cannot prove the absence of other relevant entries.

### Mixed relay policies (E25)

The operating model includes nodes that use existing relay policy. A wallet must be able to deliver both the registration A within its registration interval and the protected spend C within its spend interval. The available path can differ between the two transactions. Loss of a usable path can cause expiry and affect availability. The wallet delivery check in section 8 and the mixed-policy evaluation apply even when some nodes enforce the new rules.

The Phase 7 comparison used a node from the experimental build with the feature disabled as its baseline-policy peer. Its acceptance of K1's registration covered that topology and reached that peer's mempool. Protected spends required a supporting route in the experiment. The first 1,440-block B4 harness also used the patched executable for both peers. The corrected Phase 7.2 test launched an unmodified v32.1 executable and confirmed relay of the registration and rejection of the protected spend under that peer's policy. The unmodified node followed the accepted chain and also accepted a block containing a spend that was too early under K1. These are separate observations about relay policy and consensus enforcement. Phase 7 relay evidence

### AUTH-M payment binding

The commitment covers the ordered payment fields in section 3, with spent amounts and scripts resolved on the candidate branch. The field group encodings use fixed-width records or canonical length prefixes, and J uses a fixed order of fixed-width components. A change to an encoded payment field either changes J or entails a collision in a field hash. Equality of M for distinct J values entails a collision in `H_txdig`. For fixed T, equality of a for distinct M values entails a collision in `H_authM`. This is a conditional binding argument for the encoded fields.

The external review should validate the encoding argument and state which collision-resistance or second-preimage assumptions apply when the payment is fixed in advance or jointly chosen. It should assess whether public reuse of M across inputs, the use of distinct tags, or the interaction with the calendar and opening rules require further assumptions. The argument above leaves the full authorization guarantee subject to that review.

### Native program boundary

**Warning. A P2SH output whose redeem script is `60 20 <32 bytes>` or `5f 20 <32 bytes>` receives no protection under this draft.** Step 0 examines the spent scriptPubKey. Its P2SH form commits to a script hash, so the calendar, registration and delay checks do not run. Redeem-script recognition during ordinary script evaluation cannot retroactively change that decision. Local refusal to relay a transaction is no guarantee of protection in a block. Wallets must apply section 8 independently of relay behavior.

### Historical availability and recovery

The reference prototype keeps a local historical depth of `2 + K_MAX + S_local = 2,160` blocks plus Core's 288-block baseline. Pruning by whole files may retain additional blocks. The policy's 2,448-block minimum does not limit consensus reorganization depth or bound the number of bytes. Older dependencies are obtained as full blocks by the hash of the required ancestor on the candidate branch. The ordinary Core commitment checks apply. The local-effect boundary for a payment is `b + 2 + K + S_local`. The next height remains consensus-eligible. At `b + 2 + K + S` the payment is eligible for the last time. At the following height the consensus window check rejects the payment before historical access. A missing dependency within the interval keeps validation pending. Reported-present block data that cannot be read use Core's fatal disk error path.

The Regtest prototype uses the existing peer block-download queue for a missing dependency of a waiting block on the best-header branch. Peer availability determines progress. Received dependencies are held through the pending candidate's validation attempt. A wallet can request data through its connected Core node and checks the full registration period before release. On final expiry it requires a new A. Fee adjustment follows the existing bound parent plan and separate fee child rules. A wallet-supplied historical proof remains an alternative. An additional on-chain payload and the need to prove the completeness and order of the entries are reasons to defer it.

Track pending candidates by missing ancestor hash and validation context. Rebuild dependencies after restart and handle imports, reindexing and background snapshot validation. For a branch switch deferred by missing history, preserve a consistent usable chainstate, including wallet notifications and a mempool consistent with local revalidation and expiry. Membership can change as described under N3. Once Core has accepted the requested ancestor, recheck the affected candidates. For B2 the tested retrieval starts with a `getblockfrompeer` request and revalidation runs automatically after successful delivery.

**Internal validation errors (B7).** Candidate activation requires a valid ancestor reference and a recorded dependency before a candidate can wait for missing history. Failure to resolve the ancestor or establish the pending record indicates an internal system failure. The reference implementation uses Bitcoin Core's fatal error path and leaves the consensus verdict separate from that system failure. A known missing historical dependency uses the pending state. Resuming validation still requires the authenticated history and all applicable checks in sections 5–7.

### Mempool, mining and resource limits

Mempool policy is local. For next-block inclusion at height p+1, the earliest expiry among protected inputs governs. Each input expires after its last valid height b+2+K+S. For a last valid height E, a transaction remains eligible at tip E−1 for inclusion at E. At tip E, remove it and any dependent descendants from the mempool if it was not mined. After a reorganization, check the full rules again, including lower bounds, ancestor identity, coin heights and deployment state. A policy rejection or eviction cannot undo disclosure.

**N3, local policy (variant A).** On revalidation following a deferred branch switch, a node may remove a spend whose history is unavailable and its dependent descendants. Unrelated payments remain subject to ordinary local policy. Local removal alone does not revoke A, extend S, require a fresh registration or decide the validity of a received block. Recheck that A remains effective on the current branch.

The K1/M prototype wallet can automatically resubmit a previously admitted payment while its retry loop is running. It requires an authenticated admission record, the same approved plan and witness transaction identifiers, and a fresh check under section 8. A probe alone does not enable automatic submission. A missing dependency suspends release. Confirmation suppresses further submission on that branch. Neither local admission nor resubmission guarantees peer relay or confirmation.

Attach cached costs and bounds to the admitted transaction including its witness and validation context. A dry run, a rejected package or a failed replacement should leave no persistent eligibility record. Bound memory, historical reads, retry work and time under shared locks. A missing cache record provides no evidence of zero cost. Determine whether the spend is protected from its previous output, including outputs created by a mempool ancestor. Recompute uncertain protected entries or omit them from a template. Apply ordinary standardness and the applicable single-transaction or package fee checks before historical validation where possible. Additional historical read limits remain under study.

The K1/M prototype skips a selection group when a required registration block is no longer available on the active chain. It refreshes cached RPC templates after pruning or historical delivery. This local selection rule leaves the consensus window and pending block validation unchanged.

A block producer MUST validate the final candidate under sections 5–7 irrespective of mempool admission. Local fee policy cannot extend a window. Appendix A records the AUTH-D block-template budget and the B1 finding.

### Calendar work at a given block height (D7)

The number of hash-chain steps per checked opening is r. Section 6 gives e ≤ floor((h−K−3)/3), and e0 ≥ 0 gives n ≤ e. Before saturation, the upper envelope for regular slots grows by about one step per 10,922⅔ blocks, apart from rounding and the delay. The first regular slot with r = 512 has n = 1,860,494. With e0 = 0 and K = 24, its earliest spend height is 5,581,509, subject to registration, activation and output eligibility. That first eligible height follows from the lower spend bound, which is independent of S. This bounds the calendar work per opening. Total validation work also includes signature checks, payment binding and history access. Phase 6 calculation (BEWERTUNG_K1_W1_R29.md)

### Key custody

Loss of backup material, reuse, a stale journal, uncoordinated devices or withdrawal to an ordinary output can cause loss of funds or protection. The reserve calendar is finite and still needs the ordinary signing key and appropriate proof data. There is no independent emergency path here.

## Backwards Compatibility

The intended change restricts spending of a previously unassigned native witness program. Nodes without the selected rules cannot enforce the new protection. Existing ordinary scripts retain their rules. Test prefixes are placeholders, not reservations. A node enforcing only one carrier provides no protection for the other. P2SH wrappers remain outside step 0 even if their redeem script reproduces the exact native program bytes.

Historical extraction imposes no new spending rule on carrier transactions. K1 depends on data-output policy for ordinary relay. W1 depends on support for annex-bearing spends. Consensus validity alone cannot ensure either transaction reaches miners. Changes to relay policy or future annex semantics require separate coordination. Any policy exception should be limited to the intended input and activation state.

## Deployment

### Candidate activation mechanisms

No live deployment, signaling bit, threshold, timeout or activation height has been selected. The alternatives below describe coordination choices. The P7.1 research fixtures implement a fixed activation height. A deployment MUST specify one deterministic state transition rule and one profile before activation. For each branch, H_act is the first height at which that rule enforces the new restrictions. Nodes and wallets MUST agree on the profile's spend interval and witness encoding. Before activation, including after a failed attempt, the previous spending rules apply. An unsuccessful attempt MUST NOT be interpreted as the test default H_act=0.

| Option | Derivation of H_act | Operational consequence |
|---|---|---|
| Explicit height | A specified height on each branch, independent of signals | Predictable scheduling. Readiness must be assessed separately. A rollback below the height reverses enforcement until the boundary is crossed again. |
| BIP 9-style versionbits | Define median-time-past start and timeout, bit, period, threshold and transition order. A successful signaling period leads to lock-in. H_act is the first block of the subsequent ACTIVE period after the lock-in period. | A timeout without lock-in can leave the feature inactive. Branches may have different signals and median times at equal heights. |
| BIP 8-style height-based signaling | Specify height-based periods, start, timeout, threshold, minimum activation height and whether lock-in on timeout is required. H_act follows lock-in at the first eligible ACTIVE boundary. | If lock-in on timeout is disabled, an attempt may fail. Mandatory signaling near timeout adds its own block-validity rules and requires explicit coordination to avoid divergent enforcement. |
| Speedy Trial-style attempt | Use a short, bounded signaling phase with a defined threshold and period. After timely lock-in, H_act is the first eligible ACTIVE boundary no earlier than the specified minimum activation height. | A successful attempt can leave preparation time before enforcement. Failure leaves no activation under that attempt. Any retry needs a separately specified decision. |

For a signaling deployment, derive state from the candidate's ancestry using the selected period boundaries. A local wall clock, a node flag or an estimate of miner support MUST NOT determine consensus state. Specify whether threshold or timeout takes precedence at coincident boundaries and test both outcomes where applicable. These sketches leave the final state machine open under O5.

### Transition rules shared by all options

1. **Before enforcement.** A conforming wallet follows section 8. Nodes SHOULD withhold the special spending-policy exception while the next block is inactive, including during lock-in. An ordinary carrier transaction remains subject to ordinary rules. Inclusion alone cannot turn an earlier period into a valid registration.
2. **At activation.** Apply step 0a at candidate height h and step 4a to the start of the entire period. The earliest eligible registration period starts at `3 × ceil(H_act / 3)`. For example, H_act=121 excludes the entire period 120–122, including its last block. The next possible start is 123, subject to coin_h < 123 and all other rules. A native output created before activation was unprotected then. If still unspent, its creation height alone does not exempt it from the active spending rules.
3. **After enforcement.** Admission SHOULD check the next block on the current branch. Any special relay exception SHOULD be scoped to each successfully checked native input. Preserve ordinary checks for other inputs, including P2SH redeem scripts, Taproot key and script paths, anchors and unknown future versions. A W1 carrier annex exception would be a separate policy decision from the spending exception. Keep ordinary fee and package checks. Wallets follow the delivery guidance in section 8.
4. **On a branch change.** Recompute activation and H_act on the new branch, even at unchanged tip height. Recheck pending blocks, transactions, templates and wallet release conditions. Wallets MUST withdraw any unsupported protection indication and retain all disclosure records. On reactivation, re-evaluate the entire registration window before release.

Before deployment, test boundary blocks, failed signaling, rollback during lock-in, different activation heights on competing branches, profile mismatches after restart and mixed-policy relay. The choice remains open pending evidence on coordination, enforcement readiness and wallet migration.

## Reference Implementation

The P7.1 regtest package (README.md) is the baseline implementation for the previous 144-block profile. Its experimental patch (k1_core_v32.1.patch) targets Bitcoin Core v32.1, commit `f0de87f040621468b956f01f526a43a010310501`, and exercises both registration carriers and authorization functions. Its build guide and scope note (PRUEFUMFANG.md) describe that baseline and the scope of its test results.

The B2 patch (B2_P7.1.patch) applies on top of P7.1. In targeted regtest runs with AUTH-M under each carrier, Bitcoin Core rejected altered base data for K1 and altered witness data for W1. It then accepted the correct ancestor via `getblockfrompeer` and revalidated the waiting branch. Reading a required block file that had been moved triggered Core's standard fatal error in both mempool validation and block connection. After the file was restored, the ordinary restart completed validation. This proof uses P7.1's 144-block baseline.

The B3 regtest patch (B3_P7.1.patch) applies after B2 on P7.1. The test loads a pinned snapshot at height 150 containing a K1-protected UTXO under AUTH-M. The spend at height 156 and final snapshot validation remain pending while the registration block at height 129 is unavailable. Core rejects an altered delivery. Ordinary background synchronization from an archival peer then supplies the verified block, the spend connects, and the snapshot is marked validated. The resulting UTXO set hash matches the archival node's hash. The patch adds a regtest fixture and test coverage for the existing behavior.

The B7 maintenance patch (B7_P7.1.patch) uses Bitcoin Core's `Assume` and validation-error paths for history-tracking invariants. In the P7.1 Release build, the K1/AUTH-M pruning and AssumeUTXO tests passed. Temporarily clearing the dependency set in ConnectTip after a history-unavailable result returned a validation error and left the candidate disconnected, with the node still responsive. Verified history subsequently allowed the candidate to connect. Core's `Assume` checks retain their assertion behavior in debug builds.

The current build and test guide specifies the Python interpreter for routine regtest runs and records the versions used for the existing evidence.

The P7.1 line, including the B2, B3 and B7 patches, uses S = 144, a period residue modulo 256 and one 520-byte witness element. At K_MAX = 142 its history bound is 288 blocks. On this line, AUTH-M is selected explicitly with `-k1auth=M`. Those results establish behavior on that baseline.

The archived K1/AUTH-M regtest profile implemented S = 1,440, period residues modulo 512, the two-element witness in section 6 and a 1,584-block history bound. Targeted reference, wallet, pruning, AssumeUTXO, internal-error and stock-peer checks passed. The Phase 7.2 patch adds separate verified Stock relay and consensus checks, template inclusion and reorganization regressions. Phase 7.3 evaluates alternative windows in a separate Regtest build. This is the archived compatibility and test baseline. The current Regtest profile uses S = 14,400, modulus 8,192 and the separate local parameter. The external cryptographic review remains pending. Phase 7.2/7.3 results

**P2 implementation note.** On restart, the prototype reconstructs temporary file protection for verified dependencies of a pending candidate. With more work indicated by stored headers, the initial K1/M prune is deferred until the activation attempt.
**Section 7 update.** The original P2 build paused when the unavailable dependency came first. The updated K1/AUTH-M prototype continues validation in a temporary view. In the mixed regression block, both transaction orders now yield the same immediate height error as the model. With missing history alone, the candidate stays pending until successful revalidation.

## Test Vectors

In the P7.1 baseline, the K1 v1.2 suite contains 140 cases and the W1 v1.2 suite 297. Some cover optional extensions or historical delivery outside this consensus subset. Each of the K1 and W1 state suites covers 663 events, including branch changes and data restoration. The harness checks the tip throughout. [Section 4.2](#w1-annex-and-state-tests-b5-and-b6) describes the scope of direct W1 consensus comparisons. Eighteen events per suite have model-only assertions beyond the tip check. The following self-contained checks specify expected results for the revised format. The development profile uses the K1 values labelled M. The W1 and D values remain comparison material, and Appendix A covers the AUTH-D budget cases. They use independent synthetic worlds with the same input identifier. The constant GEN below is specific to these fixtures. Regtest uses its own genesis hash.

```text
GEN = 6fe28c0ab6f1b372c1a6a246ae63f74f931e8365e15a089c68d6190000000000
P   = f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9
z = H("test z"), zR = H("test zR")
e0 = 240, K = 24, e = 256, b = 768, h = 795, H_act = 0
coin_h = 767, idx = 0, l = 256 (encoded as 00 01), o = 0, (j,r) = (16,1)
version = 2, locktime = 0, one input, vout = 0, sequence = 4294967293
txid = b3a1984ba0b1d8ad7f9dc881dfd9c9dc78c76c647a7692fbbfd6fcdcb9d9a121
spent value = 1000000, spent script = prefix || prog
output 0 = 600000 5120290798c2b6476830da12fe02287e9e777aa3fba1c355b17a722d362f84614fba
output 1 = 399000 5120af3c423a95d9f5b3054754efa150ac39cd29552fe360257362dfdecef4053b45

K1
prog = f3c9c1b5ab8eaabcd9c4fb6c545619ae6af23e640e559c1b875098543c81e44c
x    = c84159850e3bb44a4e024e053fdf803c1c10dc20a8baaacea056583501a63a40
D pair = 29b29cd981d52d4ee3a0497a9c43e78f01f8ce4cfc5b63112d38928ca2f418abda57d57b89d62f79
D msg  = b503f5b9d97018401d414ed041d11d63fbb5f896fe9458b5a11a0ad64303d376
M pair = e6a45957ffda767abb938a31e33ac29a5989aa5a8846bd6496eefa103544911c2f14544b95fa24f6
M msg  = bd9b8233b397e00c08f399cd8186601ff4eeca6c15c55e9369fb23fd6d826393

W1
prog = bdfeb6a193b212d89c8df87f4c7f480778d257796605a0e4db6ed637dffcfdb2
x    = 87896f15d6684f29b45092a3af844e8634750aedf13ee837ca0ac51a9715aac2
D pair = 5667b18fa8c32f490ea1f2e9cb031f1b8cbdb09b614a4e126afcee016e929e6c4886488279b76f34
D msg  = 9597e42a0e37fa30637161f56e65faf38dc9bbf932892338599cc518f9952f3c
M pair = e0aeacb8cc0fc331633ddfd73e9c33403885286d5ab02930cdb3aa2ef3ef5bc2f0469ba4503ed7b1
M msg  = c39fcfbc1812c898ae9fe1b89bae93b1b627f4b8169d6feb7b3143bc0f008aa0
```

D and M label authorization functions here. Each pair is a concatenated a and t8. To construct the positive case, put the selected pair first in the authenticated list at 768, derive the siblings from the calendar and sign msg using BIP 340 scalar 3 with 32 zero auxiliary bytes for this test only. Use the resulting witness in the specified input. For the AUTH-D comparator, the encoded message has L = 247 and the charge is five.

| Independent change to the positive case | Expected result |
|---|---|
| None, or h=1,563 or h=15,194 | OK |
| h=794 or h=15,195 | ERR_HEIGHT_WINDOW |
| Encode l as `00 20` (8,192) in the two-element witness | ERR_WITNESS_FORMAT |
| Use the former single-element witness | ERR_WITNESS_FORMAT |
| H_act=769 | ERR_ACTIVATION |
| coin_h=768 | ERR_COIN_HEIGHT |
| List unavailable at 768 | HISTORY_UNAVAILABLE |
| Verified empty list at 768 | ERR_ORDINAL |
| Change only the last byte of the registered marker | ERR_ENTRY_MISMATCH |

## Open Questions

1. **O1 — Carrier.** Does final review under comparable assumptions establish a security advantage for K1 or W1? Assess authorization, authenticated history, wallet safety and timely inclusion.
2. **O2 — Authorization.** Which explicit assumptions support payment binding through AUTH-M's public intermediate digest and its reuse across inputs? Does the independent review identify a material security advantage for the documented AUTH-D alternative?
3. **O3 — Delay and calendar.** Which K bounds and wallet defaults follow from reorg economics, recovery requirements and retained history? Values 24 and 96 are experiments.
4. **O4 — Resource limits (B9).** What validation cost, memory use and historical-data access does a matched test show for K1 with AUTH-M on the M1 Max and an older Intel MacBook running Ubuntu? The first synthetic Regtest comparison ran on the M1 Max. The deferred matched-platform test uses the same Core revision, patch set, profile and workload on both hosts. Its report should identify which validation loads and cache conditions it covers. Whether a separate calendar limit is warranted remains open. Measurement plan
5. **O5 — Activation.** Which witness version, coordination mechanism, activation schedule and migration rules are appropriate? How should implementations prevent profile mismatches on restart and during snapshot validation?
6. **O6 — Operation.** Can pruned nodes, light wallets and block producers reliably obtain and authenticate the needed data and meet both windows? What relay, fee and recovery policies are needed?
7. **O7 — Spend interval.** Can the upper time limit be removed entirely while keeping historical authorization data reliably available and verifiable on the candidate branch, including after pruning and reorganizations? Any such design must identify the original registration period unambiguously independently of the spend height's proximity to that period. A shorter local retention horizon with longer authorization validity would also require independently verifiable history. A single transaction inclusion proof does not establish the full ordered registration list.


## Appendix A. AUTH-D comparison profile

AUTH-D hashes the canonical payment fields directly, with explicit counts for the input and output vectors. Its formula and budget rules are recorded for interpreting the prior experiments.

```text
L_D = T || vl || CS(n_in) || prevouts || amounts || spks || sequences || CS(n_out) || outputs
a = H_auth(L_D)
```

The counts equal the numbers of inputs and outputs of C. Baseline tests used B_TX = 131072 and B_BLOCK = 524288.

For AUTH-D, form the set of distinct T values within each transaction for inputs that reach step 9. Later failure at steps 9 through 11 does not remove a value. L is the length in bytes of L_D, including both counts and excluding the tag prefix. The cost per distinct T is `floor((64 + L + 9 + 63) / 64)` SHA-256 compressions. Sum over the set. Implementations MAY compute this from lengths after step 8 before hashing.

If the AUTH-D transaction sum exceeds B_TX, validators MUST replace every step-0 recognized input result in that transaction with `ERR_AUTH_BUDGET`, even a prior failure or unavailable result. Unrecognized inputs retain null. The AUTH-D block sum MUST add the original transaction sums without cross-transaction deduplication. A sum exceeding B_BLOCK yields `ERR_BLOCK_BUDGET`. Equality passes either limit.

For the block result in section 7, a block budget failure is INVALID. Missing history can reduce the known sum. During block-template selection, sum the charges of the transactions in each proposed group and charge the group upon inclusion. B1 was observed when such a group exceeded the entire AUTH-D block budget, leaving otherwise valid payments out of the generated templates. Both carriers share this budget behavior under AUTH-D. With AUTH-M the separate compression budget does not apply.

For future AUTH-D work, the Phase 7 review proposed bounding the aggregate AUTH-D work of a mempool cluster so that every selection group can fit in an otherwise empty block under the AUTH-D budget. It also proposed checking actual inclusion in the block template. This is a policy follow-up for the documented comparison profile. Further development remains deferred pending evidence of a relevant security advantage. Phase 7 block-template review

| AUTH-D comparison case | Expected result |
|---|---|
| B_TX = 4 | ERR_AUTH_BUDGET |
| B_TX = 5 and B_BLOCK = 4, only the example's charge | Input OK, block ERR_BLOCK_BUDGET |
