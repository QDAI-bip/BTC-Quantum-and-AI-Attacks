TECHNISCHE ÜBERGABE  /  05.–10. DEZEMBER 2026

# BIP Q-Day

## Kumulative Forschungsakte

Automatisierte Sicherheitsforschung, Variantenentwicklung und Ressourcenoptimierung

Stand: 10. Dezember 2026 · Fassung 1.0 der Konsolidierung

Adressat: unabhängiger KI-Forschungsagent / Bitcoin-Core-Entwickler / Kryptograf / Red Team

### Verbindliche Forschungsprioritäten

1. Sicherheit auch bei vollständigem Bruch von secp256k1.

2. Minimaler physischer On-Chain-Datenbedarf und Ressourcenverbrauch; gesamter Ausgabevorgang < 300 vB als Forschungsziel.

3. Möglichst geringe Änderungen am Bitcoin-Protokoll.

4. Praktikabilität, Verfügbarkeit, Gebührenflexibilität und Recovery.

### Kernaussage

Der eingefrorene Referenzentwurf HRK-OTS-W verbindet 2-aus-3 verdeckte Referenzfaktoren, vorab gebundene Geheimnisse, zwei historische Einschreibungen in getrennten Blöcken eines festen Fensters und Reveal erst nach dessen Schließung. Er ist ein Forschungsentwurf, kein angenommener BIP, kein implementiertes oder bewiesenes Sicherheitsverfahren. Frühere Referenz-UTXO-Modelle und spätere Optimierungen sind getrennte Vergleichsvarianten.

### Evidenzkennzeichnung

| Kennzeichen | Bedeutung |
| --- | --- |
| D | Dokumentiert: Originalunterlage oder zugänglicher Bericht. Keine automatische Bestätigung der darin behaupteten Sicherheit. |
| A | Analytische Herleitung bzw. Gegenbeispiel, bedingt auf explizite Annahmen. |
| R | Rechnerisch nachvollziehbar für die genannten Annahmen; keine Messung. |
| H | Hypothese, nicht umgesetzte Architektur oder nicht validierte Schätzung. |
| L | Literaturbefund aus früherem Bericht; nicht notwendig in dieser Konsolidierung erneut verifiziert. |
| G | Dokumentationslücke; keine fehlenden Inhalte ergänzen oder erfinden. |

### Leseweg

Kap. 01–02: Provenienz und Chronologie · Kap. 03–04: eingefrorene Spezifikation · Kap. 05–09: Varianten und Iterationen · Kap. 10–13: Red Team und Konsens · Kap. 14–16: Ressourcen und Optimierungen · Kap. 17–20: Literatur und Übergabe. Die Word-Navigation nutzt die Kapitelüberschriften.

Maximum security. Minimum on-chain data. Minimum protocol complexity.

KAPITEL 01

## Quellenlage und Abdeckungsgrenzen

Ziel dieser Akte ist die deduplizierte Erhaltung aller tatsächlich zugänglichen substanziellen Ergebnisse der automatisierten Durchläufe. Die Projektdokumente und ergänzenden Dialoge liefern den notwendigen Referenzkontext; sie werden nicht fälschlich als autonom gewonnene Ergebnisse ausgegeben.

| ID | Material | Zugriff / Qualität |
| --- | --- | --- |
| P1 | BIP-Q-Day_HRK-OTS-W_Modellbeschreibung_2026-12-06(1).pdf, Arbeitsfassung 1.0, 5 Seiten | Vollständiger extrahierter Text gelesen. |
| P2 | BIP-Q-Day_Forschungsdokument_2026-12-06(1).pdf, Fassung 2.0, 11 Seiten | Vollständiger extrahierter Text gelesen, einschließlich D01–D23. |
| A01–08 | Automatisierte Iterationen 001–008, 05.–06.12. | Nur rekonstruierbare Auszüge und Zusammenfassungen; keine vollständige Einzelzuordnung. |
| A09–14 | Iterationen 009–014, 06.12., v0.1.9–0.1.14 | Berichtstexte im Gespräch zugänglich. |
| A15+ | Sicherheitsprüfungen 06.–10.12. | Zugängliche Berichte und Wiederholungs-/Nullbefunde im Gespräch; nicht lückenloser Ausführungslog. |
| A-OPT | Optimierungsberichte 10.12. | 2.432-B-Bilanz und fensterzentrierter Multiproof im Volltext; jüngster Bericht via Aufgabenstatus bestätigt. |
| K | Ergänzende Projektgespräche | Vorratsangriff, Master-Secrets, HRK-Chain und separate SHRINCS-Forschung nur als Kontext bzw. wiedergefundene Zusammenfassungen. |
| M | Aufgaben-Metadaten | Read-only-Abfrage am 10.12.: stündlich, DTSTART 05.12.2026 23:00 (ohne TZ im VEVENT), UNTIL 12.12.2027 21:00 UTC. Letztes Ergebnis: 10.12. 17:58:37 UTC, vollständig; geplant 18:00 UTC. |

Grenzen [G]: Die Statusabfrage liefert hier keinen vollständigen Run-Verlauf; keine gesicherte Gesamtzahl aller Läufe, keine verifizierte Persistenz jedes Berichts. Frühe Ausgaben 001–008 und etwaige weitere nicht angezeigte Resultate bleiben unvollständig. Die berichteten stündlichen Zeitangaben sind Berichtstitel, nicht verifizierte Start-/Endzeiten. Der frühere Hinweis auf zehn nächtliche Iterationen ist kein vollständiger Ausführungsnachweis. Ein separates Master-Prompt-DOCX, Main Paper/Appendix v0.2 und frühe PDF-Fassung v1.5 werden in der Historie erwähnt, liegen hier aber nicht im Volltext vor.

Diese Konsolidierung führt keine neue externe Literaturrecherche oder Regtest-Validierung durch. Links werden aus den dokumentierten Quellen übernommen; keine Behauptung, alle aktuellen Inhalte, Datumsangaben, Patentregister oder Code-Commits seien erneut geprüft worden. Rechenfehler und Unklarheiten werden ausdrücklich markiert.

KAPITEL 02

## Entwicklungslinie und eingefrorener Stand

P2, S. 2–6; A01–A14; Nutzerentscheidungen

| Datum / Referenz | Entwicklung (MEZ laut Projektchronik; keine Prioritätsurkunde) |
| --- | --- |
| 02.12. D01–03 | 22:21:18 Fallback; 22:25:04 keine Diebstahl-/Dauersperre; 22:35:00 A/B/C, bis zu zehn A- und zehn B-Optionen. |
| 03.12. D04–06 | 06:17:09 h(B)>h(A), Merkle-/Nachweis-UTXO; 21:41:00 blockhöhengebundene Geheimnisse, 100 Jahre; 21:48:31 Chronologie, v1.5 erwähnt. |
| 04.12. D07–10 | 08:29:41–08:35 Zeitfenster vorerst zurückgestellt, 100-Jahres-Umzug akzeptabel; 08:40:53 Hybrid; 08:48:16 A→C, Fallback A_F→B_F→C; 08:52:55 umfassende Hashbindung. |
| 05.12. D11 | 07:47:35 Sachstand und Fragen zu Commit, sechs Monaten und Reorgs; Forschungsagent beauftragt. |
| 06.12. D12–15 | 08:40:14 Commit–Delay–Reveal; 08:59:10 Referenz-Wallet/-signatur statt fester UTXO; 09:02:49 Private Key allein genügt nicht; 09:05:05 Kenntnisnachweis ohne Reveal. |
| 06.12. D16–19 | 09:06:28 versteckte Referenzidentität, Redundanz; 09:10:29 historische Einschreibung statt bloßer Signatur; 09:18:46 zeitliches 2-aus-3, OP_RETURN; 09:22:24 Verbergen der Identität. |
| 06.12. D20–23 | 09:23:55 Timestamping durch Dritte; 09:34:24 zwei aus drei; 09:37:04 Blocknachweise A/B; 09:40:58 vorab begrenzte Fenster. Konvergenz HRK-OTS-W. |
| 06.–10.12. | Sicherheitsagent zunächst iterative Varianten, dann eingefrorener Diskussionsstand und Prior-Art-Checks; am 10.12. zusätzlicher dauerhafter Schwerpunkt <300 vB. |

Provenienz: D01–D23 sind interne Referenzen aus P2, keine öffentlichen URLs. Die Angaben sind übernommene Nachrichtenzeiten, nicht unabhängig bestätigt. Frühere D05-Diskussion teilweise auf 02.12. datiert; P2 verwendet den rekonstruierten Zeitstempel 03.12. Die Agentennummerierung V9–V14 ist von der redaktionellen V1–V8-Nummerierung getrennt. V5/V8 in frühen Agentenberichten bezeichnen teils andere Varianten als V5/V8 in P2.

