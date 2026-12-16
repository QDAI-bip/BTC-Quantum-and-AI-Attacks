## Leseschlüssel

BIP Q-DAY  |  Technische Abwägungsmatrix

Arbeitsstand 06.12.2026 • Qualitative Bewertung, keine formale Verifikation

| Thema | Einordnung | Begründung / Leseschlüssel |
| --- | --- | --- |
| Leitentscheidung | V7 HRK-OTS-W | Vollmodell mit zwei Freigaben, historischen Ankern, geschlossenen Fenstern; bedingt sicher, nicht implementiert. |
| Einfachster Prototyp | V7b → V7a → V7 | Erst ein Secret, direkter Anchor und Fenster; dann zwei unabhängige Faktoren und schließlich OTS. Vereinfachung ist redaktioneller Vorschlag. |
| Alternativer Minimalpfad | V1a Nachweis-UTXO | Prüfen, ob zwingender Co-Spend plus Herkunft/Payment-Constraints die historische Beweislogik ersetzen kann; nicht als gelöst behandeln. |
| Interessante Reduktion | V8a signaturfrei | Falls historische hashbasierte Autorisierung allein genügt, HRK-Nachrichtensignaturen streichen; unabhängige Secrets beibehalten. |
| Schwierigster Zweig | V3 Hybrid / V8b ZK | V3 negativer Fallback-Trigger; V8b neuer Beweisverifikator. Nicht für ersten Prototyp priorisieren. |
| Aufwand 0 | Vorhanden | Bestehende Konsensprimitive; kein neuer Konsens erforderlich für diese isolierte Funktion. |
| Aufwand 1 | Wallet/Tooling/Policy | Keine neue Ausgaberegel; Prototyp oder Relay/Wallet-Implementierung. |
| Aufwand 2 | Script-Erweiterung | Begrenzte neue Opcode-/Introspektions-/Template-Funktion; Aktivierung erforderlich, sofern nicht vorhanden. |
| Aufwand 3 | Neuer Konsenspfad | Historischer aktiver Blockkontext und/oder integrierte neue Ausgaberegel; Softfork-Design prüfen. |
| Aufwand 4 | Komplexe Zustandslogik / Forschung | Negative Historienprüfung, neuer Zustandsmechanismus oder neues Beweissystem. Keine Zeit- oder Erfolgsprognose. |
| Wichtige Grenze | Kein Gesamtmodell heute nachgewiesen | Ein Commit oder OTS-Beweis lässt sich bereits erzeugen, die verpflichtende Prüfung durch sämtliche validierenden Nodes nicht. |
| Sicherheitsannahme | EC gebrochen; Hash + Kette intakt | Keine absolute Sicherheit; alte UTXOs nicht automatisch geschützt. Insbesondere EC-Keypath darf kein Bypass sein. |
| Lesereihenfolge | Modelle → Bausteine → Protokoll → Quellen | Alle V1–V8 des Forschungsdokuments einschließlich Untervarianten; R1 ist externe Vergleichsreferenz. |

## Modelle

01  |  Modelle und Alternativen

V1–V8 gemäß Forschungsdokument; Untervarianten und Vergleichsmodell separat gekennzeichnet.

