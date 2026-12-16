# Übernommene Benchmarks

Stand 10.12.2026. Evidenz aus bestehenden Unterlagen. Quellenkürzel im Dokumentenindex (interne Quelle).

| Vergleich | B | WU | vB | Status und Quelle |
|---|---:|---:|---:|---|
| P2TR-Key-Path, 1 Input / 2 Ausgaben mit 32-B-Witness-Programmen | 205 | 616 | 154 | Herleitung in Q02 Kap. 14 und Q03, ausschließlich Größenreferenz |
| HRK-OTS-W, Proof-Payload der A-OPT-Referenz | 2.432 | 2.432 zusätzlich | 608 Anteil | Modell mit zwei Geheimnissen, PKs und Signaturen, zwei 12er-TX-Pfaden, zwei 10er-OTS-Pfaden, zwei 12er-Policy-Pfaden. Q02 Kap. 14 |
| Gemeinsamer Policy-Nachweis, 1.024 Fenster | 352 | 352 zusätzlich | 88 Anteil | Bedingt auf geordneten Drei-Blatt-Teilbaum und einen 10er-Fensterpfad. Zwei volle Einzelpfade im Vergleich 768 B. Q02 Kap. 15 |
| HRK-Chain, gebündeltes OP_RETURN, A+B+C | 311,58 | 927,24 | 232,56 | Modellwerte je Nutzer bei 100 Teilnehmern. Einschließlich Setup 356,20 B / 1.103,68 WU / 276,67 vB. Q01 §§11–13 |
| HRK-Chain, gebündelter Witness-Carrier, A+B+C | 337,40 | 754,04 | 189,26 | Modellwerte je Nutzer bei 100 Teilnehmern. Einschließlich Setup 382,02 B / 930,48 WU / 233,37 vB. Q01 §§11–13 |
| HRK-Chain, Witness mit klassischer Zusatzsignatur und Fallback-Bindung | offen | offen | 245,26 / 289,37 inkl. Setup | Schätzung. Fallback-Bindung ohne ausgearbeiteten Recovery-Pfad. Q01 §11, Q04 §6 |
| Unabhängige Fenstergeheimnisse und Witness, ohne Setup | offen | offen | ca. 269,26 | Schätzung, Nutzungs- und Konsensannahmen offen. Q01 §11, Q04 |
| Hypothetisches C, 5 Witness-Elemente plus 12-B-Referenzfeld | 259 | 670 | 168 | Framing-Korrektur bereits in Q01 §13 dokumentiert |
| Früherer Gesamtvergleich, A+B+C | offen | offen | ca. 1.046–1.096 | Andere Annahmen und 141-vB-Referenz; kein einheitlicher Vergleich mit den Zeilen oben. Q02 Kap. 14 und Q03 |

Q02 Kap. 15 dokumentiert eine frühere widersprüchliche Payload-Reihe von 608→560→472→312 vB. Mit derselben später explizit beschriebenen 24→11-Hash-Einsparung gibt die Akte 608→560→456→296 vB an. Die 296 vB sind Payload-Anteil, der nur unter zusätzlichen Annahmen entsteht. Einschreibungen, Transaktionsbasis, Setup, Gebührenfinanzierung und mögliche Recovery-Nutzung brauchen eigene Kostenpositionen.

Die Quellen enthalten keinen verifizierten vergleichbaren End-to-End-Benchmark. Ältere Timing-, Hashing- und Speicherangaben sind ohne reproduzierbaren Teststand dokumentiert. Die Kostenzahlen werden daher in ihren ursprünglichen Annahmen bewahrt.

## Phase 2 · Neue hergeleitete Kosten

Bezugsfall sind zwei 32-B-Ausgaben pro Mitglied, 1.024 Fenster, 100 Mitglieder und ein bereits sicher finanzierter gemeinsamer Zahler. Bei den Einzelzahlungen werden beide vollständigen Coinbase-Träger umgelegt. Im atomaren Vergleich enthalten die getrennten Ankertransaktionen je eine modellierte PQ-Funding-Eingabe. Die Werte sind analytische Wire-Größen. Ein unabhängiger Serialisierungslauf ist Aufgabe von Phase 3.