### Entscheidungslage

Verbindlicher Referenzstand ist P1/P2 HRK-OTS-W, nicht V14-E oder die neueren Optimierungen. Nutzerpräferenz: bestätigte On-Chain-Transaktion als zweiter Faktor; langfristig keine Abhängigkeit von klassischer Signatur-Unfälschbarkeit. Ein separat sicherer Fallback und Reduktion der Datenmenge bleiben Forschung, keine stillschweigende Änderung.

KAPITEL 03

## HRK-OTS-W: exakter Referenzentwurf

P1 S. 1–3; P2 S. 7–8 [D]

U (in älteren Berichten P oder C-Outpoint) ist der geschützte UTXO. C bezeichnet hier die endgültige Ausgabetransaktion. A und B sind bestätigte Timestamp-Einschreibungen, nicht notwendigerweise vom Nutzer finanzierte Transaktionen. Drei verschiedene Referenzschlüssel PK_i, i=1,2,3; zwei unabhängige Freigaben, der dritte Slot als Reserve. Die Schlüssel brauchen kein BTC-Guthaben. Die spätere Zieladresse ist beim Setup frei.

### 1. Setup und Policy

W_j = [l_j, u_j] ; i ∈ {1,2,3} ; |s_ij| = 256 Bit

L_ij = H("QDAY/leaf" || policy_id || i || j ||
         l_j || u_j || PK_i || s_ij)

R = Merkle-Wurzel der L_ij (oder getrennte Wurzeln je Slot). Unveränderliche Policy bindet Schwelle 2, Slots, Fenster, Sicherheitsabstand k und zulässiges Beweisformat. H mit Domänentrennung und eindeutiger Feldkodierung. Setup vor Finanzierung: policy_id ist vorab bestimmbar; U-Outpoint erst nach Funding. Nicht den eigenen TXID-Hash in dessen Erstellung einbetten. Geheimnisse je Faktor/Fenster getrennt, Seeds nicht offenlegen.

### 2. Autorisierung und Einschreibung

M = kanonische Zahlungsbeschreibung: Netzwerk, policy_id, geschützter Outpoint, relevante Inputs, sämtliche Outputs/Beträge, Gebührenregeln, Version und Locktime. M enthält keine späteren eigenen Proofs oder Signaturen (Selbstreferenz).

sig_ij = Sign(sk_i, H("QDAY/auth" || M || j || s_ij))

K_ij = H("QDAY/stamp" || i || j || PK_i || s_ij ||
         M || sig_ij)

Zwei unterschiedliche Referenzschlüssel signieren unabhängig. Nur K_ij geht an den Timestamp-Dienst. Ein OTS-Calendar bündelt Commitments per Merkle-Baum und verankert die Wurzel in einer Bitcoin-Transaktion. Der Nachweis verbindet K mit der aggregierten Wurzel, der einschreibenden Transaktion und dem historischen Blockheader. Dienst/Sponsor trägt Gebühren; diese werden nicht eliminiert.

### 3. Reihenfolge und Reveal

l_j ≤ h_A < h_B ≤ u_j

H_tip ≥ u_j + k   (Wallet-Beispielkonvention)

B erst in einem späteren Block desselben Fensters. Optional bindet B den bereits bekannten Blockhash von A in seiner signierten Nachricht. Ein eigener zukünftiger Blockhash ist nicht vorab bekannt. Wallet prüft beide Proofs und die Tiefe des gesamten Fensterendes, nicht nur A und B. C liefert zwei PKs, Geheimnisse, Signaturen, Policy-Merkle-Pfade und historische Beweise; dritte Referenz bleibt ggf. verborgen. Exakte Konsensgrenze für den C-Block und Encoding sind offen. Alte gültige Autorisierung bleibt nach Fensterende für dieselbe Zahlung nutzbar; neue Einschreibung ist ausgeschlossen.

KAPITEL 04

## Referenzentwurf: Validierung und Sicherheitsmodell

P1 S. 3–5; P2 S. 8–10; A15 [D/A]

### Konsensprüfungen (Arbeitslogik, kein ausführbarer Code)

•  Rekonstruiere M aus tatsächlichem C; verifiziere Policy-Root, zulässige verschiedene Slots und Schlüssel, gleiches Fenster, beide Geheimnisse und Bindungen L_ij.

•  Prüfe beide Signaturen und K_ij; verifiziere kanonische Aggregations- und historische Transaktionsbeweise bis zum aktiven Block. Blockhöhe/Blockhash aus aktiver Kette, nicht aus behaupteten Wallet-Daten.

•  Prüfe l_j ≤ h_A < h_B ≤ u_j und Mindesttiefe des Fensters. U muss unspent sein; kein alternativer schwächerer Spend-Pfad.

•  Der Nachweis belegt Existenz spätestens zum Einschreibungsblock, nicht Erzeugungszeit oder Urheberschaft und nicht, dass es das erste gültige Commitment war.

| Höhe (Beispiel) | Ereignis |
| --- | --- |
| 900.010 | Fensterbeginn |
| 900.013 | A bestätigt |
| 900.017 | B bestätigt |
| 900.019 | Fensterende |
| 900.025 | Bei k=6 darf Wallet nach Beispielregel offenlegen |
| 900.026 ff. | Neue Einschreibungen für dieses Fenster nicht mehr gültig |

### Bedrohungsmodell und Invarianten

Angreifer kann bekannte secp256k1-PKs instantan brechen, öffentliche Geheimnisse und Proofs kopieren, konkurrierende Commitments erzeugen, Reihenfolge und Gebühren ausnutzen, zensieren und begrenzte Reorgs durchführen. Keine Annahme eines vollständigen SHA-256-Bruchs; Grover, Multi-Target-, Kollisions-/Second-Preimage- und Bindungsannahmen getrennt bewerten. Vor Reveal besitzen Eigentümer unabhängiges geheimes Wissen; danach ist die Sicherheit konsens-/historienbasiert. Keine zwei dauerhaft unabhängigen kryptografischen Faktoren (R015-01).

Safety: Ohne Kenntnis hinreichender noch nicht offengelegter Geheimnisse oder Verletzung der Hash-/Historienannahmen keine abweichende Auszahlung. Liveness: Bei mindestens zwei verfügbaren Faktoren, Beweisen, späteren Fenstern, ausreichender Aufnahme und Gebühren soll eine Auszahlung möglich bleiben; keine Garantie unter unendlicher Zensur. Konsensdeterminismus: gleiche aktive Kette, gleiche authentifizierte Zustandsdaten, gleiches Ergebnis unabhängig von Pruning/Mempool/Wallet. Gebühreninvariante: keine Reduktion oder Umleitung gebundener Beträge. Alle Fallbacks mindestens gleichwertig.

Bedingtes Sicherheitsargument, kein Beweis: Kenntnis von s_ij und sk_i nach geschlossenem Fenster erlaubt neue K, aber keine neue rechtzeitige Einschreibung. Vorab eingeschriebene K müssen gesondert behandelt werden (Kap. 10). Kettenstabilität und zuverlässige Kettensicht sind wesentliche Annahmen.

KAPITEL 05

## Variantenregister V1–V8 und frühe Agentenläufe

P2 S. 4–6; A01–08 [D/G]

| Variante | Konstruktion und Bewertung |
| --- | --- |
| V1 | A/B/C mit festen Referenz-Outpoints, bis zu 20 Reserve-UTXOs, getrennte Blöcke; eindeutige Einmaligkeit, aber Gebühren/Dust/UTXO-Last und Sabotage. Verbrauch allein kein Eigentümernachweis. |
| V1a | A/B erzeugen Nachweis-UTXOs, die C mitverbraucht; Herkunftsbindung/zusätzliche Regeln nötig. |
| V2 | Zeitfenster oder flexible Geheimnisse; Merkle-Vorrat, 100-Jahres-Horizont, Migration; Ende der Möglichkeiten ohne Recovery kritisch. |
| V3 | Hybrid: eine von zwei festen A1/A2 genügt, dann C; bei Erschöpfung Fallback A_F/B_F aus beliebigen Referenzen, verschiedene Blöcke; Nutzbarkeit der früheren Commitments vor Reveal nicht entscheidbar. |
| V4 | Vorab bestimmte Referenzidentität (konkreter PK, nicht beliebige HD-Wallet). Bei Bedarf beliebige geeignete A; keine feste Referenz, aber Funding/Zensur. |
| V5 | HRK: verborgene 1-aus-3 bzw. 2-aus-3 Schlüssel mit unabhängigen Geheimnissen; A/B als Nachrichtensignaturen, eigene Gebühren-Wallet möglich. |
| V6 | HRK-OTS: Einschreibung durch Dritte; aggregierte Wurzel, spätere Proofs. Kein Nachweis der frühesten Freigabe. |
| V7 | HRK-OTS-W = V2 + V5 + V6 + vollständige Zahlungsbindung D10. Bevorzugter Referenzstand. |
| V8 | Signaturfreier bzw. PQ-ZK-Nebenpfad: einfacher zweiter Hash beweist keine Kenntnis ohne Reveal; Hashkette allein verhindert Kopieren nicht. Nicht Teil des Kernentwurfs. |

