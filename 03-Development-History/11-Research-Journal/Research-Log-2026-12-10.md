# Forschungslog

## 10.12.2026 · R0 · Bestandsaufnahme

Originalbestand per SHA-256 inventarisiert und Dubletten erkannt. Autoritative Dokumente, vorläufige Varianten, fehlende frühe Originalberichte und Vergleichsmatrizen erfasst. Der konkrete Auftrag steht in Q01 und Q03, das priorisierte Ziel ist ein vollständiger Ausgabevorgang unter 300 vB bei erhaltener Sicherheit.

## 10.12.2026 · Abschluss Phase 1

Der Nutzer hat den Durchlauf auf Erschließung und Rekonstruktion begrenzt. Ein vor dieser Eingrenzung begonnener analytischer Vorlauf wurde aus dem Projektbestand herausgenommen. Die zentrale Dokumentation enthält ausschließlich die Rekonstruktion vorhandener Arbeiten. Weitere Forschung wartet auf ausdrückliche Freigabe nach manuellem Modellwechsel.

## 10.12.2026 · Phase 2 · Sicherheits- und Architekturvergleich

Ausdrückliche Freigabe und beigefügten Auftrag ausgewertet. Für individuelle Policy-Wurzeln eine bedingte Kostenuntergrenze hergeleitet. Gemeinsame C und getrennte C mit gemeinsamer Policy-Wurzel als Forschungsvarianten entwickelt. Die Prüfung identifiziert die gegenseitige Blockade bei widersprechenden Co-Inputs und die notwendige Stabilität der aktiven Historie bis zum Fensterende. Die Beweis- und Kostenannahmen werden in den Phasendokumenten festgehalten.

## 10.12.2026 · Phase 2 · Entscheidung und Übergabe

Zwei vollständige Kostenmodelle mit erhaltener Referenzsignatur und zwei A/B-Blöcken verglichen. Bevorzugt werden einzeln autorisierte C mit gemeinsamer Blockprüfung. Unabhängige konzeptionelle Gegenprüfung und arithmetische Gegenlese abgeschlossen. In der Zusammenfassung wurde die Größe von C allein (217,76 vB je Mitglied) von A+B+C (221,78 vB) abgegrenzt. Historische Verfügbarkeit, Gebühren für getrennte Bestätigung, sichere Vorfinanzierung und konsensbestimmtes Prüfen aller Teilgruppen bleiben offene Bedingungen. Phase 2 endet mit der dokumentierten Übergabe. Phase 3 wartet auf Modellwechsel und Freigabe.

## 10.12.2026 · Phase 3 · Wire-Prüfung

Bei Wiederaufnahme lagen persistente Phase-2-Dokumente vor. Der neue Serializer und ein separater Cursor-Decoder reproduzieren das bevorzugte Wire-Modell und den atomaren Vergleich. Die Messdaten, Funding-Sensitivitäten und exakten Extremwerte der Gruppenauslastung sind im [Wire-Ergebnis](../../02-Technical-Research/10-Benchmarks/Results/Phase3-Wire-Size-2026-12-10.tsv) gespeichert.

## 10.12.2026 · Phase 3 · Einzelprüfung und Belegsicherung

Im isolierten Modell stimmen Einzel- und Gruppenpfade über alle nichtleeren Teilmengen der Größen 1, 5 und 8 sowie ausgewählte 100er-Profile überein. Gruppenbelege lassen sich aus vollständigen Einzelpfaden bilden und für anwesende Mitglieder wieder zerlegen. Ein gesicherter Einzelbeleg blieb nach simuliertem Ablauf des Historienrings verwendbar. Die Phase verwendet eine Test-Schnittstelle für Referenzsignaturen. [Testprotokoll](../../02-Technical-Research/10-Benchmarks/Results/Phase3-Test-Results-2026-12-10.txt)

## 10.12.2026 · Phase 3 · Abschluss

Wire-Beispiele und Tests gespeichert, Funding-Alternativen ohne neue PQ-Signaturen und verbleibende Voraussetzungen dokumentiert. Die Architekturprioritäten stehen dauerhaft in Forschungsstand, nächsten Schritten und Übergabe. Die Phase endet mit dem experimentell belegten Amortisierungsergebnis. Die unabhängige adversariale Prüfung wartet auf Freigabe.

## 10.12.2026 · Phase 4 · Sicherheitsprüfung eröffnet

Nutzerfreigabe für Phase 4 erhalten. Die unabhängige Prüfung verwendet den dokumentierten Phase-3-Teststand und die vorhandenen Wire-Ergebnisse. Geprüft werden der Übergang vom signierten Zahlungswillen zur historischen Autorisierung, die Beweiskraft der Einzel-/Gruppentests sowie die Herkunft von Finanzierung und Kettendaten. Erste Quellendurchsicht belegt, dass Wire-Beispiele und semantischer Verifier unterschiedliche Eingaben verwenden. Die Sicherheitsbewertung muss diesen Übergang gesondert absichern.

## 10.12.2026 · Phase 4 · Befunde und Entscheidung

Statische Gegenprüfung der Werte-, Historien- und Signaturbindung abgeschlossen. Die Tests belegen die Merkle-Pfadkomposition auf synthetischen Eingaben und eine Wiederherstellung mit bereits vorhandenem Opening. Kopplung an tatsächliche Blockbytes, Zweigmetadaten, wirksamer Restore einschließlich exakter Signaturbytes und quantitative Sicherheit gegen adaptiv vorbereitete Roots sind Freigabeblocker. Der Solo-Pfad wird zum Maßstab, die Gruppe zur optionalen Optimierung. Keine Neuimplementierung und kein erneuter Standardbenchmark.

## 11.12.2026 · Wiederaufnahme

Phase-4-Urteil und vier Teilberichte abgeglichen. Der zentrale Status stand noch auf Phase 3. Übergabe, Dokumentenindex und Checkpoint aktualisiert. Der Nutzer hat Phase 5 freigegeben.

## 11.12.2026 · Phase 5 · Eigenständiger Archivpfad

Die Checkpoints 5.1–5.5 dokumentieren den BIP-340-Prüfer, den Wire-/Restore-Pfad, den verlustfreien Kompaktbeleg und seine Grenz- und Integrationstests. Der vollständige Lebenszyklus wurde mit konkret gebundenem Coinbase-Setup gemessen. Die 16-vB-Ersparnis betrifft den Witness von C. [Ergebnisse](../08-Optimization/Phase5-Solo-Costs-2026-12-11.md)

Ab Checkpoint 5.6 wurden die Restbudgets für andere Träger und die physische vout-Grenze des ersten Profils bestimmt. Das getrennt versionierte Ein-Mitglied-Profil bindet Empfänger und Rückgeld unabhängig. Die drei verbundenen Zahlungen und ein Restore sind gespeichert. [Quelldaten](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Followup-Test-2026-12-11.txt) · [Fortlaufende Checkpoints](Research-Checkpoints-2026-12-10.md)

In Checkpoint 5.10 verifizierte der neue Prüfeinstieg dieselben Zahlungsbytes ohne Wallet-Descriptor. Sieben neue Prüfungen bestanden. W stammt aus einer konstanten Netzwerkregel. Die bereits gespeicherten Folgezahlungsergebnisse wurden weiterverwendet. [Testergebnis](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Node-Rule-Test-2026-12-11.txt)
