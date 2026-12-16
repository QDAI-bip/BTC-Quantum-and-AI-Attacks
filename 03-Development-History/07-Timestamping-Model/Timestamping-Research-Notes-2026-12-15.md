# BIP Q-Day – Forschungsübergabe
**Stand: 15. Dezember 2026 | Bezug: Astra 6.3 / Codex und anschließende Diskussion**

## 1. Ziel und aktueller Forschungsfavorit

Bitcoin-intrinsischer Schutz vor unberechtigter Ausgabe bei kompromittierter klassischer Signaturkryptografie. Der reguläre Ausgabepfad kombiniert eine klassische Bitcoin-Signatur mit einem unabhängigen, zeitgebundenen zweiten Faktor. Keine externe Vertrauensinstanz für die Gültigkeit einer Ausgabe.

Das bisherige A/C-Modell wird beibehalten, aber die **Funktion von A wird von einer eigenständigen Transaktion entkoppelt**:

- **U:** Bereits beim Empfang kryptografische Bindung an einen Vorrat blockhöhengebundener Geheimnisse. Die spätere Zahlungsabsicht muss noch nicht bekannt sein.
- **A:** Historische Vorabfestlegung, welche das für die betreffende Periode gültige Geheimnis mit der konkreten Zahlungsabsicht für C verbindet. Primär als OP_RETURN-Eintrag einer ohnehin stattfindenden Transaktion; alternativ als eigene Hilfstransaktion.
- **C:** Eigentliche Ausgabe nach Abschluss des Autorisierungsfensters. Die Nodes müssen die klassische Signatur, die Berechtigung des offengelegten Geheimnisses und die frühere, zur konkreten Zahlung passende Autorisierung prüfen.

A und C können finanziell unabhängig sein; C muss keinen Output von A verbrauchen. Das Geheimnis selbst wird nicht in OP_RETURN veröffentlicht, sondern nur das Commitment. Die zeitliche Ordnung der Blockchain bleibt wesentlicher Teil des Sicherheitsmodells.

## 2. Timestamping: OP_RETURN als bevorzugter Träger

Astra 6.3 untersuchte OP_RETURN, Witness-Anhänge und Coinbase-Verankerungen. Wir priorisieren OP_RETURN, da der Datenträger bereits existiert und weder eine spezielle Miner-Infrastruktur noch einen neuen Transaktionstyp beim Träger benötigt.

- Primär: Commitment in einer ohnehin stattfindenden eigenen oder kooperativ bereitgestellten fremden Transaktion.
- Fallback: eigene Transaktion A mit OP_RETURN, falls kein geeigneter Träger rechtzeitig verfügbar ist.
- Ein fremder Transaktionsersteller muss kooperieren; seine Transaktion kann nicht ohne Weiteres nachträglich verändert werden. Die Wallet prüft die tatsächliche Bestätigung selbst. Der Dritte beeinflusst die Verfügbarkeit, soll aber keine zusätzliche Ausgabeberechtigung erhalten.
- OpenTimestamps ist ein existierendes Beispiel für Bitcoin-basiertes Timestamping. Seine gebündelten Nachweise sind nicht automatisch mit dem vorgeschlagenen Konsensmodell kompatibel.
- Witness- und Coinbase-Varianten bleiben nachrangige Forschungsoptionen. Die Coinbase-Bündelung spart im neueren Astra-Modell nur weitere 13 vB gegenüber dem Einzelanker (282 statt 295 vB) und erhöht die Koordinierungsanforderungen.

## 3. Neue Prioritäten und kurze Autorisierungsfenster

Sicherheit zuerst, dann einfache und möglichst geringe Konsensänderungen sowie praktische Umsetzbarkeit. Das bisherige Größenlimit von 300 vB wird auf **500 vB für den vollständigen regulären Ausgabevorgang** gelockert. 300 vB bleiben ein Optimierungsziel. Beim Mitnutzen einer ohnehin stattfindenden Transaktion sind die marginal zurechenbaren Daten separat von der vollständigen Trägertransaktion zu bilanzieren.