### Rekonstruierbare automatisierte Ergebnisse 001–008

001 (v0.1.1): Zeitstaffelung ersetzt keine Authentifizierung; R_A = H(s_A), R_B = H(s_B); unabhängige Geheimnisse, Fallback-Commitments und Reveal-Rennen, Referenzerschöpfung, Reorg/Pruning. Lamport-Größenmodell: 16.384 B PK und 8.192 B Signatur. 002–008: direkte PQ-Signatur als Vergleich, Autorisierungs-UTXO, Einmaligkeit des Referenzverbrauchs, historische Merkle-Proofs/CVE-2017-12842, kanonische Commitment-Felder, geschlossene Fenster. Frühere Berichte nennen V5 (PQ-Notfallpfad) und V8-F (geschlossene Fenster).

h_Ende = h_0 + W ; h_C ≥ h_Ende + k

Formel aus wiedergefundenem Auszug; inklusive/exklusive Fenstergrenze und Off-by-one müssen präzisiert werden. T007-01..03 als synthetische Tests erwähnt, aber Testcode, genaue Fälle/Outputs und vollständige Einzelberichte fehlen [G]. Kein Bitcoin-Core- oder Regtest-Nachweis. Nicht einzelnen unbekannten Iterationen neue Resultate zuordnen.

KAPITEL 06

## Iteration 009: ein geschlossenes Fenster

06.12.2026 · v0.1.9 · R009-01..03 [A/H/R]

V9 ersetzt die zweite Fallback-Transaktion durch ein einziges Commitment in einem vorab festgelegten endgültig geschlossenen Fenster. Falls nach Reveal keine neue Einschreibung möglich ist, ist B_F nicht zwingend für diese konkrete Angriffsklasse erforderlich. Das entfernt nicht automatisch den Mehrwert unabhängiger Faktoren. Alternative: V9 ohne feste Referenz-UTXOs als regulärer Pfad; langsamer als spontaner A1/A2-Pfad.

L_i = H_leaf(i || H(s_i))

K_i = H_commit(P || i || D || s_i)

D = kanonischer Auszahlungsdigest; s_i unabhängiges 256-Bit-Geheimnis. A beliebiger Finanzierungs-UTXO; C enthält Geheimnis, Policy- und historischen Einschlussnachweis. Parameter: Root 32 B, Startblockhöhe 4, Fensterlänge 4, k 4, Baumtiefe 1, Version 1 = 46 B logisch. Nicht die Größe eines serialisierten Outputs.

### Red Team und Entscheidungen

Vorzeitige Übertragung von C kann s_i bereits offenbaren, auch wenn Konsens C zurückweist. Angreifer kann im noch offenen Fenster eine andere Freigabe einschreiben. Wallet, PSBT, Debuglogs, Backups und externe Nodes sind Offenlegungsgrenzen. Keine wiederverwendeten Geheimnisse in späteren Fenstern. Zensur: späteres Fenster; sämtliche Fenster erschöpft: dauerhafter Verlust ohne eigenständigen Notfallpfad. Favorisiert wurde Hybrid mit ursprünglichem schnellen A1/A2 und V9 als Fallback, nicht Beschluss.

### Ressourcen- und Zeitmodelle

N = 2^d ; Proof = 32d B ; Baum = 32(2N−1) B

Laufzeit ≈ N × Tage_pro_Fenster / 365,25 Jahre

d=16: 65.536 Blätter; 512 B Proof; vollständiger Baum 4 MiB minus 32 B; bei 7 Tagen etwa 1.256 Jahre idealisiert. Deterministische Seed-Ableitung spart Speicherung, nicht initiale Root-Berechnung. Blockhöhenlimits nicht enthalten.

E[Wartezeit] ≈ 12 × Tage + k/6 Stunden

Max. ≈ 24 × Tage + k/6 Stunden

Bei gleichverteiltem Anfragezeitpunkt, 10 Minuten je Block, rechtzeitigem A; Zensur/verpasste Fenster erhöhen Zeit. Größenmodell: 32 Geheimnis + 512 Policy-Pfad + 384 historischer Pfad (ca. 4.000 TX) + 200 A + 40 Metadaten = 1.168 B; nur Nachweise, nicht vollständiger Vorgang. SLH-DSA-128s 7.856 B Vergleichssignatur.

### Core-Befund R009-03

AssumeUTXO: CBlockIndex::nTx nicht für alle historischen Blöcke garantiert; m_chain_tx_count im Snapshot ist kein individueller Zähler. Historische Nachweise dürfen nicht vom Synchronisationszustand abhängen. Nachladen, authentifizierte Snapshot-Metadaten, nTx-unabhängiger Beweis, Warten auf Hintergrundvalidierung oder aktueller Zustand als Optionen. Keine ausführbaren Tests.

KAPITEL 07

## Iterationen 010–011: Referenzschutz und Q

06.12.2026 · v0.1.10–0.1.11 · R010-01..03; R011-01..03 [A/H]

### V10-H: zwei getrennte Geheimnisse je Referenz

Dynamisch eröffnete Fenster mit bloßer Mindestwartezeit sind unsicher, wenn spätere Autorisierungen möglich bleiben: verzögertes C lässt den Vorsprung aufholen. First-Commitment ohne Eigentümernachweis erlaubt Blockade. V10-H schützt A1/A2 im Ruhezustand mit unabhängigem Hashlock statt ECC allein.

R_j = H(r_j) ; S_j = H(s_j)

K_j = H_commit(P || A_j || D || s_j)

A offenbart r_j und bindet K_j, C erst nach bestätigtem A s_j. Angreifer kann r_j im Mempool kopieren, A ersetzen und Referenz verbrauchen, aber ohne s_j nicht unmittelbar P umleiten. R010-02: Schutz gegen Cold-Storage-Sabotage, nicht gegen Sabotage bei Verwendung. OTS-Absicherung der Referenz als Alternative; wenn PQ-Signatur für A nötig, Direkt-PQ für P vergleichen (R010-03).

P logisch 72 B Referenz-Outpoints + 64 B Geheimnishashes + 4 B Tiefe + 1 B Version = 141 B. Hashlock bereits Script möglich; historische Prüfung neue Konsensregeln. Gebührenmodell V_P = V_D + F_P; zusätzliche Inputs finanzieren Mehrgebühr ohne Änderung der gebundenen Outputs, keine zusätzlichen Wechselgeldausgaben. Mehrere geschützte Inputs zunächst ausschließen.

### V11-U: separater Autorisierungs-UTXO Q

A verbraucht A_j, erzeugt Q; C verbraucht P und Q. Chainstate enthält Wert, Script und Höhe; dadurch möglicherweise kein historischer Merkle-Pfad/nTx nötig. Aber ein gewöhnlicher Output beweist seine Existenz, nicht seine Herkunft. Angreifer kann Q mit passendem Commitment nach Reveal erzeugen. Herkunft muss konsensauthentifiziert sein. Q logisch 1 Version + 36 P + 36 Referenz + 32 K = 105 B; Höhe aus UTXO-Zustand.

Alternative P→P′: A verbraucht P und Referenz, überführt Vermögen in gebundenen Zwischenzustand; C zahlt aus. Vermeidet separates Q, aber A muss bereits authentifiziert sein, sonst Blockade; sicherer Rückkehrpfad erforderlich. Herkunft über Metadaten wäre zusätzliche Chainstate-Regel. Abgebrochene Q belasten UTXO-Set.

Zusatzspeicher = Anzahl_offener_Q × B_pro_Q

Beispiel 1 Mio. Q × 150 B = 150 MB ≈ 143,05 MiB; 100–300 B/Eintrag rein hypothetisch, kein DB-Benchmark. V11-U verlagert Ressourcen, muss gegen selbsttragenden Beweis verglichen werden. Keine ausführbaren Tests in 010/011.

KAPITEL 08

## Iterationen 012–013: Herkunft und Einrichtung

06.12.2026 · v0.1.12–0.1.13 · R012-01..03, R013-01..03 [A/H]

### V12-C: Herkunft bei Erzeugung konsensseitig erzwingen

