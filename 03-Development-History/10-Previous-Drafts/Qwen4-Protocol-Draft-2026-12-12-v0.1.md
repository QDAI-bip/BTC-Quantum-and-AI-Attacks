> **Earlier draft · 2026-12-12**  
> [Read the current proposal selected by the author](../../01-Current-Proposal/PROPOSAL.md)

# QWEN4_PROTOCOL_DRAFT_V0.1 — Zeitlich abgesicherte Zwei-Faktor-Autorisierung für Bitcoin

**Arbeitsname:** Temporal Anchor Authorization (TAA) — Referenzprofil „Unabhängige Endpunkte mit lebendem Beleg-Coin"
**Status:** Vorläufiger Entwurf v0.1 — erstellt am 12. Dezember 2026 im QWEN4-Arbeitsdurchlauf (Auftrag §11). **NICHT final. Keine Aktivierungs-, Mainnet- oder Sicherheitsfreigabe.**
**Sprache:** Deutsch (Fachbegriffe englisch, wie im Projekt üblich).

---

## 0 · Vorbemerkung: Auftrag, Herkunft, Aussageklassen

### 0.1 Was dieser Entwurf ist

Dieser Entwurf entwickelt das im Auftrag beschriebene Referenzmodell (geschützter Haupt-UTXO U, Hilfstransaktion A mit Beleg-UTXO V, Ausgabetransaktion C) zu einer vollständigen, nachvollziehbaren Protokollspezifikation weiter. Er **führt keine neue Konstruktion ein**: Das referenzierte Modell ist die in [`Bitcoin_Inherent_2FA/RESEARCH_STATE.md`](../11-Research-Journal/Temporal-Research-Log-2026-12-11.md), Einträge 19–27, festgelegte Architektur „Unabhängige Endpunkte mit lebendem Beleg-Coin" ([`First_Principles_Temporal_Authorization/CANDIDATE_ARCHITECTURES.md`](../../02-Technical-Research/01-Cryptographic-Foundations/Candidate-Architectures-2026-12-12.md), Abschnitt „Technisches Referenzprofil"). Der Beitrag dieses Dokuments ist die **konsolidierte, normativ formulierte Erstfassung** inkl. Datenstrukturen, Konsensprädikat, Finanzierungs-, Wallet- und Kompatibilitätsregeln sowie die explizite Trennung von gesicherten, bedingten und offenen Aussagen.

Die im Auftrag zitierte Größenreihe (1/4/1.024/65.536 Berechtigungen → 281/298/364/413 vB ohne, 324/341/407/456 vB mit Wechselgeld) wurde in diesem Lauf unabhängig nachgerechnet und stimmt exakt mit [`IMPLEMENTATION_FEASIBILITY.md`](../../02-Technical-Research/06-Consensus-and-Validation/Implementation-Feasibility-2026-12-12.md), Abschnitt „Rechenarbeit und Größen", überein (siehe auch §15). Das synthetische Prüfmodell `temporal_model.py` meldet in diesem Lauf **27 von 27 Erwartungen erfüllt** (Reproduktion, 12.12.2026).

### 0.2 Aussageklassen (Pflichttrennung gemäß Auftrag §9)

Jede tragende Aussage ist klassifiziert:

| Marker | Bedeutung |
|---|---|
| **【Fakt】** | Gesicherte technische Tatsache, durch Projektquelle oder eigenen Nachweis gedeckt (Quellangabe bei Core-Bezug: auf Tag v32.1 festgelegt) |
| **【Math】** | Mathematisch begründete Aussage (Ableitung im Dokument nachvollziehbar) |
| **【Bedingt】** | Bedingtes Sicherheitsargument — gilt nur unter den in §4 genannten Annahmen |
| **【Vorschlag】** | Vorgeschlagener Protokollmechanismus (Dieser Entwurf oder Quelle) |
| **【Hypothese】** | Ungeprüfte Hypothese; kein Bestandteilsnachweis |

**Bitcoin-Core-Bezüge:** Die Quellverweise betreffen den veröffentlichten Stand **v32.1** und wurden im Projektlauf geprüft ([`RESEARCH_STATE.md`](../11-Research-Journal/Temporal-Research-Log-2026-12-11.md) Einträge 22, 25, 27; Core-Quellarchiv gegen SHA256SUMS verifiziert, Prototyp kompiliert). Der QWEN4-Durchlauf selbst hat den Core-Quellbaum **nicht** erneut geöffnet; die Codeaussagen erben den Projektstatus „gegen die Quelle geprüft bei v32.1, nicht mainnet-validiert“. Wo nichts diesem entspricht, steht 【ungeprüft】 bzw. 【Hypothese】.

### 0.3 Verwendete Projektunterlagen (lokal, read-only)

- [`Bitcoin_Inherent_2FA/RESEARCH_STATE.md`](../11-Research-Journal/Temporal-Research-Log-2026-12-11.md) — fortlaufendes Protokoll, Einträge 0–27 (maßgeblich: 16–27)
- [`First_Principles_Temporal_Authorization/FUNDAMENTAL_PRINCIPLES.md`](../../02-Technical-Research/01-Cryptographic-Foundations/Fundamental-Principles-2026-12-12.md) — übergreifendes Kriterium Last(Wτ) ≤ Fτ
- [`First_Principles_Temporal_Authorization/CANDIDATE_ARCHITECTURES.md`](../../02-Technical-Research/01-Cryptographic-Foundations/Candidate-Architectures-2026-12-12.md) — Architekturvergleich + Referenzprofil (Formeln)
- [`First_Principles_Temporal_Authorization/SECURITY_ANALYSIS.md`](../../02-Technical-Research/07-Security-Research/Endpoint-Assumptions-2026-12-12.md) — Voraussetzungen, Satz, Reorg-Fälle, Schranken
- [`First_Principles_Temporal_Authorization/BITCOIN_NATIVE_MECHANISMS.md`](../../02-Technical-Research/06-Consensus-and-Validation/Native-Mechanisms-2026-12-12.md) — vorhandene Mechanismen, nLockTime-Nutzung, Trennlinie
- [`First_Principles_Temporal_Authorization/IMPLEMENTATION_FEASIBILITY.md`](../../02-Technical-Research/06-Consensus-and-Validation/Implementation-Feasibility-2026-12-12.md) — Core-Datenpfad, Größen, Modellprüfung
- [`First_Principles_Temporal_Authorization/IMPLEMENTATION_PLAN.md`](../../02-Technical-Research/06-Consensus-and-Validation/Prototype-Plan-2026-12-12.md) — CheckTemporalPair-Pseudocode, Abnahmekriterien
- [`First_Principles_Temporal_Authorization/CONCLUSIONS.md`](../../02-Technical-Research/01-Cryptographic-Foundations/First-Principles-Findings-2026-12-12.md) — Forschungsurteil, Alice-Beispiel, Zehn-Fragen-Tabelle
- [`First_Principles_Temporal_Authorization/Prototype/FUNDING_MODEL.md`](../03-AC-Model/Funding-Model-2026-12-12.md) — Finanzierungsentscheidung (Eintrag 26)
- `First_Principles_Temporal_Authorization/Prototype/temporal_pair.h` (Laborstand, separat aufbewahrt) + `core-32.1.patch` — kompilierter Regtest-Prototyp (Eintrag 27)
- [`First_Principles_Temporal_Authorization/temporal_model.py`](../../02-Technical-Research/01-Cryptographic-Foundations/Temporal-Model-2026-12-12.py) — synthetisches Modell (27 Erwartungen)
- [`Zeitliche_Autorisierung/11_Hoehe_als_Berechtigungsgrenze.md`](../../02-Technical-Research/04-Authorization-and-Timing/Confirmation-Height-2026-12-11.md) — Höhenregel-Herleitung (Vorläufer des Endpunktprofils)

---

## 1. Abstract

Beschrieben wird ein Ausgabeverfahren für Bitcoin-UTXOs, das eine gewöhnliche Bitcoin-Signatur (Faktor 1) weiterhin zwingend verlangt, diese allein aber nach vollständiger Brechung von ECDSA/Schnorr nicht mehr genügt. Eine zweite, unabhängige Autorisierungsebene ruht ausschließlich auf bereits vorhandene Bitcoin-Eigenschaften: der **tatsächlichen Bestätigungshöhe** eines regulären Beleg-UTXOs im bestehenden UTXO-Set, der **Ursprungshöhe** des geschützten Coins, **SHA-256**-Hashbindung (Merkle-Baum über unabhängige 32-Byte-Geheimnisse), dem **nLockTime-Finalitätstest** und der vollständigen **BIP-340-Signaturprüfung**. Es werden **keine** Post-Quantum-Signaturen, keine externen Orakel, keine vertrauenswürdigen Dritten, keine Commitment-Stores und keine Covenant-Opcodes eingeführt.

Drei Transaktionsrollen: der **geschützte Haupt-Coin U** (natives Programm mit Merkle-Wurzel R; versteckt N = 2^m unabhängige Geheimnisse Sⱼ, jedes mit verbindlicher letzter zulässiger Höhe Dⱼ = h_U + j·w), die **Hilfstransaktion A** (erzeugt den kleinen Beleg-UTXO V mit Commitment Q auf den exakten Zahlungseffekt E, ohne ein Geheimnis offenzulegen) und die **Ausgabetransaktion C** (verbraucht U und V gemeinsam, offenlegt genau ein Geheimnis Sⱼ und ist erst ab Block Dⱼ + k + 1 zulässig).

Die Sicherheit erfüllt die beiden Fundamentalprinzipien konstruktionsbedingt: (I) Die Berechtigung eines Geheimnisses erlischt mit Dⱼ, **vor** dessen Offenlegung in C; (II) sie ist untrennbar an die ursprüngliche Ausgabebedingung von U und die Blockhistorie (Coin-Höhen) gebunden. Ein Angreifer mit beliebig fälschbaren klassischen Signaturen kann nach Offenlegung zwar rechnerisch passende neue Belege bilden — dessen Beleg wäre aber zuspät oder Effektiv.bindungsfremd.

**Status der Belege:** Mathematische Teilaussagen bewiesen (Endpunktarithmetik, Fallzerlegung); Sicherheitsaussage **bedingt** (Voraussetzungen §4); synthetisches Modell 27/27 (reproduziert 12.12.2026); isolierter Bitcoin-Core-32.1-Prototyp des Konsensprädikats kompiliert (Regtest, Eintrag 27); reale Netzwerkvalidierung, quantitative Kryptografie und durchgängige Finanzierung **offen**. Größen: A+C = 281–456 vB je nach Profilbreite (§15).

---

## 2. Motivation

### 2.1 Bedrohungslage