| Profil pro Mitglied | A+B+C in B / WU / vB | Mit Setup in B / WU / vB |
|---|---:|---:|
| Selbständige Zahlungen, gemeinsamer Block, Archivbelege | 464,60 / 887,12 / 221,78 | **545,95 / 1.100,29 / 275,08** |
| Selbständige Zahlungen, gemeinsamer Block, direkter Rootzugriff | 453,08 / 875,60 / 218,90 | 534,43 / 1.088,77 / 272,20 |
| Atomare gemeinsame C, Archivbelege | 512,10 / 901,86 / 225,48 | 593,45 / 1.115,03 / 278,78 |
| Atomare gemeinsame C, direkter Rootzugriff | 501,60 / 891,36 / 222,86 | 582,95 / 1.104,53 / 276,16 |

Beim bevorzugten archivgestützten Einzelzahlungsprofil führen 50 zusammenhängende Positionen im untersuchten Beispiel zu 280,76 vB je Nutzer mit Setup. 50 alternierende Positionen führen zu 302,84 vB. Position 0 allein aus der ursprünglichen Gruppe benötigt 815,32 vB mit den ursprünglichen anteiligen Setup-/Ankerkosten. Die Einzelpfade und die Möglichkeit einer getrennten Bestätigung sind Teil der Sicherheits- und Verfügbarkeitsbetrachtung. [Wire-Layout und Szenarien](Phase2-Independent-Payments-2026-12-10.md) · [Atomarer Vergleich](../../02-Technical-Research/03-UTXO-Commitments/Phase2-Policy-Proofs-2026-12-10.md)

## Phase 3 · Reproduzierte Messung

Ein unabhängiger Decoder bestätigt 54.595 Rohbytes, 110.029 WU und insgesamt 27.508 vB für die vollständige 100er-Gruppe einschließlich Einrichtung und voller Coinbase-Zurechnung. Das ergibt je Zahlung 545,95 B, 1.100,29 WU und 275,08 vB. Position 0 separat benötigt 2.706,91 B, 3.261,25 WU und 815,32 vB mit ursprünglicher Umlage. Die Wire-Messung benutzt synthetische Skripte und Witnesses. [Messwerte](../../02-Technical-Research/10-Benchmarks/Results/Phase3-Wire-Size-2026-12-10.tsv) · [Extremwerte der Belegung](../../02-Technical-Research/10-Benchmarks/Results/Phase3-Occupancy-2026-12-10.tsv) · [Evidenz und Annahmen](Phase3-Validation-2026-12-10.md)

## Phase 5 · Gemessene eigenständige Zahlungen

Coinbase-Finanzierung aus zustehendem Ertrag, N=1, je 27 Transaktionen im modellierten A-/B-Block, zwei 32-B-Programmausgänge in C. Alle Zeilen enthalten die vollständigen Träger. Die Volumen entsprechen der tatsächlich serialisierten Wire-Darstellung. [Messprotokoll je Transaktion](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Solo-Measurement-2026-12-11.txt) · [Folgezahlungsprotokoll](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Followup-Test-2026-12-11.txt)

| Vorgang | Rohbytes | WU | vB |
|---|---:|---:|---:|
| Einzelzahlung, W=1, voller Archivbeleg inkl. Setup | 1.818 | 3.816 | 954 |
| Einzelzahlung, W=1, kompakt inkl. Setup | 1.754 | 3.752 | 938 |
| Einzelzahlung, W=1.024, voller Archivbeleg inkl. Setup | 2.138 | 4.136 | 1.034 |
| Einzelzahlung, W=1.024, kompakt inkl. Setup | 2.074 | 4.072 | 1.018 |
| Eigenständige Empfänger-/Rückgeld-Policies, W=4, erste Zahlung kompakt inkl. Setup | 1.818 | 3.816 | 954 |
| Beide Folgezahlungen, jeweils ab bereits erzeugtem UTXO, inkl. eigener A/B | 1.637 je | 3.200 je | 800 je |
| Gesamter Folgezahlungstest mit einmaligem Setup, sechs Ankern und drei C | 5.092 | 10.216 | 2.554 |

Die analytische Untergrenze von 351 vB gilt für vier gesonderte Transaktionen im Referenzformat. Die ECDSA-Schlüsselrekonstruktion ist eine eigenständige modellierte Variante. Beide Einordnungen stehen getrennt von den Messwerten. [Herleitung und Bewertung](Phase5-Solo-Costs-2026-12-11.md)