Q darf nur entstehen, wenn angegebene Referenz in A tatsächlich verbraucht wird. Pro Referenzverbrauch höchstens ein gültiger Q für den Pfad. Anerkennung erst ab Aktivierungshöhe; sonst können vor Soft Fork erzeugte Fake-Q die Invariante brechen. Coin-Entstehungshöhe könnte genügen, keine neuen dauerhaften Metadaten. Prüfung muss auch bei Transaktionen ohne neue Witness-Inputs greifen. Herkunft beweist nicht Nutzbarkeit: sabotiertes A kann unbrauchbaren Q erzeugen.

q = H_Q(P || A_j || K)

105 B logische Felder passen nicht in BIP-141-Witness-Programm (2–40 B). 32-B-Hash q möglich, Preimage bei A für Herkunftsprüfung verfügbar machen (z.B. Datenoutput). Neue Ausgabe-Erzeugungsregel, keine heutige Script-Funktion. Unabhängiger sicherer Fallback jederzeit zulässig könnte Prüfung „beide Referenzen ohne nutzbare Autorisierung verbraucht“ entbehrlich machen. PQ-Signatur oder geschlossenes Fenster als Kandidaten, nicht der unsichere bloß gestaffelte A_F/B_F-Pfad.

### V13-R: relative Referenzen und Selbstreferenz

t = H(T(P(t), A1, A2))  (unpraktische Selbstreferenz)

A1 = (txid(P), 1) ; A2 = (txid(P), 2)

Setup T: P an Index 0, A1 an 1, A2 an 2. Relative Indizes sparen logisch 72−8 = 64 B. Policy: 1 Version + 8 Indizes + 64 Geheimnishashes + 4 k = 77 B ohne Fallback. Verschiedene gültige Indizes, nicht P, nicht OP_RETURN, geeignete Schutzbedingung; bei mehreren Haupt-UTXOs gemeinsame Referenz zunächst ausschließen (Verbrauch für einen blockiert andere). Konsensprüfung bei Setup benötigt zugängliche Parameter; nicht einfach heutiges Script.

### Bereinigung und Gebühren

Q normal gemeinsam mit P verbrauchen. Öffentliches Cleanup nach langer relativer Zeitsperre kann gültige Autorisierung sabotieren; nur mit sicherem Fallback vertretbar. Cleanup erst nach Verbrauch von P besser, erfordert jedoch neue UTXO-Existenzprüfung und Regeln für Reihenfolge/Reorg. Gebühren:

F = V_P + V_Q + ΣV_extra − ΣV_out

Beispiel P=1.000.000 sat, gebundene Auszahlung 999.000 sat, Q=1.000 sat, Zusatzinputs 5.000 sat → Gebühr 7.000 sat. Modell ohne Wechselgeld aus Sponsorinputs. Snapshot, UTXO-DoS, Aktivierung und Reorg bleiben offen; keine Regtest-Tests. Historische Pfade könnten entfallen, aber nur bei echter Herkunftsinvariante.

KAPITEL 09

## Iteration 014: erneuerbare Referenzen und OTS

06.12.2026 · v0.1.14 · R014-01..04 [A/H/R]

### V14-E: erneuerbare Referenzkette

A_i erzeugt Q_i und nächste Referenz A_(i+1). Offenlegung von S_i darf nie nächste Generation kompromittieren. Bloße Generationen-ID genügt nicht. Vorab Merkle-verankerte unabhängige Geheimnisse; nur nächste Generation erlaubt. P bleibt bis C unberührt.

L_i = H_leaf(i || s_i)

P-Parameter: 1 Version + 4 Index der ursprünglichen Referenz + 32 Root + 4 max. Generation + 4 k + 32 Fallback-Commitment = 77 B. Bei 1.024 Generationen d=10, Merkle-Proof 320 B plus Geheimnis 32 B = 352 B. Commitment zusätzlich P, Referenz, Generation und D binden. Falls Gegner aktuelle Referenz verbrauchen kann, erschöpft er auch 1.024 Generationen; Reveal bei Referenzverbrauch ermöglicht Sabotage. V14-E vorläufig zurückgestellt; keine belegte Liveness-Verbesserung.

### Direkte hashbasierte Einmalsignatur als Vergleich

Lamport: 256 Digest-Bits, 2 × 256 × 32 = 16.384 B öffentlicher Schlüssel, 256 × 32 = 8.192 B Signatur (ohne Kompression). WOTS+ für n=32 B:

len1 = ceil(8n / log2(w))

len2 = floor(log_w(len1 × (w−1))) + 1

Signaturgröße = (len1 + len2) × n

| w | Hashketten | Signatur B | Witness-Anteil vB |
| --- | --- | --- | --- |
| 4 | 133 | 4.256 | 1.064 |
| 16 | 67 | 2.144 | 536 |
| 256 | 34 | 1.088 | 272 |

Größere w reduzieren Bytes, erhöhen Hashaufwand. Keine gleichen Sicherheitsniveaus nachgewiesen; w=256 ist eine rechnerische Erweiterung, keine standardisierte XMSS-Parametrisierung nach RFC 8391, und gesondert zu prüfen. SLH-DSA-128s 7.856 B, SLH-DSA-256s 29.792 B (reine Signaturen). Direkte Signatur vermeidet besondere Reorg-Gefahr zwischen Commit und Reveal, nicht allgemeine Bitcoin-Reorgs. Einmalschlüssel dürfen nicht für verschiedene Nachrichten erneut signieren, auch nicht bei RBF. CPFP, vollständig gebundene Outputs und unabhängige Gebühreninputs als Optionen; Nachrichtendefinition und Wallet-State bleiben kritisch.

Forschungsprioritäten der Runde: feste Referenzen mit Q, geschlossene Fenster ohne Referenz, direkte hashbasierte Signatur; erneuerbare Kette zurückgestellt. Keine neue Live-Quellenprüfung oder ausgeführten Tests laut Bericht.

KAPITEL 10

## Sicherheitsbefunde I: Autorisierung und Vorratsangriff

A01–A15+; P1/P2; ergänzender Dialog K vom 10.12. [A/D]

| Befund | Voraussetzung, Wirkung und Abhilfe |
| --- | --- |
| S01 Zeitvorsprung | Bei beliebig späteren Einschreibungen und verzögertem C kann der Gegner den Vorsprung aufholen. Fundamentaler Fehler eines bloßen Delay. Endgültige Zeitgrenze oder einmaliger Referenzverbrauch erforderlich. |
| S02 First-Commitment | Erstes beliebiges K kann Angreifer selbst erzeugen. First-valid erfordert Authentifizierung oder historische Suche. Geschlossenes Fenster vermeidet globale Prioritätssuche, nicht Zensur. |
| S03 Referenzverbrauch | ECC-Bruch oder kopiertes r_j erlaubt Verbrauch ohne nutzbares K. Kein Eigentümernachweis. Referenzerschöpfung/DoS; unabhängiger sicherer Fallback nötig. |
| S04 Mehrfachcommitment | Eine A mit mehreren K kann mehrere spätere Freigaben ermöglichen. Eindeutigkeit pro Referenz/Pfad; bei Fenstern unabhängige Faktoren und vollständige M-Bindung. |
| S05 Vorratscommitment | Kann Gegner eigene Geheimnisse wählen, kann er passende Autorisierungen vor Fensterschluss vorbereiten. Zeitstempel allein schützt nicht. U muss zulässige Geheimnisse unveränderlich vorbinden; beide Proofs und M prüfen. |
| S06 Replay/Umleitung | Kopie desselben C/M kann harmlos sein. Andere U, Netzwerk, Policy, Slot, Fenster, Betrag oder Output muss scheitern. Kanonische Kodierung und Domänentrennung; vollständige Gebühren-/Input-Regeln. |
| S07 Geheimnisableitung | Secret = SHA256(PrivateKey_C) gefährdet offene und künftige Fenster bei ECC-Bruch. Bereits geschlossenes Fenster nur unter Historienannahmen geschützt. Unabhängige Master-Secrets je Faktor, kein Reveal des Masters. |
| S08 Schwelle | Zwei Merkle-Pfade sind nicht zwei Faktoren. Verschiedene zulässige Slot-IDs und PKs, unabhängige Geheimnisse. Gemeinsamer Master schafft korreliertes Ausfallrisiko. |
| S09 Bypass | P2TR-Key-Path bleibt auch mit NUMS-internem Schlüssel bei ECC-Bruch angreifbar; alle OR-Pfade gleichwertig. P2MR-Draft-Semantik für Baumtiefe 0 gesondert prüfen. |

### Quantitative Sicherheitsgrenzen