Bevorzugte neue Arbeitshypothese: **Geheimniswechsel alle drei Blöcke** (im Mittel 30 Minuten), anstelle der langen Fenster bisheriger Astra-Modelle. Ziel sind kürzere Wartezeiten vor der Veröffentlichung von C und geringer zusätzlicher Node-Speicher.

Astra errechnete am 13.12. bei 648 vorzuhaltenden Blöcken und maximal 8.192 Einträgen zu 64 B je Block rund 324 MiB Rohpuffer. Unter denselben Annahmen entsprechen drei Blöcke 1,5 MiB, zwölf Blöcke 6 MiB. Das tatsächliche Aufbewahrungsfenster hängt auch von der Gültigkeitsdauer von C ab; es ist nicht automatisch mit der Dreiblöcke-Periode identisch.

**Reorganisationen werden auf ausdrücklichen Wunsch in diesem Forschungsdurchgang ausgeklammert.** Das ist eine Arbeitsannahme, kein Nachweis der Sicherheit unter realen Reorg-Bedingungen.

## 4. Lebensdauer und Nachweisgröße

Ziel: mindestens 100 Jahre reguläre Ausgebbarkeit ohne regelmäßige On-Chain-Erneuerung. Bei durchschnittlich 144 Blöcken pro Tag und einem Geheimnis je drei Blöcke ergeben sich etwa 1.752.000 Perioden in 100 Jahren (365 Tage/Jahr). Ein gewöhnlicher binärer Merkle-Baum benötigt dafür 21 Ebenen; seine Wurzel kann 32 B groß bleiben. Der Zugehörigkeitsnachweis benötigt in diesem Beispiel 21 × 32 B = 672 B bzw. 168 vB bei vollständiger Unterbringung im Witness. Das Geheimnis selbst und weitere Protokollfelder kommen hinzu. Die konkrete sichere Konstruktion, Erzeugungs- und Wiederherstellungskosten der Wallet sowie kompaktere Hashverfahren sind zu prüfen.

| Größenvergleich (1 Input, 2 Outputs) | vB | Einordnung |
|---|---:|---|
| Taproot-Referenz | 154 | Astra, 13.12. |
| Älterer Astra-Zeitpfad mit mitgenutztem OP_RETURN | 205 | Bedingter Modellwert, 13.12. |
| Neuerer H5-Zeitpfad mit Coinbase-Einzelanker | 295 | Astra, 14.12. |
| Neuerer H5-Zeitpfad mit Coinbase-Vierergruppe | 282 | Nur bei vier erfolgreichen Einlösungen |
| Neuerer H5-Zeitpfad mit eigenständiger Anmeldung | 417 | Klassisch finanzierte A; Astra, 14.12. |
| Neuerer H5-Zeitpfad mit mitgenutztem OP_RETURN | ca. 294 | Abgeleitet: 251 vB C + 43 vB OP_RETURN; keine validierte Gesamtbilanz |
| Einfaches Merkle-Beispiel, 100 Jahre / 3 Blöcke, mitgenutzter OP_RETURN | ca. 373 | 154 + 168 + 8 + 43 vB; ohne weitere Felder/Kodierung |

Die Zahlen unterschiedlicher Astra-Modelle sind nicht direkt übertragbar. Insbesondere belegen 417 vB nicht, dass die neue Dreiblöcke-/100-Jahre-Variante einschließlich quantenresistent finanzierter eigener A unter 500 vB bleibt. Auch beim Merkle-Baum-Beispiel ist die Fallback-Bilanz gesondert zu prüfen.

## 5. Langfristige Reserve und Vererbbarkeit

Nutzeranforderung: Bitcoins dürfen nach Ablauf der 100 Jahre nicht dauerhaft gesperrt sein. Auch Erben oder spätere Finder einer rechtmäßig verfügbaren Wallet sollen sie ohne den abgelaufenen Geheimniskalender ausgeben können.