| ID | Modell | Funktionsweise | Pro | Contra / offene Risiken | On-chain Aufwand | Betriebsaufwand | Schutz bei EC-Bruch | Konsensaufwand | Notwendige Protokolländerung | Was schon heute geht | Einordnung | Herkunft |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | A/B/C – feste Referenz-UTXOs | Zwei vorher reservierte Outpoints, A und B getrennt bestätigt; C bindet Zahlung. | Eindeutige Referenzen; Einmaligkeit; zeitlicher Vorlauf. | Bis zu 20 Reserve-UTXOs; Dust, Gebühren, Sabotage durch Verbrauch; Offenlegung. | 2+ C; viele Reserven | Hoch | Bedingt; feste Outpoints allein reichen nicht | 3 – neu | Historische Prüfung der Referenzspends, Blockabstand, Zahlungsbindung; kein Signatur-Bypass. | CSV/CLTV, Hashlocks und UTXO-Einmaligkeit bereits nutzbar. | Alternativmodell | D01–D04 |
| V1a | Nachweis-UTXO / zwingender Co-Spend | A/B erzeugen Beweis-Outputs, die C mitverbraucht. | Lokaler UTXO-Zustand statt globaler Historiensuche denkbar; Einmaligkeit. | Mehr UTXOs; falsche Nachweis-Outputs; Bindung an U und C nicht automatisch. | 2+ C; Nachweis-UTXOs | Mittel | Bedingt; Herkunft und Zahlung müssen erzwungen werden | 2–3 – neu | Co-Spend-/Outpoint-/Herkunftsbindung; ggf. Blockalter; Zahlung prüfen. | CSV auf Nachweisinput; Co-Spend heute konstruierbar, nicht allgemein erzwingbar. | Prioritärer Minimalpfad zur Prüfung | D01, D04 |
| V2a | Erweiterbare Geheimnisreserve | Neue A/B-Autorisierungen statt endlicher fester UTXO-Liste. | Weniger Vorfinanzierung; flexible Anzahl von Freigaben. | Offengelegte Geheimnisse kopierbar; kein sicherer Vorrang ohne Zusatzregel. | 1–2+ C; abhängig vom Design | Mittel | Unzureichend allein | 3 – neu | Geheimnis-/Policybindung, Historienbeweis, Replay- und Vorrangregel. | Hashlocks und Off-chain-Ableitung. | Baustein; nicht isoliert einsetzen | D03, D05, D07 |
| V2b | Blockhöhenfenster / Geheimnis je Fenster | Vorab gebundene Geheimnisse; Einschreibung nur im Fenster; Reveal nach Ende + Tiefe. | Schließt nachträgliche Einschreibungen mit enthülltem Geheimnis aus; kein globaler First-Index nötig. | Wartezeit; Verlust bei verpassten Fenstern; Reorg; früh kompromittierte Geheimnisse. | Wie Basismodell; keine eigenen UTXOs nötig | Mittel | Bedingt; Geheimnisse bis Fensterschluss geheim | 3 – neu | Konsensprüfung von Einschreibungs-Höhen, Obergrenze und Tiefe; Policybindung. | CLTV nur Untergrenze; Merkle-Vorbereitung off-chain. | Tragender Baustein | D05, D07, D23 |
| V3 | Hybrid A→C / A_F→B_F→C | Eine von zwei festen Referenzen genügt; nach Verbrauch beider zweistufiger Fallback. | Normalpfad nur eine Freigabe; Reserve gegen Blockade. | Negative Bedingung 'beide verbraucht ohne nutzbare Freigabe' schwierig; Downgrade-Angriff. | 1+C primär; 2+C Fallback | Hoch | Offen; Fallback darf Schutz nicht aushebeln | 4 – neu | Historische oder explizite Zustandsprüfung, Fallback-Trigger, gemeinsame Zahlungsbindung. | Reservierung, Hashes, Timelocks heute möglich. | Zurückgestellt; Trigger ungelöst | D08–D11 |
| V4 | Referenz-Wallet statt fixer UTXOs | Vorab gebundene Schlüsselidentität + Geheimnis; A erst bei Bedarf finanziert. | Keine langfristig reservierten Outputs; flexible A-Transaktion. | Funding/Relay/Zensur; Herkunftsnachweis; Schlüsselbruch allein darf nicht genügen. | 1–2+C; Funding ggf. zusätzlich | Mittel | Bedingt; Geheimnis + historische Bindung nötig | 3 – neu | Nachweis Referenzidentität, historische A-Verifikation und Bindung an C. | Normale TX, Hash-Commitments, BIP322 off-chain. | Alternative ohne Reserven | D13–D14 |
| V5a | HRK 1-aus-3 | Eine verdeckte Referenzidentität mit Geheimnis reicht; Nachrichtenfreigabe kann verankert werden. | Hohe Verfügbarkeit; Referenzschlüssel ohne Guthaben. | Ein kompromittierter Faktor genügt; Reveal-/Vorrangproblem ohne Fenster. | 1+ C; ggf. Sponsor | Mittel | Unzureichend ohne Zeit-/Vorrangregel | 3 – neu | Policy-Mitgliedschaft, Nachrichtenprüfung (falls erforderlich), Historien- und Zahlungsbindung. | Schlüssel/Geheimnisse, Nachrichten und Verankerung off-chain. | Verfügbarkeitsvariante | D16–D19 |
| V5b | HRK 2-aus-3 | Zwei verschiedene verdeckte Referenzen; dritte Reserve; eigene BTC nicht nötig. | Unabhängige Faktoren; ein Verlust tolerierbar; weniger UTXO-Last. | Zwei Freigaben nötig; Korrelation der Secrets; ohne Fenster keine sichere zeitliche Priorität. | 1–2+ C; ggf. Sponsor | Mittel | Bedingt; keine Sicherheit durch klassische Signatur allein | 3 – neu | Wie V5a plus Schwelle, Distinktheit, Vorrang-/Fensterregel. | Merkle-Policy und Commitments off-chain. | Baustein des Favoriten | D16–D19 |
| V6 | HRK-OTS | Gebündelte Drittverankerung von HRK-Commitments; C enthält Beweispfade. | Geringe marginale Gebühren; keine Referenz-UTXOs; verdeckte Bindungen. | OTS-Verfügbarkeit/Proof-Verlust; Beweisgröße; OTS beweist nicht erstes Commitment. | Geteilte Anchor-TX + C | Mittel | Bedingt; OTS allein verhindert keine späteren konkurrierenden Commits | 3 – neu | Kanonischer bounded Merkle-/TX-Beweis, aktive Kette, Auszahlungsbindung; Vorrangregel. | OTS und lokale Beweisprüfung bereits möglich. | Baustein des Favoriten | D20–D22 |
| V7 | HRK-OTS-W (2-aus-3) | Zwei unabhängige Freigaben in getrennten Blöcken eines vorab gebundenen Fensters; C nach Schließung + Tiefe. | Keine Referenz-UTXOs; gebündelte Gebühren; klare historische Zulässigkeit; Ziel erst bei Zahlung. | Wartezeit, Proof-Backup, C-Witness-Kosten, Reorg; mehrere legitime Commits im Fenster; frühe Kompromittierung. | 2 getrennte Anchor-Blöcke + C | Hoch | Bedingt; stärkster ausgearbeiteter Kandidat, kein Beweis | 3 – neu | Neue Ausgaberegel: Policy/Schwelle, Secret-/TX-Bindung, aktive Kette, Fenster und Tiefe; ggf. Nachrichtensignatur. | OTS, SHA256, Wallet-Prototyp, Merkle-Strukturen, CLTV als Teilbaustein. | Bevorzugtes Vollmodell | D10, D20–D23 |
| V7a | Direkter Anchor statt OTS | V7 mit eigenen OP_RETURN-Commitments statt Aggregationsdienst. | Einfacherer Proof-Parser; kein externer Dienst; leichter Regtest. | Eigene Gebühren; weniger Skalierung; Timing/Zensur bleiben. | 2 Anchor-TX + C | Mittel | Wie V7 bei gleichen Regeln | 3 – neu | Historischer TX-/Merkle-Beweis, Fenster, Policy, C-Bindung; kein OTS-Baum nötig. | OP_RETURN-Commitments heute möglich. | Empfohlener erster Prototyp (Ableitung) | D20–D23 / abgeleitet |
| V7b | Ein Faktor / ein Anchor / Fenster | Reduzierte V7-Variante mit einem vorab gebundenen Geheimnis und einem historischen Anchor. | Minimaler Proof und wenige Transaktionen; guter Test der Kernidee. | Kein zweiter unabhängiger Freigabefaktor; Verlust oder Kompromittierung kritisch. | 1 Anchor-TX + C | Niedrig–mittel | Bedingt; schwächer als 2-aus-3 | 3 – neu | Zahlungsbindung, aktiver Block, Fensterende/Tiefe, Secret-Bindung; keine Schwellenlogik. | Hashing, Anchoring, Beweiserzeugung off-chain. | Minimaler Regtest (Ableitung) | V2b/V7 / abgeleitet |
| V8a | Signaturfreier Hashpfad | Verdeckte Secrets und historisch verankerte Zahlungs-Commitments ersetzen HRK-Signaturen. | Weniger Abhängigkeit von secp256k1; kein CSFS nötig; einfachere Sicherheitsannahme. | Secret-Verwaltung; Reveal kopierbar ohne geschlossenes Fenster; kein Identitätsbeweis über Besitz hinaus. | 1–2 Anchor + C | Mittel | Bedingt; nur mit nicht umgehbarer historischer Zahlungsbindung | 3 – neu | Hash-/Merkle-Policy, Fenster, aktive Kette, C-Bindung; sichere Output-Konstruktion. | Hashlocks heute; vollständiger Nachweis nicht. | Prioritär als Vereinfachung prüfen | D15, D17 |
| V8b | Post-Quantum-ZK-Nachweis | Kenntnis und Zahlungsbindung beweisen ohne Geheimnis offenzulegen. | Kein Secret-Reveal; potenziell weniger wiederverwendbare Daten. | Beweissystem, PQ-Annahmen, Proof-Größe und Verifikation; sehr hoher Forschungsaufwand. | Designabhängig | Sehr hoch | Offen; abhängig vom Beweissystem | 4 – neu | PQ-ZK-Verifikation im Konsens; Transaktionsbindung; ggf. Historienregeln. | Off-chain-Prototyp denkbar. | Langfristige Forschung | D15, D17 |
| R1 | Commit–Delay–Reveal (Vergleich) | Historische Vorarbeit: Commitment, Wartezeit, Reveal mit eigenem sicheren Ausgabepfad. | Bekannte Forschungsgrundlage; Vergleich für Timing und Bedrohungsmodell. | Nicht identisch mit V7; Schutz abhängig von konkreter Variante und PQ-Pfad. | Designabhängig | Hoch | Bedingt; Originalmodell prüfen | 3–4 – neu | Je nach Variante historische Prüfung / PQ-Signatur / Migrationsregeln. | Commitment und Timelocks als Bausteine. | Prior Art; kein eigenes Modell | L1/L2 |