256-Bit-Zufallsgeheimnis: ideale generische Grover-Urbildsuche ca. 2^128 Queries, keine realistische Kosten- oder Zeitangabe. Zwei Faktoren bedeuten nicht automatisch 256 Bit Quanten-Sicherheitsniveau: separate Suchziele, Multi-Target-Effekte und entkoppelte Angriffe berücksichtigen. Vorbindung muss nicht nur Urbild-, sondern Bindungs-/Second-Preimage-Sicherheit erreichen. Verborgene PKs sind Zusatzschutz, nicht Ersatz für Geheimnisse.

Ergänzender Projektvorschlag (nicht als autonomes Resultat behauptet): s_ij = HKDF-SHA256(master_i, kontext=policy_id || i || j), mit drei unabhängigen hochentropischen master_i, kanonischem Info-/Salt-Encoding; getrennte Policy/Output-Kontexte. Exakte KDF-Spezifikation offen.

KAPITEL 11

## Sicherheitsbefunde II: Zeit, Liveness, Recovery

A009–A015+; Sicherheitsberichte 06.–10.12. [A/H]

| Befund | Voraussetzung, Wirkung, Abhilfe / Grenze |
| --- | --- |
| S10 Frühes Reveal | C vor Fensterende (Mempool/PSBT/Logs/Backup) offenbart Geheimnisse selbst bei ungültigem C. Gegner kann in offenem Fenster autorisieren. Konsens verhindert Netzwerkoffenlegung nicht. |
| S11 Reorg | Reorg entfernt A/B oder öffnet Fenster nach Reveal. Wissen ist nicht rollbackfähig. k muss Ketten-/Angreifermodell abdecken; sechs Blöcke nur Beispiel. |
| S12 Pfadübergreifender Reorg (R015-02) | Fallback nach erschöpften Referenzen offenbart Geheimnisse; Reorg restauriert A1, Fallback ggf. wieder unzulässig. Geheimnis bleibt öffentlich. Erschöpfungsnachweis tief bestätigen oder unabhängigen Fallback erwägen. |
| S13 Eclipse / Time Dilation (09.12.) | Isolierte Wallet sieht alternative ausreichend tiefe Kette, echte Kette noch offen. Vorzeitiger Reveal; bei ECC-Bruch und verbleibenden Blöcken konkurrierendes K möglich. Alternative Kette erfordert PoW. Verlässliche Kettensicht explizite Annahme; keine Quantifizierung. |
| S14 Zensur / OTS-Ausfall | A/B nicht rechtzeitig aufgenommen, Proof nicht geliefert. B nach A in anderem Block; unabhängige Dienste oder direkte Verankerung, ausreichend lange Fenster, neuer Versuch. Kein absoluter Liveness-Anspruch. |
| S15 Endliche Fenster | Alle Fenster verpasst/verbraucht, Verlust von zwei Faktoren oder Proofs: keine Ausgabe. 100-Jahres-Migration vor Ende, redundante Backups; nie schwächeren Recovery-Pfad zulassen. |
| S16 Gebühren / RBF | Fixiertes M kann bei Gebührenanstieg nicht mehr praktikabel sein. Neu signieren/neu autorisieren mit enthülltem s unzulässig. Sponsorinputs, CPFP, klar definierte unveränderliche Output-Liste; Sponsorfinanzierung nach Q-Day selbst prüfen. |
| S17 Historische Gültigkeit | Alte Freigaben bleiben für alte M nutzbar, auch nach neuer Absicht; eine Veröffentlichung ist nicht widerrufbar, solange U unspent. Kein Mechanismus für sicheres Cancel/Rücknahme spezifiziert. Dies ist ein zu prüfender Folgerungspunkt, nicht als früherer autonomer Befund belegt. |
| S18 Sunset (09.12.) | Zukünftige Konsensänderung könnte klassische Referenzsignatur-Verifikation abschalten, obwohl ihre Unfälschbarkeit nicht tragend ist. Mögliche Liveness-Inkompatibilität mit BIP361; kein beschlossener genereller Sunset. |

Einordnung: S10–13 sind bedingte Gegenbeispiele zum Sicherheitsversprechen; S14–18 betreffen Liveness, Betrieb oder zukünftige Konsenskompatibilität. Kein vollständiger erfolgreicher Angriff auf das korrekt spezifizierte HRK-OTS-W nachgewiesen. Das ist keine Bestätigung seiner Sicherheit.

KAPITEL 12

## Sicherheitsbefunde III: Core, Historie und DoS

A009, A011–013; Sicherheitsberichte 07.–10.12. [A/L]

| Prüfpunkt | Befund / Konsequenz |
| --- | --- |
| Merkle-Mehrdeutigkeit | CVE-2017-12842: 64-B-Transaktionen und innere Knoten nicht domänengetrennt; bloße Root-Übereinstimmung reicht nicht. BIP53/BIP54/98 als Vergleich. Für vollständigen HRK-Angriff konkrete präparierte Transaktion/Commitment-Bindung nachzuweisen. Historisch mehrfach berichtet, hier einmal erfasst. |
| nTx / AssumeUTXO | CBlockIndex::nTx ggf. null vor historischer Validierung, kumulativer Snapshot-Zähler kein Einzelzähler. Nie gültige Blöcke wegen lokal fehlender Daten als konsenswidrig klassifizieren. Snapshot-Vertrauensgrenze und Aktivierung beachten. |
| OTS-Beweisformat | Allgemeine OTS-Operationen (prepend/append/hash, Attestationen) nicht unverändert als Consensus-VM übernehmen. Begrenze Operationen, Länge, Tiefe, Hasharten, Canonicality, Kosten; beweisbare aktive Kette und tatsächliche TX-Mitgliedschaft nötig. |
| Witness-Historie | TXID bindet nicht alle Witness-Daten. Historisches K im Witness erfordert zusätzliche Authentifizierung (Witness-Root/Coinbase-Commitment o. ä.) oder konsensgespeicherten Zustand; reine TXID-Pfade genügen nicht. |
| Q-Herkunft / Aktivierung | Beliebige Outputs können nachgebaut werden; Erzeugungsregel, einmaliges Q, Höhe nach Aktivierung, Undo, Snapshot erforderlich. Q in Setup nicht implizit vertrauen. |
| DoS / Cleanup | Lange Proofs, viele Hashes, Spam-Registrierungen, historische Suche oder unbegrenzte Zustandsdaten verursachen Kosten. Q-Cleanup darf gültige Autorisierung nicht zerstören. Pruning und Beweisdatenverfügbarkeit berücksichtigen. |

### Konsens vs. Policy vs. Wallet

Vorhanden: SHA-256-Hashlock, CLTV/CSV (Mindestbedingungen), SegWit, Taproot, OP_RETURN (Relay-Policy getrennt von Konsens), Nachrichtensignaturen und OTS außerhalb des Konsenses. BIP119 CTV, BIP348 CSFS, BIP118 APO und BIP115 OP_CHECKBLOCKATHEIGHT als Vorschläge/Referenzen; nicht als aktiviert vorausgesetzt. CTV vorgegebene Vorlage kann spontane Zielwahl behindern; CSFS mit ECC allein nicht PQ-sicher; SIGHASH_ANYONECANPAY ist keine allgemeine historische Introspection.

Erforderlich: deterministischer historischer Verifikator bzw. neue zustandsbasierte Regeln, neue Output-/Witness-Semantik ohne ECC-Bypass, Aktivierung und Ressourcenlimits. Kandidat Soft Fork (verschärfte Regeln), nicht nachgewiesen; kein belegter Hard-Fork-Zwang. Wallet: Geheimnisse, Proofs, Timing, RBF/Recovery, Watch-only. Policy: Relay/Mining der neuen Outputs und Gebührenpakete. Core-Stellen: coins.h/.cpp, chain.h, validation.cpp, undo.h, primitives/transaction.h, script/interpreter.cpp, node/blockstorage.cpp, doc/design/assumeutxo.md.

KAPITEL 13

## Verworfene Varianten und Regressionsregister

Konsolidierung der analytischen Prüfungen 001–014 und späterer Berichte

| Ansatz | Entscheidung / Grund |
| --- | --- |
| Bloßer Hashlock / zweiter Hash | Kopierbare öffentliche Preimage oder Hashwert; keine eigenständige Transaktionsbindung. |
| A_F/B_F nur zeitversetzt | Vorsprung kann bei Zensur aufgeholt werden. Nicht als alleiniger Fallback akzeptieren. |
| Erstes K ohne Authentifizierung | Beliebige präparierte K können Ausgabe blockieren. |
| Dynamisches Fenster | Nach Reveal wiedereröffnungsfähig oder durch Gegner vorzeitig auslösbar; Safety/Liveness nicht erreicht. |
| Gemeinsame Geheimnisse / ECC-Ableitung | Kompromittierung korreliert alle Faktoren bzw. zukünftige Fenster. |
| Feste 20 UTXOs | Hoher Setup-, Gebühren- und UTXO-Aufwand; Sabotage; als historischer Vergleich erhalten. |
| Erneuerbare Referenz V14-E | Komplexität und Generations-Replay; endliche Erschöpfung weiterhin möglich. Zurückgestellt. |
| Unauthentifiziertes Q | Existenz ist keine Herkunft; nachbaubar. |
| P→P′ ohne Authentifizierung | Unbrauchbarer Zwischenzustand kann Guthaben blockieren. |
| Unstrukturierter Merkle-/OTS-Proof | Mehrdeutigkeit und Ressourcenangriffe; verwerfen als Konsensformat. |
| P2TR nur Script-Pfad | Key-Path-Bypass unter angenommenem ECC-Bruch. |

