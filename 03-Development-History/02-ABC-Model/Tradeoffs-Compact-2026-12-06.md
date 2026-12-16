## Modelle auf einen Blick

BIP Q-Day  |  Alle Modelle

Upgrade = Konsensänderung, nicht Wallet-Aufwand. Alle Vollmodelle benötigen neue Regeln; Favorit und Prototypen zuerst. Kein Sicherheitsnachweis.

| ID | Modell | Idee | Plus | Minus | Upgrade-Aufwand | Was muss Bitcoin neu können? |
| --- | --- | --- | --- | --- | --- | --- |
| V7 | HRK-OTS-W · Favorit | 2 aus 3; Zeitfenster; Sammelanker | Keine Reserve-UTXOs; günstige Anker | Wartezeit; Beweise sichern | Hoch | Historische Prüfung + Fenster + Zahlungsbindung + Schwelle |
| V7a | Direkter Anker · Prototyp | Wie Favorit, ohne OTS | Einfachere Beweise; kein Dienst | Eigene Gebühren | Hoch | Wie V7, ohne OTS-Beweispfad |
| V7b | Ein Faktor · Minimalmodell | 1 Geheimnis; 1 Anker; Zeitfenster | Weniger Logik und Daten | Keine Redundanz | Hoch | Historische Prüfung + Fenster + Zahlungsbindung |
| V8a | Nur Hash-Geheimnisse | Keine Referenzsignaturen | Weniger EC-Abhängigkeit; weniger Logik | Geheimnisverlust; Reveal-Risiko | Hoch | Historische Prüfung + Fenster + Zahlungsbindung |
| V1a | Nachweis-UTXO | C verbraucht Beweis-Outputs mit | Weniger Historienprüfung denkbar | Zusätzliche UTXOs; Herkunft prüfen | Mittel–hoch | Input-/Herkunfts- und Zahlungsbindung |
| V1 | Feste A/B/C-UTXOs | A und B aus festen Reserven | Eindeutige Referenzen; Einmaligkeit | Bis zu 20 Reserven; Gebühren | Hoch | Referenzspends + Blockabstand + Zahlungsbindung |
| V2a | Flexible Geheimnisreserve | Weitere Freigaben per Secret | Keine feste Zahl an Reserven | Kopierbarkeit; Vorrang ungeklärt | Hoch | Historie + Secret- und Vorrangregeln |
| V2b | Blockhöhenfenster | Je Fenster eigenes Geheimnis | Keine neuen gültigen Anker nach Fensterende | Wartezeit; Reorg; Zensur | Hoch | Historische Höhen + Fensterende + Tiefe |
| V3 | Hybrid mit Fallback | A→C; sonst A_F→B_F→C | Schneller Normalpfad; Reserve | Fallback-Trigger ungelöst | Sehr hoch | Zusätzlicher Zustand / Negativnachweis |
| V4 | Referenz-Wallet | Schlüssel statt festem UTXO | Keine langfristigen Reserven | Funding; Herkunftsnachweis | Hoch | Identitäts-, Historien- und Zahlungsbindung |
| V5a | HRK 1 aus 3 | Eine verdeckte Referenz reicht | Einfach; hohe Verfügbarkeit | Ein kompromittierter Faktor reicht | Hoch | Policy + Historie + Zahlungsbindung |
| V5b | HRK 2 aus 3 | Zwei verdeckte Referenzen | Ein Ausfall tolerierbar | Mehr Beweise; Vorrang offen | Hoch | Wie V5a + Schwellenprüfung |
| V6 | HRK-OTS | Freigaben gesammelt verankern | Gebühren teilen; keine Reserve-UTXOs | Beweisverlust; Priorität offen | Hoch | Merkle-/Historienbeweis + Zahlungsbindung |
| V8b | Post-Quantum-ZK | Kenntnisbeweis ohne Reveal | Geheimnis bleibt verborgen | Hohe Beweis-/Verifikationslast | Sehr hoch | Neuer PQ-ZK-Verifikator + Zahlungsbindung |
| R1 | Commit–Delay–Reveal | Bekannte Vorarbeit; verzögerter Reveal | Vergleich für zeitliche Sicherheit | Anderer Sicherheits-/Migrationspfad | Hoch–sehr hoch | Je nach Variante Historie / PQ-Pfad |