【Fakt】 Bitcoin-Ausgaben werden heute über elliptische Kurven Signaturen (ECDSA, seit Taproot auch Schnorr/BIP-340) autorisiert. Ein Angreifer mit einem ausreichenden quantencomputer (Shor) kann aus jedem veröffentlichten Public Key den privaten Schlüssel ableiten; Adressen mit bekanntem Pubkey sind zusätzlich über „harvest now, decrypt later" heute schon exponiert. 【Hypothese, Größenordnung mit Vorbehalt】 Die Qubit-Bedarfsschätzung für secp256k1 (~525 logische Qubits, preprints.org 202508.1672) wird im Projekt als Hypothese geführt, nicht als Fakt.

Folgen im Vollbruch-Szenario: Jede klassische Signatur ist für jeden Angreifer fertigbar; sie bleibt aber **notwendige Voraussetzung** jeder Transaktion. Ein Schutz muss daher aus Eigenschaften bestehen, die auch dann noch authentisierend wirken, wenn Signaturen wertlos sind.

### 2.2 Leitmotiv „Let Bitcoin defend Bitcoin"

【Vorschlag】 statt eines neuen Signaturalgorithmus werden ausschließlich vorhandene Bitcoin-Eigenschaften als zweite Autorisierungsebene genutzt:

1. **UTXO-Mechanik mit Einmalverbrauch** — competing Spends verbrauchen denselben Coin nur einmal (【Fakt】 CheckTxInputs, v32.1).
2. **Coin::nHeight** — jeder UTXO trägt im bestehenden Chainstate seine Bestätigungshöhe; sie ist für jeden validierenden Node ohne externen Index verfügbar (【Fakt】 [coins.h v32.1](https://github.com/bitcoin/bitcoin/blob/v32.1/src/coins.h#L35-L94)).
3. **SHA-256 / TaggedHash / Merkle-Bäume** — Verbergung und inclusion ohne Offenlegung (【Fakt】 vorhanden; Sicherheitsannahme §4).
4. **nLockTime-Finalitätstest (IsFinalTx)** — erzwingt für nichtfinale Sequenzen strikt Höhe H > nLockTime (【Fakt】 [tx_verify.cpp v32.1](https://github.com/bitcoin/bitcoin/blob/v32.1/src/consensus/tx_verify.cpp#L20-L108)); wird hier als einseitige **Obergrenze** für die zulässige Beleg-Höhe zweckentfremdet (§6.4, 【Vorschlag】).
5. **BIP-340/341-Signaturprüfung** — bleibt auf jedem Pfad obligatorisch und bindet die tatsächlichen Prevouts (【Fakt】 vorhanden; Ausnutzbarkeit im Szenario = angreiferseitig).

### 2.3 Abgrenzung

【Fakt, Quellen im Projekt】

- **BIP 360/361** (P2MR, Migration/Sunset): ersetzen das Signaturverfahren; dieses Protokoll behält es bei und ergänzt eine zeitliche Ebene. Kein Konkurrenzverhältnis per Konstruktion; Positionierung offen (§16).
- **Dryja-Fawkescoin-Variante** (commit/reveal über OP_RETURN + neuer KV-Store pro Node): dieser Entwurf braucht **keinen** Commitment-Store; Zustandsträger ist das vorhandene UTXO-Set (UTXO-Verkettung).
- **Nagaev-Helfer-UTXO** (bitcoindev 20.07.2025): strukturell nächster Verwandter (Beleg-UTXO mit Mindestalter, Mitverbrauchen beim Spend); ohne Zahlungs-/Effektbindung bleibt dort das Kopierproblem (【Fakt】 im Projekt dokumentierter Vergleich).
- **Covenant-Linie (QVault/CTV, Parallelprojekt `~/research/bip-qday`)**: nutzt Template-Bindung via Covenant-Opcodes; dieses Profil kommt **ohne jeden neuen Opcode** aus. Die beiden Linien sind getrennte Forschungsstränge; dieser Entwurf folgt dem im Auftrag referenzierten Endpunktmodell.

### 2.4 Zwei-Faktor-Semantik

【Vorschlag】 Faktor 1 = klassische Signatur (notwendig, auf jedem Pfad erzwungen). Faktor 2 = knowledge eines hashgebundenen,,heightgebundenen Geheimnisses Sⱼ (+ dessen rechzeitiger Benutzung). Faktor 2 ist vom kompromittierten klassischen Schlüssel unabhängig (§4, A2). Weder Nutzerkooperation noch Miner-Vertrauen noch externer Dienst sind erforderlich.

---

## 3. Fundamentale Sicherheitsprinzipien

### 3.1 Prinzip I — Erlöschen der Autorisierungsberechtigung vor Offenlegung

【Math, Herleitung in FUNDAMENTAL_PRINCIPLES.md】 Für jeden Zeitpunkt τ sei Wτ das gesamte bis dahin zugänglich gewordene Zusatzwissen, Fτ die höchste gegen Änderungen angenommene Präfixhöhe, Last(Wτ) die höchste über Wτ noch nutzbare Einschreibehöhe einer Teilberechtigung. **Hinreichende Bedingung:** Bei jeder Freigabe gilt

    Last(Wτ) ≤ Fτ.

**Erfüllung durch das Profil:** Sⱼ autorisiert die Registrierung eines Belegs V nur für Höhen h_V ≤ Dⱼ. Die Offenlegung von Sⱼ erfolgt frühestens in C, das erst ab Block Dⱼ + k + 1 zulässig ist (Finalitätstest). Zum Offenlegungszeitpunkt ist der Präfix bis Dⱼ stabil (A4): jeder für Sⱼ nutzbare Beleg stand bis dahin fest; ein **neuer** Beleg für Sⱼ müsste h_V ≤ Dⱼ haben und wäre damit zu spät. Die Berechtigung ist erloschen, bevor sie öffentlich wird. 【Bedingt】 — vorausgesetzt, der Präfix bis Dⱼ bleibt stabil (sonst siehe Fork-Fall, §4/§16).

Zusätzlich: Eine **zuvor ordnungsgemäß autorisierte Zahlung bleibt ausführbar** — C hängt nicht am Geheimnis als solchem, sondern an der in Q bereits fest verankerten Effektbindung; die Offenlegung macht nur die *Registrierungs*berechtigung transparent, nicht die *Zahlung* umwandelbar (§10, R8).

### 3.2 Prinzip II — Bindung an einen nicht substituierbaren Bezugspunkt

【Vorschlag + Fakt】 Die Autorisierungsberechtigung ist vierfach verankert:

1. **Ursprüngliche Ausgabebedingung von U:** das Programm von U enthält R = H_lock(B ‖ P ‖ root) und wird bei der Funding-Transaktion ein für alle Mal festgelegt; ein Ersetzen erfordert den Verbrauch von U selbst (UTXO-Einmalverbrauch, 【Fakt】).
2. **Ursprungshöhe h_U:** die Bestätigungshöhe des Funding-Blocks, aus der im Chainstate; sie bestimmt einmalig den Ursprung der Endpunkttermine Dⱼ = h_U + j·w.
3. **Tatsächliche Beleg-Höhe h_V:** aus Coin::nHeight von V; die Größenordnung h_V ≤ Dⱼ ist die zeitliche Kernregel.
4. **Klassische Signatur über die tatsächlichen Prevouts:** die BIP-341-DEFAULT-Nachricht bindet beide realen Outpoints und Skripte von C (【Fakt】 BIP-341-Vorbereitung; Ausnutzung im Szenario bleibt dem Angreifer vorbehalten, 【Bedingt】).

**Nicht substituierbarkeit:** Ein Angreifer kann keinen der Bezugspunkte ersetzen, ohne (a) den stabilen Präfix bis Dⱼ zu ersetzen (Präfixannahme — substanzieller Teil der Sicherheit, 【Bedingt】) oder (b) eine SHA-256-Vorkollision/-Urbild-Suche zu gewinnen (§4, A3). Die Blockchain besitzt keine absolute Finalität; ihre historische Stabilität ist ausdrücklich als Sicherheitsannahme geführt (Auftrag §3, A4).

### 3.3 Zuordnung Prinzip → Mechanismus

| Prinzip | Mechanismus | Erzwungen durch |
|---|---|---|
| I: Erlöschen vor Offenlegung | h_V ≤ Dⱼ; C ab Dⱼ+k+1; Einzeloffenlegung | Konsensregeln R5/R6 (§10) |
| I: Altzahlung bleibt ausführbar | Q bindet E (effekt) ohne Zirkelschluss auf die Beleg-ID | R8 + Signatur R9 |
| II: Ursprüngliche Bindung | R im U-Programm; Einmalverbrauch von U | R7 + UTXO-Syntax |
| II: Historischer Bezugspunkt | h_U, h_V aus Chainstate | R2/R6 + Coin::nHeight |
| II: Nicht ersetzbarkeit | Hashbindung (Lock, Leaf, Node, Effect, Receipt) | A3-Annahmen |

---

## 4. Sicherheitsannahmen

### 4.1 Angreifermodell

【Fakt, entsprechend SECURITY_ANALYSIS.md】 Eve (Angreiferin) kann:

- jederzeit jede für eine konkurrierende Zahlung erforderliche **klassische Signatur** erzeugen (Vollbruch ECDSA/Schnorr);
- **Mempool, verworfene Übertragungen und frühere Ketten** beobachten;
- für jedes C die obligatorische klassische Signatur erzeugen; eigene Coins, eigene Policies und Belege erzeugen, Auftragstexte erraten, offene Daten kopieren;
- **Reihenfolge und Blockaufnahme beeinflussen** sowie Reorgs innerhalb der expliziten Präfixannahme herbeiführen;
- Lecks aus verschiedenen Sitzungen **kombinieren**.

Alice kontrolliert die ehrliche Einrichtung und zunächst das zusätzliche private Material (Sⱼ, t, klassischer Schlüssel bis zum Bruch). Vollnodes validieren denselben Konsens deterministisch ohne externe Uhr.

**Nicht in Eve gelegt:** Extraktion von Alices Geheimquelle außer über die Annahmen A2/A3 (Malware/Erpressung sind eigene Klassen, siehe THREAT_MODEL der Parallel-Linie — hier nicht übernommen); unbeschränkte Präfixersetzungen über die Annahme A4 hinaus.

### 4.2 Hard-/Soft-Annahmen

【Fakt, Projekt】

- **H1 (Szenario):** ECDSA/Schnorr/secp256k1 = gebrochen. Alice' klassischer Schlüssel ist dem Angreifer bereits vor dem Funding bekannt.
- **H2 (Krypto):** SHA-256/TaggedHash-Preimage-Widerstand ≥ 2^128 gegen einen Grover-Angreifer bei 32-Byte-Geheimnissen (2^256 → 2^128). **Alle Geheimnisse sind 256 Bit.**
- **H3:** Kollisionsresistenz von SHA-256 wird **nicht** angenommen (BHT-Kollisionen ~2^128【Hypothese/Quant, nicht bewiesen für dieses Profil】); das Protokoll baut nicht auf Kollisionsfreiheit — die verwendeten Rollen nutzen 2nd-Preimage-artige Bindungen.
- **H4 (Struktur):** Präfixstabilität bis Dⱼ (A4) ist eine **ökonomisch-konsensuelle**, keine kryptografische Annahme. Keine maximale Mempool-Verweildauer, keine obere Schranke für die reale Zeit eines Blockfensters.

### 4.3 Formale Voraussetzungen (A1–A5, entsprechend SECURITY_ANALYSIS.md)

- **A1 — Einrichtung und Bindung.** R wurde von Alice selbst gebildet; Alice prüft U, Betrag, Netzwerk und Programm, bevor sie U als geschützt ansieht. Eindeutige Kodierung, feste Baumform und Hashbindung verhindern eine alternative Öffnung unter anderem P, Profil, Index oder Geheimnis. Die spätere E-Berechnung bindet den tatsächlichen u und alle gebilligten wirtschaftlichen Felder. Sämtliche Spend-Pfade werden durchgesetzt.
- **A2 — Vertraulichkeit je Index.** Bei frischen unabhängigen Sⱼ bleiben unveröffentlichte Werte trotz aller anderen Blätter, Pfade, Zahlungsdaten und alten Q verborgen. Bei Ableitung aus einer Quelle setzt dies eine geeignete PRF, eindeutige Labels und ein Backup **außerhalb** des kompromittierten klassischen Zustands voraus. Ein verlorener Master ist nicht gedeckt.
- **A3 — Vorrat und spätere Zielwertbindung.** Vor dem ersten effektiven Bekanntwerden von Sⱼ kann Eve keine nutzbare unbekannte eigene Öffnung erstellen. Zu den vorher feststehenden Q darf sie auch **nach** Erhalt von Sⱼ keine ungebilligte passende Nachricht finden (eigener Zufallswert, andere Belegschlüssel, viele eigene Inputs, alternative Paarungen, zweite Öffnungen echter Belege, adaptive Vorarbeit). Ein Node erfährt aus Q allein nicht, wann die betreffende Partei das Geheimnis kannte.
- **A4 — Präfix und Freigabe.** Für jedes j bezeichnet τⱼ den frühesten Zeitpunkt, an dem Eve unter diesem Index wirksam neue Q bilden kann (inkl. früherer Lecks). Bei τⱼ ist der von Alice geprüfte Präfix der aktiven Kette durch Dⱼ bereits stabil für die später betrachteten Zweige. Die Wallet prüft vor der ersten Weitergabe von C: Tip ≥ Dⱼ + k. Der stabile Bereich enthält auch die Funding-Instanz mit ihrer Höhe.
- **A5 — Konsens.** Die echte Coin-Sicht, Beträge, Höhen, tatsächlichen Transaktionsfelder, Programmrollen und Aktivierungsregeln werden deterministisch im selben Zweig ausgewertet. Fehlende Daten werden niemals durch eine Behauptung des Spenders ersetzt.

### 4.4 Zusammengeführte Schranke (qualitativ)

【Math/Bedingt】 Für N Indizes, Ereignisse Bind (Lock-/Effektbindung verletzt), Node (Konsensfehler), Leakⱼ, Targetⱼ, Forkⱼ:

    Pr[Umleitung] ≤ Pr[Bind] + Pr[Node] + Σⱼ (Pr[Leakⱼ] + Pr[Targetⱼ] + Pr[Forkⱼ])

Inklusion schlechter Ereignisse, keine Unabhängigkeit nötig, **keine numerische Garantie**. Für M vorab feststehende Ziele und q frische klassische Abfragen mit ideal zufälligen 256-Bit-Ausgaben liegt der reine Suchterm bei höchstens min(1, M·q/2^256). Übertragung auf adaptive Vorarbeit, Quantenabfragen, korrelierte Eingaben oder viele UTXOs ist **nicht** ohne Weiteres gültig. 【Explizit offen】 Eine allgemein anerkannte konkrete Sicherheitsreduktion des Profils fehlt (SECURITY_ANALYSIS.md, Abschnitt „Satz").

### 4.5 Drei getrennte Zielgrößen (nicht verwechseln)

【Fakt, FUNDAMENTAL_PRINCIPLES.md】

1. **Autorisierungssicherheit:** Kein akzeptiertes C erzielt einen nie gebilligten Effekt. Erneute Auslieferung desselben Effekts ist zulässig.
2. **Fortgeltung:** Ein gebilligter Auftrag bleibt ausführbar, solange Inputs verfügbar und Blöcke erhalten sind. Bei zwei exclusiven Spends kann nur einer bestätigt werden; ein Recht auf einseitigen Widerruf besteht **nicht**.
3. **Verfügbarkeit:** Neue Zahlungen können finanziert, bestätigt, rekonstruiert und bezahlt werden — **nicht garantiert** bei unbeschränkter Zensur, verlorenen Geheimnissen, verbrauchten Inputs oder abgelaufenem letztem Endpunkt (siehe §11, I8).

---

## 5. Protokollarchitektur

### 5.1 Rollen und Objekte

| Objekt | Rolle | Träger |
|---|---|---|
| **U** | Geschützter Haupt-Coin; Lock/Anker mit Merkle-Wurzel R | natives Programm, 34 Bytes (OP_16 ‖ 32B R) |
| **F** | Gebühren-/Vorrats-Coin für A | P2WSH (Hashlock t + klassische Signatur), §11 |
| **A** | Hilfstransaktion / Registrierung; erzeugt V | klassische Tx, Input = F |
| **V** | Beleg-UTXO; Commitment Q auf Effekt E; regulärer UTXO | natives Programm, 35 Bytes (OP_16 ‖ 0x01 ‖ 32B Q) |
| **C** | Ausgabetransaktion; verbraucht U+V als genaues Paar | klassische Tx, 2 Inputs |
| **Sⱼ** | Unabhängiges Geheimnis je Berechtigung (32 Bytes) | nur Wallet/Offenlegung in C |
| **Dⱼ** | Letzte zulässige Höhe für den Beleg zu Blatt j | h_U + j·w (Konsensregel) |

### 5.2 Phasenablauf (Referenzbeispiel: U in Block 99, m=2, w=10, k=6)

【Vorschlag, Beispiel aus CONCLUSIONS.md】

1. **Funding (Block 99):** Empfang von U über 1,1 BTC together mit F (2.000 sat) im selben Funding. h_U = 99. Endpunkte: D₁ = 109, D₂ = 119 (N = 4).
2. **Zahlungswahl:** Alice legt jetzt Empfänger (Bob), Betrag (100.000.000 sat), geschütztes Wechselgeld (9.999.000 sat) und Gebührenspielraum fest. Sie wählt Blatt j (hier j=1, da A vor Block 109 bestätigt werden soll).
3. **Registrierung A (Block 105):** A verbraucht F (Gebühr 1.000 sat), erzeugt V über 1.000 sat mit Q = H_receipt(B ‖ R ‖ j ‖ S₁ ‖ E). **S₁ bleibt geheim.** A wird in Block 105 bestätigt (h_V = 105 ≤ D₁ = 109 ✓).
4. **Reifeprüfung:** Alice wartet, bis der letzte zulässige Block (109) ausreichend tief liegt; sie prüft selbst auf Tip ≥ 115 (= D₁ + k).
5. **Ausführung C (frühestens Block 116):** C = [u, v], offenlegt S₁, Signatur und Wechselgeld an sich selbst. fee(C) = 2.000 sat. Fee über A+C insgesamt: 3.000 sat.
6. **Node-Prüfung:** Der Node findet U und V im UTXO-Set (Kennt h_U = 99, h_V = 105), rekonstruiert D aus nLockTime, prüft h_V ≤ D₁, Merkle-Pfad, Lock R, Effekt E → Q gegen V, Signatur. **Weder Blockkörper von 105 noch ein Transaktionsindex nötig** — auch für pruneende Nodes (【Fakt】 solange beide Coins im UTXO-Set leben).

Warum nicht früher? Noch in Block 109 könnte jemand mit Alices Geheimnis einen anderen Auftrag hinterlegen. Nach 109 ist das Blatt für neue Belege geschlossen; Eves nach Offenlegung berechenbare passende Q wäre zu spät (h_V > D₁) oder effektefremd.

### 5.3 Die drei Festlegungsebenen (Auftrag §4)

| Ebene | Zeitpunkt | Inhalt | Unwiederrufbarkeit |
|---|---|---|---|
| Ursprüngliche Autorisierungsberechtigung | Bei U-Erstellung (Funding) | Baum, R, Endpunktschedule Dⱼ, P | Fix in U-Programm; Ersetzen = U Verbrauch |
| Konkrete Zahlungsentscheidung | Bei A | E bindet Empfänger, Beträge, alle C-Felder; Q verankert sie | Fix in V-Programm (substituierbar nur bei gleichem Wert+Höhe, §8.4) |
| Ausführung | Bei C | Offenlegung Sⱼ + Signatur + Pair-Form | Einmaliger Verbrauch von U und V |

### 5.4 Zustandsmodell (Wallet, Kurzfassung — Details §12)

    vorbereitet → Q herausgegeben → V bestätigt → Frist stabil →
    Öffnung protokolliert → C herausgegeben → C bestätigt

Der Status einer möglichen Offenlegung ist **monoton**; ein Disconnect setzt nur den Kettenstatus zurück, nie den Freigabestatus.

---

## 6. Definition der benötigten Datenstrukturen

Alle Definitionen stimmen im Einzelnen überein mit [`CANDIDATE_ARCHITECTURES.md`](../../02-Technical-Research/01-Cryptographic-Foundations/Candidate-Architectures-2026-12-12.md), Abschnitt „Technisches Referenzprofil", und dem Prototyp-Header `temporal_pair.h`. **Kodierung:** little-endian, vorzeichenlos, feste Feldlängen, Bitcoin-Wire-Order für Outpoints/Outputvektoren, kanonische CompactSize.

### 6.1 Profilparameter (vorab gebunden)

| Parameter | Bedeutung | Testprofil |
|---|---|---|
| G | Genesis-Hash in Wire-Reihenfolge (Netzkennung) | fest |
| m | Baumtiefe; N = 2^m Endpunkte | m = 2 (N = 4) |
| w | Abstand zweier Endpunkte in Blöcken | w = 10 |
| k | Sicherheitsabstand hinter Dⱼ | k = 6 |
| P | 32-Byte-x-only-Schlüssel (klassisch) | fest |
| H_tag | BIP-340-Tagged-SHA256, domänensepariert je Rolle | Tags §6.7 |

Kein Parameter ist eine Mainnet-Empfehlung.【Fakt】

### 6.2 Geheimnisbaum

    B   = H_profile(G ‖ uint32(m) ‖ uint32(w) ‖ uint32(k))
    Lⱼ  = H_leaf(B ‖ P ‖ uint32(j) ‖ Sⱼ)          j = 1..N, 32 Bytes
    parent = H_node(left ‖ right)                  innere Knoten, sortiert
    R   = H_lock(B ‖ P ‖ root(L₁,…,L_N))

- Vollständiger binärer Baum, exakt m geordnete Geschwisterwerte je Pfad.
- **Position:** Index j−1 (0-basiert); Bit r von j−1 bestimmt auf Ebene r (ab dem Blatt) die linke bzw. rechte Rolle.
- Die Geheimnisse Sⱼ sind unabhängig zufällig (32 Bytes) oder über eine domänengetrennte PRF je Coin und Index eindeutig abgeleitet (A2).
- 【Vorschlag】 Ein einziger zusätzlicher zufälliger Wallet-Seed mit PRF-Ableitung liefert rechnerische Trennung; bei Masterverlust sind alle Werte betroffen.

### 6.3 Die beiden Programmtypen

    U.scriptPubKey = OP_16 ‖ R                    (34 Bytes; native Witness-Version, Labor: v16)
    V.scriptPubKey = OP_16 ‖ 0x01 ‖ Q             (35 Bytes; Führungsbyte 0x01 = Beleg-Rolle)

【Vorschlag】 Eine **derzeit unbenutzte** native Witness-Version mit zwei disjunkten Formen; die konkrete Versionsvergabe ist offen (Labor reserviert v16). Kein schwächerer Spend-Pfad (kein Key-Path) — Durchsetzung auf jedem Pfad. P2SH-Wrapper erhalten **keine** Schutzbehauptung.

### 6.4 Endpunkte und Zeit

    Dⱼ    = h_U + j·w        (letzte zulässige Höhe für V zu Blatt j; h_U = Funding-Höhe aus Coin::nHeight)
    C.nLockTime = Dⱼ + k     Höhenmodus, 0 < Wert < 500.000.000
    C.version   = 2
    C.sequenzen = [0xfffffffd, 0xfffffffd]

【Fakt】 Das gesetzte höchste Bit von 0xfffffffd schaltet die relativen BIP-68-Bedingungen aus; der bestehende Finalitätstest (IsFinalTx) verlangt dann für einen Kandidatenblock der Höhe H strikt **H > Dⱼ + k**, d. h. früheste Bestätigung von C ist Block Dⱼ + k + 1. 【Vorschlag】 Dieselbe Feldnutzung trägt damit gleichzeitig die implizite Auswahl des zulässigen Geheimnisses (via Dⱼ-Schedule) und die Mindestreife von C. Das Feld ist für diesen Spend anschließend für andere unabhängige Absolute-Sperrzeiten belegt.

### 6.5 Effektbindung und Belegcommitment

    E = H_effect(B ‖ u ‖ value(U) ‖ value(V) ‖ version(C) ‖ nLockTime(C)
                ‖ sequence[0] ‖ sequence[1] ‖ vollständiger Outputvektor(C))
    Q = H_receipt(B ‖ R ‖ uint32(j) ‖ Sⱼ ‖ E)

- **u** = Funding-Outpoint von U (32-Byte-TXID Wire-Order ‖ uint32 vout), 36 Bytes.
- **Outputvektor:** kanonische CompactSize-Anzahl, unveränderte serialisierte CTxOut inkl. Scriptlängen und Reihenfolge; scriptSigs leer; kein Annex.
- **Zirkelfreiheit (bewusst):** E bindet u, beide Eingangswerte und **alle** wirtschaftlichen Ausgaben, lässt aber den Outpoint v und das Script von V aus — beide wären sonst von Q selbst abhängig. 【Math】 Ein wert- und inhaltsgleicher Beleg ist substituierbar, falls auch seine Höhe passt; **Berechtigung, geschützter Outpoint, Höhengrenze und Zahlungseffekt bleiben fest.** Soll ausschließlich eine bestimmte A-Instanz gelten, wäre eine weitere Bindung nötig (【offen】 §16); die im Szenario fälschbare klassische Signatur allein bietet diese stärkere Garantie nicht.
- value(V) steht **vor** Erstellung von A fest.

### 6.6 Transaktionsform C (normativ)

    C.vin       = [u, v]                       genau zwei native Inputs, in dieser Reihenfolge
    C.witness[0] = [P(32), Sⱼ(32), sibling_0(32), …, sibling_{m−1}(32), sig(64)]
    C.witness[1] = []                          leer — V ist nur im vollständig geprüften Paar consumierbar
    C.version    = 2;  Sequenzen je 0xfffffffd;  scriptSigs leer;  kein Annex

【Vorschlag】 V's leerer Witness bedeutet **keine** Freigabe durch jedermann: Die Paarprüfung (§10) erzwingt den gemeinsamen Kontext. Die BIP-340-Signatur von Input 0 über das BIP-341-DEFAULT-Schema (ext_flag 0, kein Annex) bindet auch den tatsächlichen v und beide vollständigen Prevouts.

### 6.7 Tag-Register (Labor-Stand, offen)

| Rolle | Tag (Labor) |
|---|---|
| Profil | `test/profile` |
| Blatt | `test/leaf` |
| innerer Knoten | `test/node` |
| Lock (U) | `test/lock` |
| Effekt | `test/effect` |
| Beleg (V) | `test/receipt` |

Finalisierung der Tags und der Hashwahl (Tagged-SHA-256 vs. HMAC-Variante aus dem Höhenmodell-Vorläufer) ist 【offen】 (§16). Die Annahme ist ausdrücklich: Verbergung und spätere Zielwertbindung einer **festen, domänengetrennten Hash-Eingabe** mit einer einzigen festen Feldstruktur (keine frei anhängbare Nachricht).

### 6.8 Finanzierungsobjekt F (Prototype, entsprechend FUNDING_MODEL.md)

    F.script  = P2WSH( SHA256 <SHA256(t)> EQUALVERIFY <komprimierter Test-Pubkey> CHECKSIG )
    Witness(A) = [ECDSA-Signatur mit SIGHASH_ALL, t, witnessScript]
    value(F)   = fee(A) + value(V)

t ist ein frischer Zufallswert, **unabhängig** von den Blattgeheimnissen. Details und Grenzen: §11.

---

## 7. Erstellung eines geschützten UTXO

【Vorschlag, normativ in Schritten】

1. **Quelle erzeugen:** frische unabhängige Geheimquelle (32 Bytes je Blatt) oder PRF-Ableitung mit domänengetrennten, pro Coin und Index eindeutigen Labels (A2). Backup der Quelle **außerhalb** des kompromittierten klassischen Zustands.
2. **Baum bilden:** N = 2^m Blätter Lⱼ = H_leaf(B ‖ P ‖ j ‖ Sⱼ); vollständige Form, feste Ordnung; Wurzel R = H_lock(B ‖ P ‖ root). Wallet-Kosten: N Blätter + N−1 innere Knoten (ein Node berechnet später nur den einen Pfad).
3. **Programm bilden:** U = natives Programm der neuen Version mit den 32 Bytes R. Die Wallet legt ausschließlich das fertige Programm vor.
4. **Funding:** eine einzige Funding-Transaktion mit den Outputs [U (Betrag), F (§6.8), optional Wechselgeld]. **Jeder Coin und jedes Wechselgeld verwendet neue Geheimnisse** (Einmalverbrauch des Locks). Der echte Funding-Block h_U bestimmt einmalig den Ursprung der relativen Endpunkte; die Regel ist schon im ursprünglichen Lock festgelegt. **Keine Selbstreferenz** auf die künftige Funding-TXID (u wird erst später in die Zahlung eingebunden).
5. **Prüfpflicht der Ownerin (A1):** U, Betrag, Netzwerk und Programm werden geprüft, **bevor** U als geschützt gilt. Ein gleich aussehendes, vor Aktivierung erzeugtes Programm erhält keinen Schutzanspruch (§10, R0).
6. **Dokumentieren:** h_U, u, Parameter (m, w, k, Tags, Netzkennung), Baum/R, alle Sⱼ, P, Funding-Outpoint — in das erweiterte Backup (§12).

【Beispiel】 U über 1,1 BTC in Block 99; m=2 → vier Wahlmöglichkeiten mit Endpunkten 109, 119, 129, 139 (Fortsetzung der Reihe; im CONCLUSIONS-Beispiel werden nur 109/119 genannt, da die kurze Laufzeit nur die Darstellung dient).

**Grenzen:** Der Schutz beginnt mit der Bestätigung von U nach Aktivierung. Für Adressen mit längst bekanntem Pubkey (long exposure) ist dieses Verfahren **keine** Nachrüstung ohne rechtzeitige Neuregelung — die Migrationsfrage gehört in die Einordnung gg. BIP 360/361 (§16).

---

## 8. Autorisierung einer Zahlung (Hilfstransaktion A)

### 8.1 Zahlungsfestlegung

Die konkrete Zahlungsentscheidung fällt **hier**: Empfängeradresse, Betrag, geschütztes Wechselgeld, Beträge und die gesamte C-Outputstruktur werden festgelegt und in E fixiert (eingefroren). Der geschützte Outpoint u und die Werte value(U), value(V) sind bekannt; die C-Felder werden unter Annahme von C's finaler Form in die E-Berechnung eingesetzt (version 2, nLockTime = Dⱼ + k, Sequenzen 0xfffffffd, Outputvektor exakt so wie in C).

### 8.2 Indexwahl und Frist

- Alice wählt j so, dass Dⱼ ≥ geplante A-Bestätigungshöhe + Sicherheitsabstand. Bei Überhang darf sie **unmittelbar einen späteren Endpunkt** nutzen (einseitige, überlappungsfähige Rechte: D₁ = 109, D₂ = 119; bei A in 108 wird noch das bis 119 geltende Recht genutzt — Wartezeit richtet sich dann nach 119). 【Vorschlag, entsprechend CANDIDATE_ARCHITECTURES.md】
- **Kein vorher vereinbarter Einsendeschluss** und kein globaler Kandidatenwettbewerb: Die Blockchain bestimmt durch die Aufnahme von A selbst, welchen Teil des geheimen Wissens Alice später freigibt (§3.1).

### 8.3 Bau von A

1. E berechnen (§6.5) — erfordert value(V), das vorab feststeht.
2. Q = H_receipt(B ‖ R ‖ uint32(j) ‖ Sⱼ ‖ E) berechnen.
3. A bauen: Input = F; Witness(A) = [Signatur, t, witnessScript] (§6.8); einziger Output = V mit scriptPubKey = OP_16 ‖ 0x01 ‖ Q und dem vorab festgelegten Wert (z. B. 1.000 sat). Fee(A) aus F.
4. **A Bestätigung durch Höhe ≤ Dⱼ.** Die Wallet prüft die tatsächliche Höhe von V selbst und den eigenen Zweig. Verspätet A (h_V > Dⱼ), ist der Beleg für j unbrauchbar → strandet (【Fakt】 mögliches Ergebnis; CONCLUSIONS: „Ein unbrauchbar gewordener V kann dauerhaft gebunden bleiben").
5. Wallet protokolliert Q als „herausgegeben" (monotomer Status, §12). **Sⱼ bleibt bei Alice.**

### 8.4 Was A nicht leistet (offen dokumentiert)

- **Kein exklusives Recht auf eine A-Instanz:** Da E v und V's Script bewusst auslässt (Zirkelfreiheit), ist ein gleichwertiger, gleich hoher Beleg substituierbar (§6.5). Die Autorisierung, der geschützte Outpoint, die Höhe und der Effekt bleiben gebunden.
- **Kein Widerruf:** Zwei echte Aufträge unter demselben Geheimnis machen beide zahlungsfähig (bei rekonstruierbaren Effekten); nur einer kann U verbrauchen; die letzte Wahl hat keinen garantierten Vorrang (§12, §16).
- **Keine Finanzierungsgarantie:** A braucht eigene verfügbare Mittel; der klassische Signatorteil schützt die Finanzierung im Szenario nicht (§11, I8).

---

## 9. Ausführung einer Zahlung (Ausgabetransaktion C)

### 9.1 Vorbedingungen (Wallet)

1. V bestätigt mit h_V ≤ Dⱼ (Wallet prüft Höhe und Herkunft selbst).
2. U unverbraucht, derselbe Zweig, h_U unverändert.
3. **Tip ≥ Dⱼ + k** — Alice prüft die Kette selbst (keine externe Uhr, keine Finalitätsdelegation).
4. Freigabestatus: Sⱼ wurde noch nie earlier weitergegeben (monotoner Wallet-Status); E-Felder unverändert.

### 9.2 Bau von C

Exakt die Form aus §6.6. Die Offenlegung von Sⱼ in C ist der **erste und einzige** offizielle Publikationszeitpunkt dieses Geheimnisses. Die klassische Signatur (Faktor 1) wird über die BIP-341-DEFAULT-Nachricht von Input 0 gebildet und deckt ab: beide tatsächlichen Prevouts (Scripts + Werte), den gesamten Transaktionskontext.

### 9.3 Node-Validierung (Reihenfolge, deterministisch)

【Vorschlag, normativ als R1–R9 in §10; hier als Ablauf】

1. Inputauflösung über CCoinsViewCache::AccessCoin für beide Outpoints → echte Scripts, Werte, Höhen (Coin::nHeight).
2. Rollenerkennung: beide Inputs müssen die exakten nativen Formen [U, V] in dieser Reihenfolge tragen.
3. Formatprüfung: version 2, leere scriptSigs, Sequenzen 0xfffffffd, Witness-Form exakt [P, Sⱼ, m Geschwister, sig64] + leerer V-Witness; Längenprüfung **vor** Allokation; kein Annex.
4. Finalität: IsFinalTx → H > nLockTime; 0 < nLockTime < 500.000.000.
5. Endpunkt: D = nLockTime − k; D > h_U; (D − h_U) mod w = 0; j = (D − h_U)/w mit 1 ≤ j ≤ N — **eindeutig bestimmt**.
6. Höhenregel: h_U < h_V ≤ D.
7. Merkle-Nachweis: Blatt Lⱼ aus (P, j, Sⱼ) rekonstruieren, geordneten Pfad (m Geschwister, Rollen aus j−1) hochholen → root; R = H_lock(B ‖ P ‖ root) muss mit dem **realen** U-Programm übereinstimmen.
8. Effektbindung: E aus den echten Daten bilden; Q = H_receipt(B ‖ R ‖ j ‖ Sⱼ ‖ E) muss mit dem **realen** V-Programm übereinstimmen.
9. Signatur: BIP-340.Verify(P, DEFAULT-Nachricht(Input 0, reale Prevouts), sig) — 【Fakt】 XOnlyPubKey::VerifySchnorr, v32.1.

**Kein historischer Lookup:** Weder der Blockkörper von A noch ein TX-Index noch eine fremde Chronologie werden benötigt; nur UTXO-Daten, C selbst und die Kandidatenhöhe (【Fakt】 für pruneende Nodes, solange die Coins leben — CONCLUSIONS; IMPLEMENTATION_FEASIBILITY „Pruning und IBD").

### 9.4 Wiederholung und Fehlschläge

- **Reorg vor Offenlegung** (z. B. Block 105 verschwindet): Zahlung kann nach erneuter Reife und bei verfügbaren Inputs **wiederholt** werden; der Freigabestatus bleibt monoton (kein Zurücksetzen des Leck-Status durch Disconnect — 【Vorschlag】 Wallet-Regel).
- **Reorg nach Offenlegung:** siehe §16 (Fork-Fall; keine endliche Tiefe genügt im Modell gegen beliebiges Ersetzen des zulässigen Bereichs).
- **Bestätigt identische C** (gleiches Template): kein Diebstahl — der Effekt geht ans Eigner-Ziel; höchstens Gebührenverschwendung/DoS (【Math】, CONCLUSIONS, Abschnitt Eve: Eves neu bestätigter Output wäre zu spät entstanden; für eine spätere Frist müsste sie ein anderes, noch geheimes Blatt öffnen).

### 9.5 Gebührenbilanz im Beispiel

Fee(A) = 1.000 sat (aus F), fee(C) = value(U) + value(V) − Σ Outputs = 110.001.000 − 109.999.000 = 2.000 sat. Der Beleg V finanziert einen Teil von C. Nettogebühr Alice über A+C: 3.000 sat.

---

## 10. Zusätzliche Konsensbedingungen

### 10.1 Was vorhandene Regeln bereits leisten (【Fakt】)

- **CheckTxInputs / CheckTransaction:** kein Doppelspend, Wertebereich, keine leeren Inputs.
- **IsFinalTx / SequenceLocks:** Absolute/relative Sperrzeiten (BIP 65/68/112/113).
- **Merkle-/Witness-Framing, TXID/WTXID, SegWit-Commitment:** unverändert.
- **Coin::nHeight:** Confirmation-Tiefe ohne externes Register.
- **BIP-340/341-Signaturprüfung + Vorberechnungsbausteine.**
- **Undo/DisconnectBlock, UTXO-Verbrauch, Pruning-Infrastruktur.**

【Fakt, entsprechend BITCOIN_NATIVE_MECHANISMS.md】 CLTV (BIP 65) vergleicht eine **Untergrenze** mit dem Locktime-Feld; CSV (BIP 112) arbeitet mit der relativen Sperre eines Inputs. **Beide liefern allein keine frei verwendbare Aussage über die späteste tatsächliche Entstehungshöhe des anderen Inputs.** Eine Standard-Script-Konstruktion für das vollständige Prädikat folgt daraus nicht; ein universeller Unmöglichkeitsbeweis für alle indirekten Script-Techniken wird **nicht** beansprucht. → Die Paarprüfung erfordert neue Konsenssemantik (Integration, kein neuer Opcode).

### 10.2 Normative Zusatzbedingungen (CheckTemporalPair)

【Vorschlag; Pseudocode in IMPLEMENTATION_PLAN.md §2, Prototyp in temporal_pair.h】 Eine Transaktion ist gültig, wenn zusätzlich zu allen üblichen Regeln gilt:

- **R0 (Trigger):** Mindestens ein Prevout trägt eine der beiden exakten nativen Formen **und** wurde seit Aktivierung erzeugt (Herkunftsregel; Detail offen, §16). Coinbase und inaktive Regel: bisherige Behandlung. Keine seit Aktivierung erzeugte Form → bisherigen Pfad fortsetzen.
- **R1 (Paar):** Genau zwei Inputs, exakt [U-Form, V-Form] in dieser Reihenfolge, unterschiedliche Outpoints. Ein isolierter U-Spend, ein isolierter V-Spend, umgekehrte oder zusätzliche Inputs → ungültig.
- **R2 (Herkunft):** Beide Coins bestätigt, Herkunft ab Aktivierung; Höhen aus der echten Coin-Sicht.
- **R3 (Format):** version 2; leere scriptSigs; beide Sequenzen 0xfffffffd; Witness-U = [P, Sⱼ, m Geschwister, sig64] (exakte Längen, Prüfung vor Allokation); Witness-V = leer; kein Annex.
- **R4 (Finalität):** 0 < nLockTime < 500.000.000; Kandidatenhöhe H > nLockTime.
- **R5 (Endpunkt):** D = nLockTime − k; D > h_U; (D − h_U) mod w = 0; j = (D − h_U)/w; 1 ≤ j ≤ 2^m. **Eindeutigkeit:** Aus C.nLockTime folgt D, aus D, h_U und w folgt genau ein j (【Math】).
- **R6 (Höhenregel):** h_U < h_V ≤ D. (Ausschluss von Gleichzeitigerzeugung und von zu späten Belegen; 【Math】 Kern der Zeitregel.)
- **R7 (Lock-Bindung):** Rekonstruktion des Blatts und des geordneten Pfads mit Index j−1; Vergleiche der resultierenden R mit dem realen U-Programm. Keine Skriptalternative darf die Paarprüfung umgehen.
- **R8 (Effektbindung):** E aus den echten Daten (incl. value(U), value(V), beiden Eingangswerten, version, nLockTime, Sequenzen, vollständigem Outputvektor); Q = H_receipt(B ‖ R ‖ j ‖ Sⱼ ‖ E) Vergleich mit dem realen V-Programm.
- **R9 (Signatur):** Gültige BIP-340-Signatur zu P über die BIP-341-DEFAULT-Nachricht von Input 0 (ext_flag 0, kein Annex) über die **beiden realen Prevouts**. Notwendig für jede Ausgabe; bei einem neuen Witness-Typ ist die Anwendung dieser Nachricht ausdrücklich zu definieren.

**Arithmetik-Hygiene (【Vorschlag】):** Vor jeder Subtraktion Wertebereich prüfen; in breiter Arithmetik rechnen; w > 0 und die Obergrenze von m bereits bei Profildefinition erzwingen.

### 10.3 Verortung im Validierungspfad (【Vorschlag】, entsprechend IMPLEMENTATION_FEASIBILITY.md)

1. **Blockpfad:** nach erfolgreicher Inputauflösung in ConnectBlock, **vor** UpdateCoins; gemeinsame Prüfung mit CCoinsViewCache und Kandidatenhöhe.
2. **Nicht im Script-Cache:** CheckInputScripts cached nach WTXID + Flags — die Coin-Höhen fehlen dort; ein identisches A kann nach Reorg eine andere Höhe haben. Die Höhen- und Paarformprüfung muss **vor** einer möglichen positiven Cache-Rückgabe liegen; im ersten Prototyp getrennte, nicht gecachte Paarprüfung; später nur nachweislich höhenunabhängige Ergebnisse cachen.
3. **Mempoolpfad:** eigene Coins-Sicht; unbebestätigte V ablehnen; Prüfung auf die **nächste** Blockhöhe beziehen; Derselbe Block darf kein frisches V für C bereitstellen.
4. **Reorg-Revalidierung:** Nach Disconnect/Reconnect müssen bereits aufgenommene C mit geändertem h_U oder h_V erneut geprüft werden (MaybeUpdateMempoolForReorg; removeForReorg); der neue Zusammenhang ist über die bestehende Finalitäts-/relative-Lock-Filterung hinaus abzubilden.
5. **IBD/Snapshot/assumevalid:** Die Kontextprüfung darf nicht unbeabsichtigt von fScriptChecks abhängen; für Isolation Versuche alle Paarprüfungen auch bei sonst übersprungenen Scriptprüfungen ausführen; Snapshot-Authentizität zum behaupteten Zweig separat spezifizieren.

### 10.4 Sicherheitseigenschaften, abgeleitet aus R1–R9 (【Bedingt】 unter A1–A5)

- **Verbindliche ursprüngliche Autorisierungsberechtigung:** R7 + R0; Ersetzen von R erfordert U-Verbrauch (UTXO-Syntax) oder Hashbruch.
- **Bindung einer Autorisierung an eine konkrete Zahlung:** R8 bindet den vollständigen Zahlungseffekt; R9 bindet die tatsächlichen Inputs; Abweichungen in Empfänger, Betrag, Rückgeld, Locktime, Sequenz → Q-/Signaturfehler (【Math】 im Modell geprüft, 27 Erwartungen).
- **Erlöschen vor Offenlegung:** R5/R6 + Finalität (§3.1).
- **Unabhängigkeit zukünftiger Berechtigungen:** getrennte Blätter; ein offengelegtes Sⱼ legt kein anderes Sₗ offen (A2, Hash-Verbergung).
- **Eindeutige deterministische Validierung:** R1–R9 sind Funktionen von (UTXO-Zustand, C, Kandidatenhöhe, Aktivierung) — keine externen Daten (A5).
- **Konsistenz bei Reorganisationen:** Höhen werden live aus der Coin-Sicht gelesen; identische Transaktionsbytes können vor und nach Höhenverschiebung **anders** gelten (im Modell getestet: identische Bytes mit V-Höhe 109 bestehen, mit 110 scheitern) — der Node darf keinen alten positiven Cache-Treffer ungeprüft übernehmen.
- **Langfristige Verfügbarkeit:** nur bedingt — V muss als regulärer UTXO leben; strandete Belege möglich (§11, §16).
- **Pruning-Kompatibilität:** nur UTXO-Zugriffe; keine historischen Blockkörper (§13).

---

## 11. Finanzierung und Gebühren

### 11.1 Getroffene Entscheidung (Eintrag 26)

【Vorschlag/Entscheidung】 U und der Gebührenvorrat F entstehen **im selben Funding**. F ist ein natives P2WSH mit einem frischen, von den temporären Zahlungsgeheimnissen unabhängigen Zufallswert t und einer gewöhnlichen Signatur (§6.8). A verbraucht F und erzeugt einen einzigen Beleg V. value(F) = fee(A) + value(V). Dieser Aufbau benötigt **keine eigene Transaktion** zur Bereitstellung von F und bietet vor der Veröffentlichung von A einen zusätzlichen Schutz des Vorrats (verborgenes t).

**Explizit nicht geleistet:** Eine Zusage dauerhafter Verfügbarkeit bei vollständig gebrochenen klassischen Schlüsseln folgt daraus **nicht** (offenes Problem I8).

### 11.2 Schutzverlauf des Vorrats F (timeline)

| Phase | Schutz von F | Risiko |
|---|---|---|
| Ruhe (vor erster Verwendung) | t verborgen (Hashlock) + klassische Signatur | Angreifer mit Signaturbruch kann F **vor** Belegerstellung ausgeben (Verfügbarkeitsverlust von A; U bleibt unberührt — Trennung Hauptguthaben/Verfügbarkeit, Auftrag §7A) |
| A im Mempool | t wird mit dem Witness öffentlich | Rennen: ein Inhaber der (gebrochenen) Signierfähigkeit könnte eine andere F-Ausgabe erfüllen; schon eine einmalige konkurrierende Bestätigung kann den einzigen Vorrat verbrauchen |
| A bestätigt | F verbraucht | Moot; V lebt als Beleg |

Die Wallet braucht **rechtzeitige Aufnahme** eines passenden A und muss Herkunft und Höhe von V selbst prüfen. Mehrere Vorräte erhöhen die Zahl möglicher Versuche und die Kosten.

### 11.3 Gebührenrechnung

- fee(A) wird aus F bezahlt; value(V) ist der Reserve-Rest.
- fee(C) = value(U) + value(V) − Σ Outputs(C) — C soll erst nach A und Fristschluss erscheinen; eine gemeinsame Aufnahme von A und C beseitigt die nötige Zeittrennung.
- A kann vor Bestätigung mit gleichem Q und gleichem V-Wert **anders finanziert** werden (Re-Funding) — der Fixpunkt ist E/Q, nicht die Inputquelle von A.
- Die feste Form von C erlaubt **keine** nachträgliche Änderung des Rückgelds. Ein vorher exakt festgelegter Korridor (nur fester Rückgeldoutput, f_min ≤ f ≤ f_max) wäre möglich, liefe aber Gefahr, dass Eve immer f_max wählt; selbst bezahlter Kind-Spend setzt einen geeigneten eigenen Folgeoutput voraus (beides **nicht** Bestandteil des geprüften Profils).
- Eine BIP-125-RBF-Policy erteilt keine neue Zahlungsberechtigung.

### 11.4 Verworfene und geprüfte Alternativen (【Fakt】 aus FUNDING_MODEL.md)

| Alternative | Befund |
|---|---|
| Vorab vollständig festgelegtes A (Covenant) | Würde genau einen späteren Übergang erzwingen können; bei frei wählbarem Q zum Funding-Zeitpunkt nicht in einem einzigen festen A enthalten; vorab geleistete klassische Signatur erzwingt keinen exklusiven Übergang |
| A aus U selbst | Benötigt eine neue Zustandsübergangsregel (Wert, Schlüssel, Nachfolger binden); kopierbarer Trigger kann falsche Festlegung + Gebührenverbrauch verursachen (frühere Untersuchung 10_Nachfolger_Pruefung.md) |
| Bereits anderweitig geschützter Coin bezahlt A | Verschiebt die Voraussetzung auf dessen eigene rechtzeitige Freigabe; ein früherer eigener ohnehin geplanter Spend kann einen V-Output mittragen (Einzelfall) |
| Keine Gebühr / Miner / Spätgebühr aus C | Reguläre Nicht-Coinbase-Tx braucht vorhandenen Input; keine eigenständige Verfügbarkeitsgarantie |

### 11.5 Abgebrochene Autorisierungen und Recovery-Kosten

- Ein bestätigtes A ohne ausführbares C hinterlässt einen **dauerhaft blockierten UTXO** (V strandet), sofern kein gültiger Paar-Spend folgt. Ein ungeschützter Rückzahlungspfad würde die Verfügbarkeit des gültigen V gefährden — das Grundprofil enthält daher **keinen** V-Refund-Pfad.
- Fehlgeschlagene Versuche können F/V dauerhaft binden; fremde Zensur kann jeden Ablauf verzögern (bounded Resilience Ziel, keine Garantie).
- Für freie Wahl ohne öffentliche Vorwegnahme bleibt die Finanzierung ein **offenes Forschungsziel** (I8).

---

## 12. Wallet-Verhalten und Wiederherstellung

### 12.1 Zustandsautomat (【Vorschlag】, entsprechend IMPLEMENTATION_PLAN.md §5)

    vorbereitet → Q herausgegeben → V bestätigt → Frist stabil →
    Öffnung protokolliert → C herausgegeben → C bestätigt

- **Einfrieren:** Nach Festlegung von E sind Empfänger, Werte, Reihenfolge, Sequenzen und Locktime eingefroren; nLockTime wird gegen automatische Änderungen geschützt (Warnung: DiscourageFeeSniping und Wallet-Automatik würden sonst Berechtigung und E verändern — 【Fakt】 wallet/spend.cpp v32.1).
- **Monotone Freigabestatus:** Ein Disconnect kann den Kettenstatus zurücksetzen, **nie** den Status einer möglichen Offenlegung.
- **Kein frühes Sⱼ via PSBT:** Beim Vorbereiten der gewöhnlichen Signatur darf kein unnötiger Teilnehmer vorab S erhalten; externe Signierer für den Versuch entbehrlich.
- **Nutzerkommunikation:** Zahlung, Gesamtgebühr, eingeplanten Endpunkt, letzte verbleibende Frist und die Folgen einer weiteren echten Freigabe werden angezeigt.
- **Ziel-Disziplin:** Eine Wallet mit striktem Ziel hinterlegt pro freigegebenem Schlüssel nur **einen** Effekt und berücksichtigt auch an andere Stellen versandte, noch kopierbare Q.

### 12.2 Backup-Inhalt (erweitert gegenüber reinem Seed, 【Vorschlag】)

Pro U müssen verfügbar sein: klassische Schlüsseldaten; gesicherte unabhängige Geheimquelle bzw. Blätter; Parameter (m, w, k, Tags, Netzkennung); derivierter Pfad; tatsächlicher Funding-Outpoint u; **ursprünglicher Zahlungstext** (E-Eingaben); v; V-Wert; Belegidentität; Freigabestatus. **Der reine Seed reicht nicht.**

### 12.3 Wiederherstellungsgrenzen (【Fakt】 aus SECURITY_ANALYSIS.md)

- Bei mehreren Geräten sind koordinierte Zustände nötig; eine alte Sicherung darf nicht als Nachweis eines bislang geheimen Blatts gelten.
- Ein Scan der aktiven Kette übersieht private Vorabübermittlungen und verworfene Zweige.
- Bei unklarer Historie ist eine sichere freie Neubestimmung **nicht garantiert**.
- Ein bekanntes vollständiges C kann bei wieder verfügbaren Coins erneut geprüft werden (keine historischen A-Blockkörper nötig, solange die Coins existieren).
- **Nicht reparierbar im Grundprofil:** Verlust aller Geheimdaten; verstrichener letzter Endpunkt ohne hinterlegten gültigen Auftrag.
- Öffnung des einen temporären Geheimnisses je Ausgabe macht dessen Lock dauerhaft für Q-Neubildung transparent — die Wiederherstellung braucht mehr als den Seed, insbesondere den Zahlungstext und die Kenntnis bereits herausgegebener Freigaben.

---

## 13. Kompatibilität mit Bitcoin Core

### 13.1 Unverändert (【Fakt】, entsprechend IMPLEMENTATION_FEASIBILITY.md)

- Transaktions- und Blockformat, P2P-Nachrichten, Witness-Framing, TXID/WTXID, SegWit-Commitment (BIP 141/144).
- UTXO- und Undo-Struktur: Coin hält CTxOut + nHeight; CCoinsViewCache::AccessCoin löst die beiden echten Outpoints auf; UpdateCoins verbraucht sie wie gewöhnlich. **Keine neuen Coin-Felder, kein globales Register** für das Endpunktprofil.
- CheckTransaction, CheckTxInputs, IsFinalTx, SequenceLocks bleiben wirksam.
- Kryptografie-Bausteine: SHA-256, TaggedHash, BIP-340-Prüfung, BIP-341-Nachrichtenschema (DEFAULT, Input 0, ext_flag 0, kein Annex).
- Relay-Nachrichten, Gebührenberechnung, Bech32m-Grundformat, PSBT-Container (BIP 174/350) — Erkennung der beiden Programmtypen ist Ergänzung, kein Bruch.

### 13.2 Aktivierung als Soft Fork (【Bedingt】)

Eine koordinierte, bislang **freie** native Witness-Version mit zwei disjunkten Formen erscheint als Soft Fork möglich (IMPLEMENTATION_FEASIBILITY „Script und Aktivierung"; Einstiegspunkte: CScript::IsWitnessProgram, GetBlockScriptFlags, VerifyWitnessProgram — 【Fakt】 v32.1-Punkte). Nur die exakt definierten nativen Formen erhalten die neue Bedeutung. Deployment-Mechanismus (zeitbasiert vs. PoQC-Trigger) und Versionsvergabe sind 【offen】.

**Herkunftsproblem (offen, §16):** Vor Aktivierung erzeugte, gleich aussehende Programme erhalten keinen Schutzanspruch und dürfen keine Rolle als U oder V eines geschützten Paars übernehmen; die Unterscheidung ist ggf. anhand der jeweiligen Coin-Höhe vorzunehmen.

### 13.3 Pruning, IBD, Snapshot

- A erzeugt ein reguläres UTXO V. Der validierende Node erhält bei C die Geheimnisöffnung und den Policy-Pfad; er braucht **weder** den Körper des Blocks von A **noch** einen TX-Index oder einen historischen TXID-Pfad.
- Ein pruneender Node muss wie bisher die zur UTXO-Verarbeitung erforderlichen Daten vor der Löschung verarbeitet haben.
- Bei tiefem Reorg können fehlende alte Blöcke oder Undo-Daten einen Wiederaufbau erfordern — **keine Garantie für beliebige Reorganisationstiefen**.
- Schnellstart/Snapshot: bereits serialisierte Coin-Felder reichen für das Prädikat; der Snapshot muss authentisch zum behaupteten Zweig gehören; Hintergrund-IBD muss aktivierte Regeln reproduzierbar halten.

### 13.4 Regressionsfläche

- Unbeteiligte Transaktionen behalten ihre bisherigen Ergebnisse (R0-Trigger strikt).
- Bei einer einzigen Prüfung für beide Rollen muss die Verknüpfung ihrer tatsächlichen Ausführung ausdrücklich durchgesetzt sein.
- Ein lokaler Test von VerifyScript **ohne** Höhenkontext darf kein vollständiges positives Konsensurteil suggerieren.
- Parallelität: identische Fehlentscheidungen und Lebensdauer der Kontextdaten prüfen; keine erneute lineare Überprüfung aller Inputs pro Input.

---

## 14. Notwendige Protokolländerungen

### 14.1 Trennlinie (【Fakt】 aus BITCOIN_NATIVE_MECHANISMS.md, Abschnitt „Trennlinie")

**Unmittelbar vorhanden:** Transaktions- und Blockformat, Witness-Framing, Coin-Höhen, Hashfunktionen, Signaturmathematik, allgemeine Finalität, UTXO-Übergang, Undo.

**Begrenzt erweiterbar:** Script-Erkennung, Vorberechnung der Signaturnachricht, Mempool-Zulassung, Reorg-Revalidierung, Wallet-Sicherung.

**Neu als Konsenssemantik (unvermeidbar):** die untrennbare Paarprüfung; der Nachweis der ursprünglichen Berechtigung; die Bindung der realen Beleg-Höhe an deren Endpunkt; der Vergleich des Beleg-Commitments mit dem tatsächlichen Effekt. **Ein zusätzlicher universeller Script-Opcode ist entbehrlich.**

### 14.2 Konkrete Core-Berührungspunkte (Tag v32.1; projektseitig gegen die Quelle geprüft)

| Bereich | Punkt | Art |
|---|---|---|
| `src/coins.h` | Coin::out, Coin::nHeight, AccessCoin | Weiterverwendung |
| `src/consensus/tx_verify.cpp` | CheckTxInputs, IsFinalTx, SequenceLocks | Weiterverwendung + Höhenkontext |
| `src/validation.cpp` | ConnectBlock (Paarprüfung vor UpdateCoins), UpdateCoins, MaybeUpdateMempoolForReorg, removeForReorg, DisconnectBlock, PopulateAndValidateSnapshot | Ergänzung |
| `src/script/interpreter.cpp` | VerifyWitnessProgram (neue Formen), PrecomputedTransactionData::Init (erkennt neuen Typ **nicht** automatisch — gezielte BIP-341-Vorbereitung, z. B. force-Parameter), SignatureHashSchnorr | Ergänzung |
| `src/script/script.h` | LOCKTIME_THRESHOLD | Weiterverwendung |
| `src/policy/policy.cpp`, `src/script/solver.cpp` | Standardness für die zwei Formen | Ergänzung |
| `src/wallet/spend.cpp` | Locktime-Einfrieren, Zustandsautomat, Backup | Ergänzung |
| `src/consensus/consensus.h` | Blockgewichtslimit 4.000.000 WU | Messbasis |

### 14.3 Was bewusst **nicht** erforderlich ist

Kein neuer Opcode; keine Covenants (CTV BIP 119 / CSFS BIP 348 / TEMPLATEHASH BIP 446/448 / OP_CAT); keine neue Signatur (Lamport/W-OTS+/PQ); kein Commitment-Store/KV-Store; kein TX-Index; kein externer Oracle; keine Hard Fork.

### 14.4 Prototyp-Status (【Fakt】 Eintrag 27, 12.12.2026)

`Prototype/temporal_pair.h` + `core-32.1.patch`: Regtest-Experiment mit Rollen-Erkennung (34B/35B-Formen), Paarprüfung, Höhenregeln, Endpunkt-Rekonstruktion, Merkle-/Lock-/Effektprüfung, BIP-340-Prüfung über Core-TaggedHash und vollständige BIP-341-Vorberechnung (XOnlyPubKey::VerifySchnorr).Kompiliert und verlinkt gegen bitcoind 32.1 (AppleClang, Ninja, gepinnte Boost-Archiv); auf ChainType::REGTEST begrenzt; Mempool- und Reorg-Pfade eingebunden. **Der Build allein belegt noch keine Validierung:** nächste Schritte sind vollständige Regtest-Blöcke, Reorg- und Pruning-Tests (RESEARCH_STATE Eintrag 27).

---

## 15. Voraussichtlicher On-Chain-Datenbedarf

### 15.1 Rechenmodell (【Fakt】 Rechnung, reproduziert in diesem Lauf)

Annahmen: A hat einen eigenen klassischen Input mit 64-Byte-Signatur und nur den 35-Byte-Script-Output V; C verwendet zwei Inputs und ein oder zwei Outputs mit 34-Byte-Scripts; alle Zähler und Itemlängen < 253; Gewicht pro Transaktion auf vBytes aufgerundet; der Pfad ist im Witness enthalten.

    WU(A) = 4·(10+41+44) + 2+1+65 = 448
    WU(C) = 4·(10+82+43·nOutputs) + 2+1+33·(2+m)+65+1
    vB(A+C) = ceil(WU(A)/4) + ceil(WU(C)/4)

### 15.2 Tabelle (identisch mit Auftrag §6 und IMPLEMENTATION_FEASIBILITY.md)

| Berechtigungen N | m | A | C (1 Ziel) | C (Ziel+Rückgeld) | **A+C (1 Ziel)** | **A+C (mit Rückgeld)** |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 112 | 169 | 212 | **281 vB** | **324 vB** |
| 4 | 2 | 112 | 186 | 229 | **298 vB** | **341 vB** |
| 1.024 | 10 | 112 | 252 | 295 | **364 vB** | **407 vB** |
| 65.536 | 16 | 112 | 301 | 344 | **413 vB** | **456 vB** |

Nachgerechnet im QWEN4-Lauf (12.12.2026): übereinstimmend. Keine Messung am Bitcoin-Netz; Werte setzen vorhandene Coins und das gerechnete Inputprofil voraus.

### 15.3 Zuschläge und Langfristbilanz

- **Gesondertes Funding** (rein rechnerisch, ein 64-Byte-Witness-Input + ein U-Ausgang): **+111 vB** → bei N=4: 409 bzw. 452 vB, unter der gesonderten Annahme eines vorhandenen Gebühren-Coins.
- **Wechselgeldausgaben von A, alternative Finanzierung, Fehlversuche, Erneuerungen, zusätzliche Gebührenaktionen** erhöhen die Werte.
- **V als regulärer UTXO** belegt dauerhaft UTXO-Set-Speich bis zum Paar-Spend oder (im Störfall) unbegrenzt — kein Blockindex, aber realer Chainstate-Anteil.
- **Reichweite:** Mit w=10 bieten vier Endpunkte nur 40 Blöcke für neue Eintragungen; 65.536 Endpunkte im Abstand 144 ergeben 9.437.184 Blöcke (≈ 180 Jahre bei 10-Minuten-Blöcken). Der Höhenmodus und die letzte zulässige Höhe müssen beim Empfang geprüft werden (31-Bit-Feld, 0..2³¹−1).
- **Witness-Wachstum:** 33·(2+m) Bytes Pfad + 66 Byte Signatur; ein festes Maximalprofil, frühe Längenprüfung, explizite Signaturkosten und ein Blockbudget müssen **vor Aktivierung** gemessen und festgelegt werden (4.000.000 WU-Grenze; aus einem endlichen Pfad folgt noch keine ausreichende CPU-Grenze).

### 15.4 Ziel „unter 300 vB" (Auftrag §6)

【Ehrliche Bilanz】 Im geprüften Profil liegt nur **N=1 ohne Wechselgeld (281 vB)** unter 300 vB. Die vier Standardwerte (N=4) liegen bei 298 vB (ohne Rückgeld) bzw. 341 vB (mit Rückgeld). „Die vier Werte reichen nicht als Grundlage für eine allgemeine Zusage unter 300 vB." Reduktionskandidaten aus der Vorläuferarbeit (direkter Nachfolger 264/307 vB; Sonderfall Q direkt im Folgescript 256/299 vB — erfordert abweichenden Konsenszustand und behält Störfallrisiken) sind **keine bestätigten Lösungen** (§16).

---

## 16. Offene Sicherheits- und Implementierungsfragen

### 16.1 Kryptografie (offen)

1. **Keine publizierte konkrete Reduktion** für die Zielwertbindung nach Offenlegung (adaptiv Vorarbeit, zweite Öffnungen echter Belege, korrelierte Eingaben, viele UTXOs, Quantenabfragen). Nur die qualitative Inklusionsschranke (§4.4) liegt vor.
2. **Hashwahl:** Tagged-SHA-256 (aktuelles Profil) vs. HMAC (Höhenmodell-Vorläufer); finale Domänen und Tags.
3. **Ableitung vieler Blätter** aus einer Quelle: PRF-Eignung, Backup-Grenzen, Masterverlust.
4. **Quantitative Parameterschätzung** für w, k, m (Laufzeit vs. Zielwertmenge früher möglich Treffer vs. Blockkosten).

### 16.2 Präfix, Reorg, Verfügbarkeit (offen/bedingt)

Reorg-Fälle (【Fakt】 aus SECURITY_ANALYSIS.md, Beispiel U@99, V@105, D₁=109, k=6):

| Ereignis | Folge |
|---|---|
| Reorg ersetzt nach Offenlegung nur Blöcke ab 110 | Keine neue S₁-Einschreibung; Zahlung nach erneuter Reife wiederholbar |
| Block 105 bleibt, aber 109 wird nach Offenlegung ersetzt | Ein anderer rechtzeitiger Beleg könnte auf dem neuen Zweig hinzukommen — **selbst wenn A in 105 besteht**; keine endliche Tiefe genügt im Modell |
| V vor Offenlegung auf Höhe 110 verschoben | S₁-Beleg unbrauchbar; Freigabe verweigert |
| U selbst in anderer Höhe erneut aufgenommen | Relative Zuordnung verschiebt sich; vor Freigabe neu prüfen |
| Identischer Witness gegen anders hohe Coins nach Reorg | Ergebnis kann sich ändern; kein ungeprüfter Cache-Treffer |

5. **Mehrere echte Aufträge** unter demselben Geheimnis → konkurrierende Zahlungen; kein Widerruf, keine garantierte Auswahl der letzten Absicht.
6. **Zensur/Gebührenrennen** gegen A oder C: bounded Resilience Ziel; Schadensgrenze nötig; keine kryptografische Cable.
7. **Gestrandedte Belege** (V ohne mögliches C) als dauerhafte UTXO-Last.

### 16.3 Konsens- und Core-Integration (offen)

8. **Herkunftsregel R0:** Unterscheidung aktivierungsbedingter vs. former Alt-Formen (Coin-Höhe?) — exakte Definition fehlt.
9. **assumevalid/Snapshot-Interaktion** der Paarprüfung; keine unbeabsichtigte Abhängigkeit von fScriptChecks.
10. **Script-Cache-Trennung:** erst nachweislich höhenunabhängige Ergebnisse cachen.
11. **Blockbudget/CPU-Grenze** für maximales m erst nach Messung festlegen.
12. **Aktivierungsstrategie** und Deployment (BIP9-artig vs. PoQC-Trigger; Missbrauchsvektor „provozierter ungünstiger Zeitpunkt").
13. **Regtest-Nachweis ausstehend:** vollständige Blöcke, identische Urteile Vollnode vs. Pruned-Node, Reorg-Szenarien (zwei Zweige mit derselben A-TXID und denselben C-Bytes, aber V auf 109/110), Disconnect/Reconnect, Reindex, IBD ohne assumevalid.

### 16.4 Betrieb und Bewertung (offen)

14. **Finanzierung I8:** durchgängig geschützte, aus U selbst finanzierte A-Transaktion ohne fremde Vorwegnahme — ungelöst.
15. **Wiederherstellung** über das Grundprofil hinaus (mehrgeräte, unklare Historie).
16. **Unabhängige kryptografische Prüfung** des Profils (Voraussetzungen A2/A3 sind die tragenden unbesiebelten Annahmen).
17. **Positionierung** gg. BIP 360/361 (Ergänzung vs. Konkurrenz) und Differenzierung zum Covenant-Strang (QVault) sowie zum Nagaev-Verwandten.
18. **Substitutionsbindung einer bestimmten A-Instanz** (over §6.5 Zirkelfreiheit) — falls erforderlich, dann mit Zusatzbindung.

---

## 17. Abschließende Bewertung

### 17.1 Erfüllung der Auftragsprioritäten (§8)

| # | Priorität | Status in diesem Entwurf |
|---|---|---|
| 1 | Sicherheit | Bedingt erreicht: keine bekannten Angriffe im Modell (27/27 synthetisch); A2/A3 sind unbesiegelt; keine Reduktion |
| 2 | Beide Fundamentalprinzipien | Konstruktionsbedingt formuliert (§3); Prinzip I über Dⱼ < Offenlegungshöhe; Prinzip II über U-Programm + Coin-Höhen + Signatur |
| 3 | Vorhandene Bitcoin-Mechanismen | Ausschließlich genutzt: UTXO/Chainstate-Höhen, nLockTime-Finalität, SHA-256/TaggedHash, Merkle, BIP-340/341, Einmalverbrauch |
| 4 | Minimaler Eingriff | Kein neuer Opcode, keine Covenant, keine Hard Fork; eine neue Witness-Version + Konsensprädikat-Integration; Soft-Fork-kompatibel in Aussicht (Bedingt) |
| 5 | Einfache Architektur | 5 Objekttypen, 3 Tx-Rollen, ein Zeitschema; keine Zusatzdatenbank |
| 6 | Geringer On-Chain-Datenbedarf | 281–456 vB (A+C); V = ein regulärer Mini-UTXO; kein historischer Index |
| 7 | Praktikabilität | Pruned-Node-kompatibel; Wallet-Aufwand dokumentiert (§12); Aktivierung offen |

### 17.2 Evidenzbilanz (Pflichttrennung)

- **Mathematisch nachvollziehbar:** Endpunktarithmetik (Dⱼ-Schedule, Eindeutigkeit von j), Fallzerlegung nach Beleg-Höhe, Zirkelfreiheits-Konstrukt, Größenformeln (in diesem Lauf nachgerechnet).
- **Synthetisch geprüft:** temporal_model.py — 27/27 Erwartungen, **reproduziert am 12.12.2026** (inkl. bewusst zugelassener Gegenfälle: zweite echte Wahl, ersetzter Block 109).
- **Kryptografisch bedingt:** Der Umleitungsschutz gilt nur unter A1–A5 (§4); die entscheidenden Annahmen sind Vertraulichkeit je Index und Zielwertbindung nach Reveal.
- **Praktisch offen:** reale Core-Netzwerkvalidierung (Prototyp kompiliert, keine Blöcke eingereicht), quantitative Krypto, Finanzierung über den gesamten Zyklus, Aktivierung.

### 17.3 Urteil

Das Referenzmodell ist als **vollständig spezifizierte, vorläufige Protokollspezifikation** überführt: Alle Bausteine, Konsensbedingungen und Betriebsregeln sind normativ formuliert, die Annahmen sind explizit, die Grenzen sind benannt. Es erfüllt das Leitmotiv „Let Bitcoin defend Bitcoin" im strikten Sinn — keine neue Signatur, kein Oracle, kein fremder Dienst.

【Entsprechend CONCLUSIONS.md, fortgeschrieben】 Das Verfahren **rechtfertigt eine separate Prüfung als Forschungsprototyp**. Für einen produktiven Einsatz fehlen insbesondere: eine tragfähige Antwort auf I8 (Gebührenmittel bei vollständig kompromittierten klassischen Schlüsseln), ein abgesicherter Wiederherstellungsweg, unabhängige Nachweise für Kryptografie (A2/A3) und Konsensintegration (Regtest-Blöcke, Pruning, Reorg), belastbare Parameter für Laufzeit und Blockkosten sowie eine Aktivierungsentscheidung. **Es wird keine Sicherheitsbehauptung über die Abwesenheit bekannter Angriffe im Modell hinaus getroffen.**

### 17.4 Empfohlene nächste Schritte (Reihenfolge)

1. Regtest-Nachweis des kompilierten Prädikats: vollständige Serialisierungsvektoren,synthetische Blöcke, Reorg-/Pruning-Tests (Eintrag 27 „Nächster Schritt").
2. Unabhängige kryptografische Bewertung von A2/A3 (Zielwertbindung, adaptive Vorarbeit).
3. Parameterstudie (m, w, k) inkl. Blockbudget-Messung.
4. Finanzierungsmodell I8 systematisch weiterverfolgen (A aus U selbst mit Zustandsregel ist der dokumentierte Kandidat).
5. Erst danach: öffentliche BIP-Formatierung und Aktivierungsdesign.

---

*Ende des Entwurfs QWEN4_PROTOCOL_DRAFT_V0.1.Der Arbeitsdurchlauf endet hier gemäß Auftrag §11. Fortschrittsdokument: `QWEN4_RESEARCH_STATE.md` (interne Quelle).*