### Regressionen, die jede Optimierung bestehen muss

T001–T014 (konsolidierte Prüfgruppen, keine neu ausgeführten Tests): falsches Fenster und Randhöhe; gleiche Referenz/Slot/PK; gleicher Block; falsche aktive Kette; fehlende oder mehrdeutige Proofs; abweichende M/Outputs/Fees; Replay auf andere Policy/U; kopierter Reveal; Vorratscommitment; Referenzerschöpfung/Fallback; frühes Reveal; Reorg (inkl. pfadübergreifend); Fake-Q vor Aktivierung; Q-Multiplikation/Generations-Replay; DoS/Pruning/Snapshot; verlorene Seeds/Proofs; RBF/OTS-Mehrfachsignatur. Die berichteten T007-01..03 sind nicht als reproduzierbarer Testbestand verfügbar.

Prüfstatus: analytische Gegenbeispiele und bedingte Argumente; keine bestätigte ausführbare Core-Implementierung, kein formaler Sicherheitsbeweis. Frühe synthetische Tests nur erwähnt. Nullbefunde späterer Durchläufe wurden dedupliziert, nicht in neue positive Sicherheitsergebnisse umgedeutet.

KAPITEL 14

## Ressourcenbilanz: Nachweise und Grenzen

A-OPT 10.12.; A009/A014; ergänzende Projektkalkulationen [R/H]

Vergleichsannahme: eine geschützte Eingabe, zwei 32-B-Witness-Programm-Ausgaben (P2TR nur Größenproxy, nicht Sicherheitsvorschlag), zwei 256-Bit-Geheimnisse, zwei 64-B-Schnorr-Signaturen und 32-B-PKs, je 4.096 TX pro Block, 1.024 OTS-Teilnehmer pro Bündel, 1.024 Fenster mit drei Faktoren.

| Komponente | Rohbytes | WU im Witness | vB-Anteil |
| --- | --- | --- | --- |
| 2 Geheimnisse | 64 | 64 | 16 |
| 2 PKs | 64 | 64 | 16 |
| 2 Signaturen | 128 | 128 | 32 |
| 2 × 12 × 32 Block-Merkle | 768 | 768 | 192 |
| 2 × 10 × 32 OTS-Pfade | 640 | 640 | 160 |
| 2 × 12 × 32 Policy-Pfade | 768 | 768 | 192 |
| Summe nur Proof-Payload | 2.432 | 2.432 | 608 |

WU = 4 × stripped_size + witness_delta

WU = 3 × stripped_size + total_size ; vB = ceil(WU/4)

Für eine Eingabe (41 B, leeres scriptSig), zwei Ausgaben à 43 B, Version/Locktime und Counts je 1 B: stripped = 137 B, base = 548 WU. Witness enthält Marker/Flag, Stack-Count, CompactSize-Längen und Daten. Beispielfall 64-B-Keypath-Signatur: 205 B, 616 WU, 154 vB. Frühere 141-vB-Vergleiche nutzen andere Output-/Inputannahmen; nicht vermischen. Unter den A-OPT-Annahmen ergeben schon 137 B Basis + 2.432 B Payload mindestens 745 vB ohne Framing, A/B oder historische TX-Daten. Zwei getrennte historische Pfade allein: 768 WU; mit Basis 1.316 WU = 329 vB, unter diesen konkreten Annahmen noch vor Secrets/Framing. Kein allgemeiner Unmöglichkeitsbeweis.

Früherer Projektvergleich (K, nicht als unabhängige Agentenmessung belegt): C ca. 740–790 vB; Gesamt 1.046–1.096 vB gegenüber 141 vB, ca. 7,4–7,8-fach (+642–677 %); ca. 2.400–2.600 zusätzliche Rohbytes berichtet. Genaue Serialisierung fehlt, nicht mit obigem 137-B-Modell verrechnen. Ältere Primärpfad-Schätzung 656 B und V9 1.168 B sind nur Proofdaten, nicht vollständige TX. Kein einheitlich verifiziertes End-to-End-Benchmark vorhanden.

KAPITEL 15

## Optimierung: fensterzentrierter Multiproof

A-OPT, letzter bestätigter Bericht 10.12. 17:58 UTC [R/H]

Beide Faktoren müssen im selben Fenster liegen. Statt je Faktor separater Policy-Pfade: 1.024 Fenster (d=10); jedes Fenster enthält drei geordnete Faktorblätter, gemeinsame Fensterwurzel (kanonische domänengetrennte Konstruktion erforderlich). Zwei Blätter aus Reveal rekonstruieren, drittes als Hash, Fensterpfad nur einmal. Kein zusätzlicher Node-Index, keine Trust-Verschiebung.

Alt: 2 × 12 × 32 = 768 B = 192 vB

Neu: (10 + 1) × 32 = 352 B = 88 vB

Δ = 416 B = 416 WU = 104 vB ; 54,166… %

Voraussetzung: tatsächlich nur ein dritter Blatt-Hash nötig (z.B. definierte Fensterwurzel über drei geordnete Blätter); exaktes binäres Layout/Multiproof-Framing muss spezifiziert werden. Gegen bereits optimalen Multiproof ist die Einsparung nicht nachgewiesen. Slot-Positionen, unterschiedliche PKs und unabhängige Geheimnisse unverändert verifizieren. Angriffe über Vorratscommitments, Reveal, Replay, Reorg, Zensur und Pruning wurden analytisch betrachtet; kein zusätzlicher Angriff unter diesen Bedingungen identifiziert.

| Kumulativer Proof-Payload | Rohbytes | WU | vB-Anteil |
| --- | --- | --- | --- |
| Ausgang | 2.432 | 2.432 | 608 |
| Ohne PKs/Signaturen (hyp.) | 2.240 | 2.240 | 560 |
| Zusätzlich Multiproof | 1.824 | 1.824 | 456 |
| Zusätzlich ohne Aggregationspfade | 1.184 | 1.184 | 296 |
| Nur Multiproof, PKs/Sigs erhalten | 2.016 | 2.016 | 504 |

WICHTIGE Rechenabgrenzung: Der frühere erste Optimierungsbericht nannte 608→560→472→312 vB (implizite alternative Multiproof-Ersparnis 88 vB). Der spätere exakte 24→11-Hash-Vergleich liefert 608→560→456→296 vB, nicht 312. Beide sind historische Modellannahmen; 296 vB bleibt nur Payload. Ein Verzicht auf PKs/Signaturen ändert Faktoren-/Policy-Definition und ist nicht sicherheitsäquivalent bewiesen; ein Wegfall von OTS-Pfaden setzt andere Verankerung voraus. Signaturverzicht allein spart 192 B / 48 vB, nicht 192 vB.

### Dauerhaft gespeicherte Commitment-Wurzeln

Vorschlag: eine konsensgebundene Wurzel pro Block, ggf. zusätzliche Wurzeln. 32 × 52.560 Blöcke/Jahr = 1.681.920 B ≈ 1,68 MB (10 Wurzeln 16,82 MB; 100 Wurzeln 168,19 MB), exklusive Index/DB. Eine Wurzel allein beweist jedoch nicht Mitgliedschaft eines einzelnen K; weitere Nachweise oder authentifizierter Zustand erforderlich. Entfallen können historische TX-Pfade nur bei konkreter neuer Verankerungs-/Prüfarchitektur; Kosten bei Pruning, Snapshot, Undo, Aktivierung, Initialsync, Proof-Verfügbarkeit und Datenbindung bilanzieren.

KAPITEL 16

## Weitere Größenmodelle und Vergleichsstatus

Ergänzender Projektbericht „Minimum On-Chain Data“, 10.12. 18:36 UTC, nur Auszüge [G/H]

Dieser nachgelagerte Bericht wurde über den Projektkontext gefunden. Nicht als nachweislich automatisierter Durchlauf verbucht. Vollständige Feldserialisierung, Hashkettenrichtung, Bündelungsprotokoll, einzelne A/B-Rohbytes und Testvektoren fehlen. Zahlen als übernommene vorläufige Modellwerte sichern; keine Rekonstruktion fehlender Details vortäuschen.