## Sicherheitsbausteine

BIP Q-Day  |  Sicherheitsbausteine

Teilweise = einzelne Bausteine heute nutzbar, aber die Q-Day-Bedingung ist nicht vollständig erzwingbar.

| ID | Baustein | Plus | Minus | Heute umsetzbar? | Was fehlt im Konsens? |
| --- | --- | --- | --- | --- | --- |
| B01 | Hash-Commitment | Bindet Zahlung und Secret | Reveal kopierbar | Teilweise | Zahlungs-/Kontextbindung |
| B02 | Feste Referenz-Outpoints | Eindeutige Referenz | Reserven; Sabotage | Teilweise | Verbrauch für C erzwingen |
| B03 | Nachweis-UTXO / Co-Spend | Weniger Archivbedarf | Herkunft nicht automatisch sicher | Teilweise | Input-/Herkunftsbindung |
| B04 | A/B in getrennten Blöcken | Zeitlicher Abstand | Allein kein Reveal-Schutz | Teilweise | Historische Höhen prüfen |
| B05 | B bindet Blockhash von A | Verknüpft Reihenfolge | Reorg kann B entwerten | Teilweise | Aktiven Block prüfen |
| B06 | Fenster + Mindesttiefe | Schließt späte Anker aus | Wartezeit; Reorg | Teilweise | Obergrenze + Tiefe |
| B07 | 2 aus 3 | Ein Ausfall tolerierbar | Zwei Beweise nötig | Teilweise | Unabhängige Secret-Indizes |
| B08 | Verdeckte Referenzen | Weniger Offenlegung | Backup; Wiederverwendung | Teilweise | Policy-Mitgliedschaft |
| B09 | OTS / Merkle-Batching | Geteilte Gebühren | Dienstverzug; Proof-Verlust | Teilweise | Historischen Proof prüfen |
| B10 | Direkte OP_RETURN-Anker | Einfacherer Proof | Eigene Gebühren | Teilweise | Historischen Proof prüfen |
| B11 | Erstes gültiges Commitment | Vorrang ohne Fenster denkbar | Globale Suche / DoS | Nein | Zustand oder Vorrangregel |
| B12 | 100 Jahre / Zwangsumzug | Langfristige Erneuerung | Zwang kann Coins sperren | Teilweise | Sicherer Migrationspfad |
| B13 | Hashkette / Merkle-Vorrat | Kompakte Vorfestlegung | Abhängige Secrets; Kopierbarkeit | Teilweise | Mitgliedschaft prüfen |
| B14 | Fee-Sponsor / flexible Gebühren | Weniger Vorfinanzierung | Change-/Fee-Manipulation | Teilweise | Erlaubte Änderungen definieren |
| B15 | Replay-Schutz | Bindung an konkreten Output | Kodierungsfehler | Teilweise | Bindungsumfang erzwingen |
| B16 | Fallback / Notfallpfad | Verfügbarkeit | Downgrade-Risiko | Teilweise | Sicheren Fallback erzwingen |
| B17 | Signaturfrei | Weniger EC-Abhängigkeit | Secret-Sicherheit entscheidend | Teilweise | Historische Autorisierung |
| B18 | PQ-ZK statt Reveal | Secret bleibt verborgen | Neue Kryptografie; Kosten | Nein | PQ-ZK-Verifikator |

## Bitcoin-Upgrades

BIP Q-Day  |  Bitcoin-Upgrades

Vorhanden = bestehende Regeln/Mechanismen; Software = kein eigener Konsenswechsel; Vorschlag = Aktivierung nicht vorausgesetzt.