Bevorzugter Diskussionsvorschlag: unabhängiger postquantenresistenter Reservepfad, dessen Schlüssel aus dem Wallet-Seed wiederherstellbar ist und dessen Berechtigung bereits beim Empfang festgelegt wird. Ein solcher Pfad benötigt kein periodengebundenes Geheimnis. Eine bloße klassische Signatur nach Ablauf würde den Quantenschutz aufheben und wird daher nicht bevorzugt. Für den seltenen Reservepfad darf das reguläre 500-vB-Budget überschritten werden. Ausgestaltung, Wiederherstellbarkeit, Aktivierung und Frage eines zusätzlichen Zeitbelegs sind offen. Astra hat Reservevarianten bereits untersucht; dies ist keine abschließend validierte Lösung.

## 6. Implementierung und nächste Forschungsaufgabe

OP_RETURN selbst, Blockformat, allgemeines Transaktionsformat, Proof of Work und reguläre Transaktionsverbreitung sollen unverändert bleiben. Neue Konsensregeln müssen jedoch in Bitcoin Core implementiert werden. Insbesondere historische OP_RETURN-Daten befinden sich nicht im UTXO-Set; Validierungszustand, Mempool-Prüfung, Pruning und Wallet-Verhalten sind daher zu berücksichtigen. Neue Witness-Version als möglicher Erweiterungsweg, nicht als verbindliche Vorgabe.

Nächster Forschungsauftrag: Unabhängig prüfen, ob das bevorzugte Modell mit kurzen Fenstern, langfristiger Geheimnisbindung, optionalem OP_RETURN-Träger und eigenständiger Fallback-A sicher und mit minimaler Konsenskomplexität umsetzbar ist. Regulären und Reservepfad getrennt bilanzieren; tatsächlichen Node-Speicher, Nachweisgröße, Wallet-Wiederherstellung, Verfügbarkeit und Gebührenfinanzierung prüfen. Sicherheitsannahmen und Grenzen offenlegen; keine bloße Bestätigung des Favoriten. Reorgs zunächst ausklammern, aber als offene spätere Prüfung dokumentieren.

## 7. Quellen und Abgrenzung

- **Astra 6.3 / Codex, `BIP-Q-Day-Forschungsbericht.pdf`, 13.12.2026:** Abschnitt 06 „Autorisierung A“ (OP_RETURN, Witness, Coinbase); S. 17 „Ein signierter Anhang spart elf Byte“; S. 18 „Was validierende Nodes behalten“ (324 MiB, Pruning, Validierungszustand).
- **`BIP-Q-Day-Ergebnistabelle.pdf`, 13.12.2026:** 154 vB Taproot-Referenz, 205 vB marginaler OP_RETURN-Zeitpfad, damalige Modellannahmen.
- **`BIP-Q-Day-Nachtrag-2026-12-14.pdf`:** S. 1–2 Unbeweisbarkeit der ersten Netzwerkoffenlegung, früherer Ketteneintrag, feste Frist; S. 3 Größenbilanz (295/282/417 vB); S. 4 Reserve, fester Start, Node-Kosten und Grenzen der Modelltests. Die 268.320 geprüften Höhenkombinationen ersetzen keine vollständige kryptografische Analyse oder Bitcoin-Core-Validierung.
- **`BIP_Q-Day_Gespraechsprotokoll_2026-12-11_12.pdf`:** ursprüngliche UTXO-Verankerung, blockhöhengebundene Geheimnisse und A/C-Zahlungsbindung.
- **OpenTimestamps:** https://opentimestamps.org/ – bestehendes Timestamping als Vergleich, keine bereits bestätigte Integration.

Dreiblöcke-Fenster, neues 500-vB-Budget, OP_RETURN-Priorisierung und Anforderungen an die langfristige Reserve sind Entscheidungen bzw. Arbeitshypothesen aus der anschließenden Diskussion vom 15.12., nicht nachgewiesene Ergebnisse von Astra. Alle Größen sind Entwurfs- oder Schätzwerte; kein Kandidat ist für reale Bitcoin-Verwahrung freigegeben.
