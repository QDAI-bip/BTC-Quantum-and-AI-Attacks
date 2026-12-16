# Phase 5 · Einzelzahlung aus Wire-Bytes prüfen und wiederherstellen

**Profil QDS5/1** ist ein eigenständiges Forschungslayout für den Solo-Archivpfad. Seine Prüfschnittstelle verarbeitet die vollständigen Bytes genau einer C. Beide historischen Nachweise stehen in ihrem Witness. Der Verifier kann C unabhängig von einer späteren Gruppentransaktion und unabhängig von einem anderen C-Mitglied prüfen. Größen eines Vollbatches sind für diese Aussage ohne Bedeutung. [Wire- und Restore-Modul](../10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/06_Research_Tools/solo_wire5.py) · [Integrationstests](../10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/04_Test_Results/test_solo_wire5.py)

## Von der Zahlung bis zur Freigabe

Der Decoder verlangt genau einen nativen Witness-Input mit leerem scriptSig, zwei 32-B-Programmausgaben des Forschungsprofils und ein einzelnes Witness-Element. Alle CompactSize-Präfixe sind minimal und sämtliche Felder müssen den Bytestrom genau verbrauchen. Die vorhandene Bitcoin-Wire-Bibliothek serialisiert die gelesenen Werte. Der Gruppenverifier aus Phase 3 erhält genau eine aus den tatsächlichen Bytes erzeugte Öffnung. Ein archivierter Hinweis auf die beiden Rootwerte oder eine zuvor im Speicher verbliebene Öffnung wird nicht benötigt. [Wire-Bibliothek](../10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/06_Research_Tools/qday_wire.py) · [Phase-3-Verifier](../10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/06_Research_Tools/qday_proofs.py)

| Reihenfolge im gepackten Witness | Länge | Regel |
|---|---:|---|
| Modus, Fenster j, Höhen hA und hB | 1 + 4 + 4 + 4 B | Modus 0x51. Alle Mehrbyte-Ganzzahlen little-endian. |
| Geordnetes Slotpaar | 1 B | `3·slotA + slotB`, Slots 0–2, verschieden. |
| Zwei Geheimnisse, zwei x-only-PKs, zwei Signaturen, übriges Faktorblatt | 64 + 64 + 128 + 32 B | Öffnungen stets in der Reihenfolge A, B. Exakte Signaturbytes tragen zur Recordbindung bei. |
| Gruppenkennung ρ | 32 B | Muss dem gesicherten Profil entsprechen. |
| Mitgliedspfad Policy, Mitgliedspfad A, Mitgliedspfad B, äußerer Fensterpfad | jeweils 32 B je benötigtem Geschwisterhash | Kanonische Frontier für das konkrete Mitglied und danach j. Vollständig virtuelle Teilbäume werden deterministisch rekonstruiert. |
| Historischer Beleg A, danach B | variabel | Jeder Beleg besteht aus einer selbstbegrenzenden Stripped-Coinbase und genau so vielen 32-B-Geschwisterhashes wie durch die authentische Transaktionsanzahl des jeweiligen aktiven Blocks bestimmt. |

Der gesicherte Descriptor enthält Chain-ID (32 B), ρ (32 B), N (4 B) und W (4 B). Der Domänentag `solo-archive-profile-v1` bindet diese Werte mit dem Phase-3-Hashformat an Version, Zeitplan, Kodierung und Limits. Im Forschungscode erhält der Caller die richtige Chain-ID aus seiner vertrauenswürdigen Synchronisation. Der tatsächliche Setup-Outpoint und Outputwert werden aus dem Transaktionsinput und der aktuellen UTXO-Sicht geprüft. Der 32-B-Lock bezieht sich auf genau dieses Profil. Alle zugelassenen Prevout-Skripte haben dieselbe feste zweibyteige Programmkennung. Beide Signaturen erhalten die vom bestehenden Intentverfahren abgeleiteten Nachrichten. Der Callback hat die Form `verify(xonly_pk32, digest32, sig64)`.

## Zustandsgrenze und Betriebsbedingungen

Der Caller liefert für den tatsächlichen Outpoint den noch unspent Coin mit Betrag, konkretem Skript, Erzeugungshöhe und Coinbase-Status, außerdem Aktivierungshöhe, aktuelle Elternhöhe und validierte historische Metadaten. Setup muss ab Aktivierung und vor Beginn des verwendeten Fensters bestätigt sein. Bei einem Coinbase-Setup gilt zusätzlich die 100-Block-Reife zum C-Block. Fenster j beginnt für dieses Profil bei 900.000 + 20j und endet 19 Blöcke später. Die Elternhöhe von C muss das Fensterende um wenigstens sechs Blöcke übersteigen. Für A/B prüft der bestehende Archivpfad Coinbase, eindeutigen Root und Merkle-Bindung. Fehlende validierte Metadaten einschließlich unbekanntem nTx ergeben `MissingHistory` und erfordern Nachbeschaffung.

Der Code integriert weder die Core-Blockvalidierung noch den Aufbau der UTXO- und Header-Sicht. Die Zeitannahme für den Reveal, die Richtigkeit des übergebenen Kontexts, die sichere Herkunft des Fundinginputs, ein brauchbarer Ausgabepfad für die Zielprogramme sowie Bitcoin-Basisregeln einschließlich Finalität sind Voraussetzungen. Die Versions-/Skriptbytes zeigen die Form einer vorgeschlagenen Regel. Die Aktivierung einer entsprechenden Witness-Version ist offen.

Zur Begrenzung dieses Forschungsprofils gelten N≤100, W≤1.024, C≤131.072 B und je historischer Stripped-Coinbase höchstens 60.000 B, 4.096 Ausgänge und 10.000 B Skript je Ausgang. Die größte zugelassene historische Transaktionszahl beträgt 131.072. Für feste Anker muss die Wallet die vollständige Prüfbarkeit innerhalb dieser Grenzen vor dem Reveal prüfen. Ein größerer historischer Träger verlangt einen anderen Träger oder ein anderes zugelassenes Profil. Diese Implementierungsgrenzen sind Parameter des Forschungsdesigns. Ihre Eignung für dauerhafte Konsensgrenzen ist offen.

## Sicherung einer konkreten Zahlung

Die Sicherung besteht aus fünf Versionsbytes `51 44 53 35 01`, den 72 Descriptorbytes, einer kanonischen CompactSize-Länge und den exakten Bytes der freigegebenen C einschließlich ihres vollständigen Witness. Bei Wiederherstellung wird der Descriptor neu erzeugt und die Zahlung erneut gegen eine externe aktive Ketten- und UTXO-Sicht geprüft. Der Inhalt enthält die beiden Fensteröffnungen in Klartext. Seine Weitergabe unterliegt derselben zeitlichen Freigaberegel wie C. Datensicherung auf dem eigenen Gerät erfordert geeigneten Geheimnisschutz.

Die Sicherung erhält eine vorhandene Zahlung samt exakter Signaturen. Wiederherstellung aller Wallet-Geheimnisse, Erzeugung neuer Zahlungsabsichten und Schutz nach Verlust zweier Faktoren sind eigenständige Anforderungen. Für die automatisierten Tests dienen ausschließlich bekannte Testidentitäten und deterministisches öffentliches Testmaterial. Zum Reproduzieren vom Projektverzeichnis aus:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_Test_Results -p 'test_solo_wire5.py' -v
```