| ID | Technik | Status | Nutzen | Grenze / offene Frage |
| --- | --- | --- | --- | --- |
| P01 | SHA256 / Hashlocks | Vorhanden | Secrets prüfen | Keine Historie / Zahlungsbindung |
| P02 | CLTV / CSV | Vorhanden | Mindestzeit / Alter | Keine historische Obergrenze |
| P03 | Taproot / Tapscript | Vorhanden | Scriptpfade / Merkle | EC-Keypath darf kein Bypass sein |
| P04 | OP_RETURN / OTS | Software | Anker und Proofs erzeugen | Keine Konsensprüfung der Policy |
| P05 | CTV (BIP119) | Vorschlag | Feste TX-Templates | Keine Historienprüfung |
| P06 | CSFS (BIP348) | Vorschlag | Nachrichtensignatur prüfen | Kein Schutz durch EC-Signatur allein |
| P07 | ANYPREVOUT / Eltoo | Vorschlag | Flexiblere TX-Bindung | Kein PQ-Schutz; Replay |
| P08 | OP_CAT / Introspektion | Vorschlag | Hashpfade / TX-Constraints | Keine aktive Historie allein |
| P09 | ANYONECANPAY / RBF / CPFP | Vorhanden | Gebührenflexibilität | Keine PQ-Zahlungsbindung |
| P10 | Kanonische Zahlungsbindung | Neu | Ziel, Betrag, Outpoint binden | Fee-Regeln festlegen |
| P11 | Aktiver Block + Inklusion | Neu | Historischen Anker prüfen | Proof-Limits; Pruning; Reorg |
| P12 | Fenster / Blockabstände | Neu | Zulässige Zeit erzwingen | Keine absolute Finalität |
| P13 | Policy / Secret / Schwelle | Neu | Richtige unabhängige Faktoren | Kanonische Proofs |
| P14 | Output ohne EC-Bypass | Neu | Nicht umgehbare Schutzregel | Migration / Softfork-Design offen |
| P15 | Fallback-Zustand / First-Index | Komplex neu | Vorrang / Fallback erzwingen | DoS; negative Historienaussagen |
| P16 | PQ-ZK / PQ-Signaturen | Komplex neu | Nicht-EC-Schutz | Neue Annahmen; Kosten |
| P17 | Wallet / PSBT / Relay / Reorg | Software | Erzeugen und sichern der Proofs | Keine Konsensänderung für sich |

## Quellen und Grenzen

BIP Q-Day  |  Quellen & Grenzen

Stand 06.12.2026 · Verdichtung der vorherigen Abwägungsmatrix; keine neue technische Validierung.

| ID | Quelle | Bezug | Fundstelle |
| --- | --- | --- | --- |
| S1 | Forschungsdokument v2.0, 06.12.2026 | Varianten V1–V8, Chronik D01–D23, Bindungsstränge und offene Fragen | BIP-Q-Day_Forschungsdokument_2026-12-06(1).pdf, S. 4–6, 9–11 |
| S2 | HRK-OTS-W Modellbeschreibung v1.0, 06.12.2026 | Aktueller Kandidat, Ablauf und Anforderungen | BIP-Q-Day_HRK-OTS-W_Modellbeschreibung_2026-12-06(1).pdf, S. 1–5 |
| S3 | Stewart et al. (2018) | Commit–Delay–Reveal als Prior Art; keine neue vollständige Auswertung | https://doi.org/10.1098/rsos.180410 |
| S4 | Ilie et al. (2020) | Speed-and-risk-configurable Defence; aus Projektquellen übernommen | https://opencryptology.org/2020/187 |
| S5 | Bitcoin BIPs / technische Grundlagen | Primärquelle für Vorschläge und bestehende Regeln | https://github.com/bitcoin/bips |
| S6 | Bitcoin Core | Konsens-/Script-Implementierung | https://github.com/bitcoin/bitcoin/blob/master/src/script/interpreter.cpp |
| S7 | OpenTimestamps | Off-chain Zeitnachweis und Aggregation | https://opentimestamps.org/ |
| S8 | CTV / CSFS | Vorschläge; kein Beleg einer Mainnet-Aktivierung | https://bitcoin.org/bip/119/ ; https://bitcoin.org/bip/348/ |
| S9 | Methodik | Qualitative redaktionelle Einschätzung; kein formaler Sicherheitsnachweis, kein Benchmark, keine vollständige Prior-Art-Recherche. | V7a/V7b und Prototyp-Priorisierung sind neu abgeleitete Arbeitsvorschläge, nicht frühere Entscheidungen. |
| S10 | Bedrohungsmodell | Angreifer kann klassische EC-Schlüssel berechnen; Hashbindungen und aktive Kettenhistorie bleiben hinreichend sicher. Keine absolute Reorg-Finalität. | Kein automatischer Schutz bestehender UTXOs; vor Bedrohung sicher migrieren. |