| HRK-Chain-Modell / Variante | Rohbytes | WU | vB (berichtet) |
| --- | --- | --- | --- |
| C allein, 1 Input / 2 Outputs | 242 | 653 | 164 |
| A+B+C, Bündel 100 / Nutzer | 311,58 | 927,24 | 232,56 |
| inkl. anteiligem Setup | 356,20 | 1.103,68 | 276,67 |
| Eigene Inputs (ungebündelt) | nicht belegt | nicht belegt | ca. 334 |
| Witness-Variante (ohne Setup) | nicht belegt | nicht belegt | 189,26 |
| Witness inkl. Setup | nicht belegt | nicht belegt | 233,37 |
| Signaturen/Fallback (ohne/mit Setup) | nicht belegt | nicht belegt | 245,26 / 289,37 |
| Unabhängige Merkle-Fenstergeheimnisse | nicht belegt | nicht belegt | 269,26 |

Übernommene Annahmen: drei Hashketten, 2×32-B-Geheimnisse, 32-B-Commitment, ein Input, zwei 32-B-Witness-Programme. C: 3×137+242=653 WU, ceil=164 vB konsistent. 927,24/4=231,81, nicht 232,56; Differenz 0,75 vB könnte Rundung/anteilige TX-vB sein, ohne Einzelserialisierung nicht entscheidbar. 1.103,68/4=275,92 statt 276,67, gleiches Problem. Keine stille Korrektur der berichteten Werte. Temporärer Commitment-Speicher bis 72 MiB erwähnt; Kapazitäts-/Laufzeitmodell fehlt.

Bedingungen: Hashketten dürfen nach Offenlegung keine zukünftigen Geheimnisse preisgeben; rückwärts gerichtete Ketten können frühere Werte offenbaren und alte Fenster gefährden, insbesondere bei nicht endgültiger Schließung. Keine Gleichsetzung mit unabhängigen Secrets. Gebühren nach Q-Day, Fallback und Reorg-Sicherheit offen. Deshalb keine Rangfolge „sicherer“ <300-vB-Kandidaten nachgewiesen.

### Vollständige Bilanzierung als nächster Pflichtschritt

Für jede Variante: Setup getrennt (alle Outputs, Funding, UTXO-Set); A und B inkl. Inputs/Change/OP_RETURN/Witness; C inkl. aller Proofs/Framing; tatsächliche Rohbytes, WU, vB je TX (aufgerundet); Summe pro Nutzer und amortisiert bei N; Bündelungskosten und Proofwachstum, Sponsor-Funding und Migration. Keine Doppelzählung desselben Setup-Outputs, keine Auslassung eigener Fee-Inputs. Zusätzlich CPU/Hashcalls, Speicher, I/O, Pruning, Snapshot, Recovery und Zensurkosten ausweisen.

KAPITEL 17

## Related Work I: wissenschaftliche Grundlagen

Quellen aus Projektberichten [L]; Datum soweit dokumentiert, nicht neu verifiziert

| Quelle | Bezug / Abgrenzung |
| --- | --- |
| Stewart et al., 2018 | Committing to quantum resistance: a slow defence for Bitcoin against a fast quantum computing attack. Commit–Delay–Reveal, ursprünglich sechs Monate, PQ-Signatur im Reveal, Reorg-Risiko. Kein fester Referenzverbrauch als zentraler Mechanismus. DOI: 10.1098/rsos.180410. |
| Ilie, Knottenbelt, Stewart, 2020 | Committing to Quantum Resistance, Better: A Speed-and-Risk-Configurable Defence for Bitcoin Against a Fast Quantum Computing Attack. Flexible Zeit/Risiko. Details der Prioritätsregel erneut prüfen. https://opencryptology.org/2020/187 |
| DropKick (08./09.12.2026 Diskussion) | Minimaler Commit-Reveal-PQ-Recovery-Pfad; Priorität konkurrierender Einschreibungen, PQ-Signatur; Time-Dilation als Anlass für S13. https://conduition.io/bitcoin/dropkick/ |
| Greg Pittman, 08.12.2026 | DropKick-Variante mit Python-Prototyp und Testvektoren. https://github.com/gepittman/btc-quantum-defense – Code nicht ausgeführt. |
| Post Quantum Recovery Framework, Nov. 2026 | Zufällig geheim gebliebene vs. eigentliche Eigentümergeheimnisse; Dropkick, Lifeboat, Shrinc-ray. https://delvingbitcoin.org/t/post-quantum-recovery-framework/3099 |
| Lifeboat / Fawkescoin-Variante | In BIP360 und Diskussionen genannt; 2025 Fawkescoin-Soft-Fork-Vorschlag, Lifeboat Tadge Dryja. Vollständige technische Neuheitsprüfung offen. |
| OpenTimestamps | Gebündelte Zeitnachweise, Calendar-Server und Client; keine native Autorisierungsregel. https://opentimestamps.org/ ; https://github.com/opentimestamps/opentimestamps-client |
| IETF draft-fassbender-scitt-time-anchor | Versionen 07/08 in Berichten, Oktober 2026 für v08 angegeben. OTS-Beweisoperationen; kein HRK-Sicherheitsbeweis. https://datatracker.ietf.org/doc/draft-fassbender-scitt-time-anchor/08/ |
| RFC 8391 / RFC 8554 / FIPS 205 | XMSS/WOTS+ (2018), LMS (2019), SLH-DSA (2024); direkte Signaturvergleichsarchitekturen. https://www.rfc-editor.org/rfc/rfc8391 ; https://www.rfc-editor.org/rfc/rfc8554 ; https://csrc.nist.gov/pubs/fips/205/final |

Weitere Quellen aus den Berichten: IACR ePrint 2018/213 (Zuordnung am Original prüfen); FIPS 204 ML-DSA https://csrc.nist.gov/pubs/fips/204/final; quantitative Commit–Delay–Reveal-Reorg-Modellierung https://www.mdpi.com/2624-800X/6/5/162 (Übertragung nicht geprüft).

KAPITEL 18

## Related Work II: aktuelle Konkurrenz und Neuheit

Literaturbefunde der Agentenberichte 06.–10.12. [L/H]

| Ansatz | Technik / Relevanz |
| --- | --- |
| Sundial / Pay to Sealed Epochs (05.12.2026) | Wesentlichste Neuheitsüberschneidung: hash-only spending, feste geschlossene Epochen, Zahlungsbindung, Hashkette, gebündelte Registrierungen. Bericht: keine klassische Signatur/2-aus-3-Schwelle, zeitlich begrenzte Verwendbarkeit. HRK-OTS-W: unabhängige Geheimnisse, historische 2-aus-3 und dauerhafte gebundene Autorisierung. Quellcode/Beweise nicht auditiert. |
| PQOP (07.12.2026) | Vertrauliche historische Eigentums-Commitments, zufällige 256-B-Geheimnisse, OTS, globaler Vor-Q-Day-Stichtag und PQ-Signatur. Unbemerkter Bruch vor Stichtag gefährdet Registrierung. HRK-OTS-W erlaubt neue Autorisierungen nach ECC-Bruch bei zuvor verankerten unbekannten Geheimnissen. Bereits mehrfach berichtet; kein neuer Fund am 10.12. |
| Fireblocks PQB (01.12.2026) | Behauptet bestehende Konsensregeln ohne Soft Fork, Locking Script 4.696 B, 128 Bit klassisch/64 Bit idealisiert Grover, GPU-Ausgabe ca. 3 USD laut Bericht. Hashbasierte Transaktionsbindung; tatsächliche End-to-End-Kosten und Sicherheit nicht unabhängig geprüft. |
| Practical Quantum Safe Bitcoin (05.12.2026) | gets, Ben Fisch, Benedikt Bünz; Binohash/QSB/PQB, OP_CHECKSIG-Digest und hashgebundene Witness-Daten, bestehende Konsensregeln, Autoren nennen Lean-4-Beweise/Code. Bericht unterscheidet ruhende und unbestätigte Ausgabe; klassische Suchkomplexität 88/96/124 Bit, idealisiert 44/48/62 Bit. Keine tatsächlichen Quantenkosten; keine gesicherte Obergrenze von 10 Minuten für Mempool-Aufenthalt. |
| Post-quantum succession (06.12., Update 08.12.) | Louise Bishop: vorab registrierte PQ-Schlüssel, TXID/WTXID-gebundene Ankündigung und Wartezeit, Recovery/Nachfolge. Signatur-Sunset-Kompatibilität. Kein Kernmechanismus feste Referenzen; PQ-Signatur erforderlich. |
| RFC Zhang Cheng (09.12. 01:59 UTC) | Privacy-Preserving Proof of Prior Ownership and Equal Treatment in Bitcoin’s Post-Quantum Transition. Explorativ, vertraulicher Eigentumsnachweis vor Bruch; keine vollständige kryptografische Spezifikation. |
| Native PQ-Integration (03.–07.12.) | Gemeinsame Erklärung von neun Entwicklern 03.12., Ziel bis Ende Jan. 2027: Signatur, Script und neuer Output-Typ. Design für Bitcoin cryptography upgrade (07.12., laut Bericht SHRINCS/P-521, zehn Entwickler). Native Direkt-PQ ist zwingender Vergleich, keine beschlossene Aktivierung. |