## Bausteine

02  |  Kombinierbare Sicherheitsbausteine

Einzelne Maßnahmen sind keine selbständigen vollständigen Ausgabemodelle.

| ID | Baustein | Modelle | Pro | Contra / Grenzen | Heute möglich | Zusätzlicher Konsensbedarf | Prüfpriorität | Herkunft |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B01 | Hash-Commitment / Domain Separation | Alle | Bindet Secret, U, Zahlung, Fenster und Referenzindex eindeutig. | Kopierbar nach Reveal; Kodierung/Hashwahl wichtig. | Heute off-chain; Hashlocks on-chain | Zahlungsdaten und historischen Kontext konsensseitig binden | Hoch | D10 |
| B02 | Feste Referenz-Outpoints | V1/V3 | Eindeutige Referenz; einmal verbrauchbar. | Reserve-UTXOs; Gebühren; Sabotage. | Heute UTXO-Mechanik | Referenzverbrauch als zwingende Bedingung von C | Mittel | D01–D04 |
| B03 | Nachweis-UTXO / Co-Spend | V1a | Kann Archivzugriff vermeiden. | Herkunft/Co-Spend nicht allgemein durch Script erzwungen. | Heute gemeinsame Inputs, CSV | Neue Input-/Outpoint-Bindung und ggf. Herkunft | Hoch | D01, D04 |
| B04 | Getrennte Blöcke A/B | V1/V3/V7 | Zeitlicher Abstand; unabhängige Einschreibungen. | Allein kein Schutz vor späterem Reveal-Angriff; Wartezeit. | Wallet kann abwarten; CSV begrenzt nutzbar | Höhenbeweis und Vergleich erzwingen | Mittel | D05, D22 |
| B05 | B bindet Blockhash von A | V7 optional | Verknüpft Reihenfolge und Kette. | Reorg kann B entwerten; kein Ersatz für aktive Kette. | Off-chain Commitment | Aktiven Block und B→A-Bindung prüfen | Mittel | D22 |
| B06 | Fenster + Mindesttiefe | V2b/V7/V8a | Keine nachträgliche Autorisierung mit enthülltem Secret im geschlossenen Fenster. | Reorg, Wartezeit, Verlust bei Zensur; keine absolute Finalität. | CLTV/CSV nur Mindestzeit; Wallet-Wartezeit | Historische Obergrenze und aktive Kettentiefe | Hoch | D23 |
| B07 | 2-aus-3 statt 1-aus-3 | V5/V7 | Ein Ausfall toleriert; zwei unabhängige Faktoren erforderlich. | Mehr Proofs; 2 kompromittierte Faktoren reichen; gleiche Master-Seeds problematisch. | Klassisches Multisig heute; anderes Bedrohungsmodell | Distinkte Secret-/Policy-Mitgliedschaft verifizieren | Hoch | D18–D21 |
| B08 | Verdeckte Referenzen | V4–V7 | Weniger Vorab-Offenlegung; kein Referenzguthaben. | Backup und Wiederverwendung; Signaturen bei Schlüsselbruch kein eigenständiger Schutz. | Hash-/Merkle-Commitments off-chain | Mitgliedschaft und korrekte Freigabe nachweisen | Hoch | D13–D19 |
| B09 | OTS / Merkle-Batching | V6/V7 | Gebühren teilen, wenig zusätzliche UTXO-Last. | Dienstverzug, Beweisverlust; zwei Blöcke brauchen zwei Anker. | OTS heute als Zeitnachweis | Beschränkter konsensfähiger Parser + aktive Kette | Mittel | D20–D22 |
| B10 | Direkte OP_RETURN-Verankerung | V7a | Keine OTS-Abhängigkeit, einfacherer Nachweis. | Eigene Gebühren; Policy-/Relay-Regeln. | Heute möglich | Inklusions- und Zahlungskontrolle | Hoch | Ableitung V6 |
| B11 | Erstes gültiges Commitment | V2/V3 (früher) | Potenzielle Priorität auch ohne festes Fenster. | Negative Historienaussage; Index/DoS; Reorg und Gleichstand. | Off-chain Suche nur Hinweis | Konsenszustand/Index oder anderer nachweisbarer Vorrang | Niedrig | D05, D12 |
| B12 | 100-Jahres-Vorrat / Zwangsumzug | V2 | Langfristige Planung und Erneuerung. | Zwangsumzug kann sperren; künftige Empfänger unbekannt; Backup. | Wallet-Erinnerung, Merkle-Vorrat und CLTV | Erzwungene Migration nur über eigenständigen sicheren Pfad | Niedrig | D05–D07 |
| B13 | Hashkette / Merkle-Vorrat | V2/V7/V8 | Viele Secrets kompakt vorbinden; Off-chain Ableitung. | Hashkettenrichtung kritisch; Entdeckung eines Werts kann andere freilegen; Kopierbarkeit. | Heute Off-chain; SHA256 Script | Kanonische Mitgliedschaft bei vielen Pfaden | Hoch | D15, D23 |
| B14 | Fee-Flexibilität / Sponsor | Alle | Zielbindung ohne unnötige Fixierung des Fee-Inputs möglich. | RBF-/CPFP-Pinning, manipulierte Change-Outputs; keine freie Gebührenänderung ohne Regeln. | CPFP, RBF, ANYONECANPAY (Signaturen) heute | Sichere Definition erlaubter Änderungen der Zahlung | Hoch | D10 / Projekt |
| B15 | Replay-Schutz | Alle | Commitment an geschützten Outpoint, Policy und Zahlung bindet einmalige Ausgabe. | Fehler bei Serialisierung, Fork-/Kontextbindung, Batch-Spends. | UTXO-Einmaligkeit; off-chain Kodierung | Konsensprüfung des exakten Bindungsumfangs | Hoch | D10 |
| B16 | Fallback / Notfallpfad | V3/V7 | Erhalt der Verfügbarkeit bei verlorenen Faktoren. | Downgrade-Angriff bei schwächerem Fallback; V3 Trigger offen. | Wallet-Reserve; klassische Timelocks | Nicht umgehbare Alternativbedingungen; ggf. expliziter Zustand | Hoch | D08–D11 |
| B17 | Signaturfrei statt HRK-Signatur | V8a | Weniger Konsensbausteine und keine Abhängigkeit von EC-Signatur-Unfälschbarkeit. | Secret allein muss stark und unabhängig sein; exakte Transaktionsbindung zwingend. | Hashlocks/Hashing | Konsensfähige historische Autorisierung | Hoch | D15, D17 |
| B18 | PQ-ZK statt Reveal | V8b | Secret bleibt verborgen. | Neue kryptographische Annahmen, Verifikationslast. | Off-chain Forschung | PQ-ZK-Verifikator und öffentliche Inputs definieren | Niedrig | D15, D17 |

## Protokoll

03  |  Bitcoin-Protokoll und Implementierung

Aufwandsstufen 0–4 siehe Leseschlüssel. Vorschläge nicht als Mainnet-aktiv vorausgesetzt.

| ID | Primitive / Änderung | Status | Aufwand | Nutzen | Grenzen / notwendige Prüfungen | Betroffene Modelle | Quelle |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P01 | SHA256 / HASH256 / Hashlocks | Aktiv | 0 – vorhanden | Prüfen einfacher Preimages; Commitments off-chain. | Keine automatische Zahlungskontrolle oder Historienprüfung. | V1–V8 | https://developer.bitcoin.org/reference/transactions.html |
| P02 | CLTV / CSV (BIP65/68/112) | Aktiv | 0 – vorhanden | Mindestzeit / Mindestalter eines Inputs. | Keine obere Einschreibungsgrenze, kein beliebiger historischer Blocknachweis. | V1/V1a/V2/V7 | https://bitcoin.org/bip/65/ ; https://github.com/bitcoin/bips/blob/master/bip-0112.mediawiki |
| P03 | Taproot / Tapscript (BIP341/342) | Aktiv | 0 – vorhanden | Scriptpfade, Schnorr, Merkle-Struktur; denkbarer Upgrade-Anknüpfungspunkt. | EC-Keypath darf keinen Bypass bilden; NUMS allein ist bei DLP-Bruch kein Schutz. | Alle | https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki |
| P04 | OP_RETURN, OTS, Wallet-Proofs | Heute verfügbar | 1 – Wallet/Tooling | Anker veröffentlichen; Nachweise außerhalb des Konsenses prüfen. | Bitcoin Nodes erzwingen dadurch keine Q-Day-Policy. | V4–V7 | https://opentimestamps.org/ |
| P05 | CTV (BIP119) | Vorschlag; nicht als aktiv vorausgesetzt | 2 – Script-Erweiterung | Bindet vordefinierte TX-Templates; für feste Co-Spend-/Zahlungskonstruktionen untersuchen. | Dynamisches Ziel, historischer Blocknachweis und beliebige Inputs nicht automatisch gelöst. | V1a/V3/V7 | https://bitcoin.org/bip/119/ |
| P06 | CSFS (BIP348) | Vorschlag; nicht als aktiv vorausgesetzt | 2 – Script-Erweiterung | Prüft Nachrichtensignatur auf Stack. | Klassische Signatur bei EC-Bruch fälschbar; keine historische Prüfung. | V4–V7 (optional) | https://bitcoin.org/bip/348/ |
| P07 | ANYPREVOUT (BIP118) / Eltoo | Vorschlag; nicht als aktiv vorausgesetzt | 2 – Script/Sighash | Flexible Bindung bestimmter Signaturen und State-Replacement. | Keine PQ-Sicherheit; lockere Outpoint-Bindung muss Replay-Regeln respektieren. | V3 (optional) | https://github.com/bitcoin/bips/blob/master/bip-0118.mediawiki |
| P08 | OP_CAT (BIP347) / Introspektion | Vorschlag; nicht als aktiv vorausgesetzt | 2 – Script-Erweiterung | Hashpfade/Serialisierung oder TX-Constraints erleichtern; konkretes Design prüfen. | Allein kein Zugriff auf aktive historische Blockwurzel und keine sichere Gesamtpolicy. | V1a/V2/V7/V8a | https://github.com/bitcoin/bips/blob/master/bip-0347.mediawiki |
| P09 | ANYONECANPAY / RBF / CPFP | Heute verfügbar | 0–1 – vorhanden/Policy | Gebühren- und Input-Flexibilität, wenn Sighash und Policy geeignet. | Keine neue PQ-Zahlungsbindung; Sponsor-/Change-Regeln gesondert definieren. | Alle | https://developer.bitcoin.org/reference/transactions.html |
| P10 | Kanonische Zahlungsbindung | Neu für diesen Entwurf | 3 – neuer Konsenspfad | C-Digest mit U, Outputs, Beträgen, Policy/Version; zulässige Fee-Änderungen definieren. | Ohne Bindung kann Reveal die Auszahlung nicht sichern. | Alle historischen Modelle | Projekt: D10 |
| P11 | Aktiver Block + historische Inklusion | Neu für diesen Entwurf | 3 – neuer Konsenspfad | Begrenzte TX-/Merkle-Beweise gegen aktive Header prüfen, auch bei Pruning; Output-Commitment statt nur Witness beachten. | Keine globale Historienabfrage im heutigen Script; kanonische Proofs, Reorg-/Cache-Regeln nötig. | V1/V4/V6/V7/V8a | Projekt: D20–D23 |
| P12 | Fenster-/Abstandsprüfung | Neu für diesen Entwurf | 3 – neuer Konsenspfad | Zulässige Anchor-Höhe, Reihenfolge, Fensterende + Tiefe erzwingen. | Kein Ersatz für Geheimhaltung vor Fensterschluss; Reorg-Risiko bleibt. | V2b/V7/V8a | Projekt: D23 |
| P13 | Policy-/Secret-/Schwellenprüfung | Neu als integrierte Regel | 2–3 – Script/Konsens | Kanonische Mitgliedschaft, unabhängige Indizes, Secrets und Schwelle. | Keine reine klassische Multisig-Ersatzbehauptung; Aufwand begrenzen. | V5–V8 | Projekt: D16–D23 |
| P14 | Nicht umgehbarer Output-Typ | Neu für diesen Entwurf | 3 – neuer Konsenspfad | Neue Witness-Version oder geeignete Softfork-Konstruktion ohne EC-Bypass. | Alte UTXOs nicht automatisch geschützt; Aktivierung/Migration separat. Softfork-Entwurf noch nicht bewiesen. | Alle Vollmodelle | Projekt: Modellbeschreibung S. 5 |
| P15 | Expliziter Fallback-Zustand / First-Index | Neu, ungelöst | 4 – Zustandslogik | Sicheres Verbrauchs-/Prioritätsmodell, ohne unbeschränkte Suche. | DoS, Konsenszustand, Reorg, Downgrade; Negativbeweise schwierig. | V3/V2a | Projekt: D08–D12 |
| P16 | PQ-ZK / PQ-Signaturen | Designabhängig | 4 – Forschung | Nicht-EC-basierte Ausgaben oder Kenntnisbeweise. | Neue Annahmen, Ressourcenlimits; kein Ersatz für historische Regeln wenn diese gefordert. | V8b/R1 | Projekt: D15/D17 |
| P17 | Wallet, PSBT, Descriptor, Relay, Reorg | Implementierung nach Regelentwurf | 1 – Implementierung | Erstellen/Backup der Proofs, Fee-Bumping, Fehlerbehandlung, Interoperabilität. | Nicht mit Konsensänderung verwechseln; Relay ggf. separat ändern. | Alle | Projekt: Modellbeschreibung S. 5 |

## Quellen

04  |  Quellen, Annahmen und Grenzen

Projektinterne Dokumente und technische Referenzen; keine vollständige Neuheitsprüfung.

| ID | Quelle / Thema | Bezug | Fundstelle / Anmerkung |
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