Neuheitsanspruch vorsichtig: Commit–Delay–Reveal, vertrauliche Timestamping-Einschreibung und geschlossene Zeitfenster sind bekannt bzw. parallel untersucht. Möglicher Beitrag ist die spezifische Kombination der historischen 2-aus-3-Autorisierung, unabhängigen vorab gebundenen Fenstergeheimnissen, dauerhafter M-Bindung und sparsamer Aggregation. Kein Neuheitsbeweis, keine Patentrechtsbewertung.

KAPITEL 19

## Primärquellenverzeichnis und Patentprüfbedarf

Alle Links aus den verfügbaren Berichten; Veröffentlichungsdaten übernommen [L]

Sundial – Mailingliste 05.12.2026
https://mirror.b10c.me/lists/bitcoindev/de4c0c66-3668-4c02-a193-e2055dabc926n%40googlegroups.com/T/

Sundial – Entwurf / Proofs / Testvektoren
https://github.com/yacinealloul/bips/blob/sundial/bip-sundial.md

PQOP – Delving Bitcoin 07.12.2026
https://delvingbitcoin.org/t/pqop-preserving-historical-bitcoin-ownership-through-confidential-pre-quantum-commitments/3306

PQSB – Delving Bitcoin 05.12.2026
https://delvingbitcoin.org/t/practical-quantum-safe-bitcoin/3228

Fireblocks PQB – 01.12.2026 / Code
https://www.fireblocks.com/blog/post-quantum-bitcoin-pqb-launch
https://github.com/fireblocks-labs/pqb

Post-quantum succession – 06.12.2026
https://delvingbitcoin.org/t/post-quantum-succession-for-outputs-that-cannot-migrate-heirs-delegates-and-the-bip-361-cutoff/3261

Joint statement – 03.12.2026
https://delvingbitcoin.org/t/joint-statement-on-post-quantum-signature-prioritization/3166

Design for a Bitcoin cryptography upgrade – 07.12.2026
https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338

DropKick Mailingliste 08./09.12.
https://mirror.b10c.me/lists/bitcoindev/a01e5a5b-abe1-481c-aaba-e61af5c137ccn%40googlegroups.com/

Zhang Cheng RFC – 09.12.2026
https://mirror.b10c.me/lists/bitcoindev/a65fad24-c6f2-4d03-beca-dfd4bed5ee01n%40googlegroups.com/T/

S. D. Lerner – Merkle Leaf-Node Weakness, 09.06.2018
https://bitslog.com/2018/06/09/leaf-node-weakness-in-bitcoin-merkle-tree-design/

Suhas Daftuar – 64-B-Transaktionen, 25.02.2019
https://mirror.b10c.me/lists/bitcoindev/CAFp6fsGtEm9p-ZQF_XqfqyQGzZK7BS2SNp2z680QBsJiFDraEA%40mail.gmail.com/T/

### Patentangaben aus dem Bericht vom 10.12.

GB2629080.9 (angeblich eingereicht 05.12.2026; historische Autorisierung, Delay, Widerruf), US20260330454A1 (angegebene Priorität 05.06.2025; Commitments an PQ-Schlüssel). Autor des ersten Vorschlags soll kostenlose unwiderrufliche Implementierungslizenz angekündigt haben. Register, Anspruchsumfang, Lizenzbedingungen und Priorität nicht unabhängig geprüft; vor Veröffentlichung separat verifizieren. Keine rechtliche Aussage zur Schutzfähigkeit oder Verletzung.

KAPITEL 20

## Konsensquellen, separate Forschung und Übergabe

Referenzen; offene technische und kryptografische Arbeit

Offizielles BIP-Repository: https://github.com/bitcoin/bips. BIP 53 (11.04.2025 laut Bericht), 54, 65, 68, 98, 112, 115, 118, 119, 141, 322, 340, 341, 342, 345, 348, 360 (Bericht: v0.12.1, 24.07.2026), 361 (Bericht: zugewiesen 11.02.2026). BIP360/P2MR und BIP361/Migration als Entwürfe behandelt; PR #2398 zur PQ-Integration erwähnt, nicht auditiert. Offizielle BIP-Links über https://bips.dev/ mit Nummer. Core: https://github.com/bitcoin/bitcoin; die in Kap. 12 genannten Pfade unter /blob/master/src/ bzw. /blob/master/doc/. Kein festgeschriebener Commit aus den Berichten verfügbar. Bitcoin Optech: https://bitcoinops.org/; Mailinglistenarchiv: https://mirror.b10c.me/lists/bitcoindev/topics_active.html.

BIP361 nennt in den früheren Berichten Commit–Reveal als potenziell effizientere Alternative zu STARK-basierten Recovery-Nachweisen, mit schwierigerem mehrstufigem Sicherheitsmodell. Direkte Quellen: https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki ; https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki ; https://github.com/bitcoin/bips/blob/master/bip-0053.mediawiki. Weitere nur identifizierte Diskussion (09.12.): Binding post-quantum keys to existing Bitcoin keys, with both signatures required on every spend; keine vollständige Auswertung belegt. PACTs im früheren Paper als Abgrenzung erwähnt, Volltext nicht verfügbar.

### Separater Forschungszweig, nicht in Kernmodell einarbeiten

Nutzerentscheidung 09.12.: On-Chain State Management for Stateful Post-Quantum Signatures als zweites BIP/Paper, nur Teaser in Hauptpaper. Vorab bestätigte Reservierung eines Einmalschlüssels an Nachricht/M, ggf. Merkle-Bindung, anschließend SHRINCS-Signatur. Red Team: Doppel-/Fremdreservierung, Reorg, Gebührenänderung, Backup-State, Signieren ohne Reservierung. Projektvergleich (nicht validierte einheitliche Benchmarks): SegWit Single-Sig 222 B/141 vB, 2-von-3 393 B/204 vB, P-521 ca. 378 B/197 vB, SHRINCS optimal ca. 777 B/297 vB, stateless ca. 6.010 B/1.604 vB. Unterschiedliche Annahmen möglich, Quellen und Serialisierungen neu ermitteln.

### Priorisierter Auftrag für den unabhängigen Agenten

•  P0: Formalisiere Safety-Spiel inklusive aller klassischen Schlüssel bekannt, Vorabcommitments, Offenlegung, Reorg/Eclipse und Zensur; prüfe 2-aus-3-Unabhängigkeit, Hashbindung und Recovery. Halte P1/P2 eingefroren; alle Alternativen separat versionieren.

•  P0: Vollständige Byte-/WU-Spezifikation für jede Variante, mit kanonischen Testvektoren, getrenntem Setup, Einzel- und Bündelkosten. Prüfe Multiproof und Signaturverzicht ohne Verlust von Sicherheitsannahmen. Unterschreite 700/500/300 vB nur nach vollständiger Bilanz; <200 vB langfristig, kein erzwungenes Resultat.

•  P1: Regtest- oder isoliertes Verifikator-Modell, keine echten Seeds oder produktiven Wallets. Negativtests aus Kap. 13. Fixiere Core-Commit, Snapshot/Undo, historische TX/Witness-Proofs, Aktivierung, DoS-Limits und Fee-Funding nach Q-Day.

•  P1: Sundial, DropKick, PQOP, native SHRINCS/P2MR, PQSB/PQB und direkte OTS/PQ-Signaturen als echte Vergleichskandidaten auf gleiche Sicherheitsannahmen und End-to-End-Kosten prüfen. Quellen datieren, Code/Beweise unabhängig auditieren.

•  P2: Dokumentationslücken 001–008 und alle nicht sichtbaren Runs schließen, Originaldaten und Tests sichern; null findings nicht wiederholen. Keine Behauptung formaler Sicherheit oder Neuheit ohne Beleg.

Endstatus: keine technisch angenommene Änderung, keine bestätigte <300-vB-sichere Gesamtkonstruktion, kein formal bewiesener Entwurf. Die Akte bewahrt den zugänglichen Stand, nicht die unbekannten Inhalte nicht verfügbarer Läufe.
