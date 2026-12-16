# 9 · Ein geschützter Nachfolger als Registrierung

## Die Idee und ihr Preis

Bisher war A eine Mitteilung **über** einen unangetasteten UTXO. Hier gibt A den Coin tatsächlich aus. Die Konsensregel gestattet dabei ausschließlich einen geschützten Nachfolger mit demselben klassischen Schlüssel und einem aus dem alten Lock nachweisbar abgeleiteten Hashanker. Erst aus diesem Nachfolger darf C frei gewählte Empfänger bezahlen. Damit übernimmt Bitcoins Einmalverbrauch die Auswahl. Ein prunender Node findet die Freigabe im noch lebenden Coin. Er braucht keine Liste von Registrierungen für diesen Coin.

Der Preis ist eine neue, enge Ausgabebeschränkung (Covenant). Ein kopierter erster Übergang kann eine unbrauchbare Festlegung erzeugen. Das Verfahren braucht für diesen Fall eine gezielte Wiederholung, die der Angreifer auch mit offengelegtem Spend-Geheimnis nicht auslösen kann. Diese Idee ersetzt die Semantik der ersten authentischen Freigabe. Sie implementiert sie nicht exakt.

## Alice und Bob

Alice erhält einen geschützten Coin über 100.000.000 sat. Sie hat einen gewöhnlichen Bitcoin-Schlüssel und einen unabhängigen, zufälligen Endwert einer privaten Hashkette. Für das Beispiel erlaubt die ursprüngliche Policy pro von Alice geöffnetem Übergang eine vorab gebilligte feste Gebühr von 1.000 sat. Diese Beispielgebühr dient der Werterhaltung im Modell. Ihre langfristige Markttauglichkeit ist offen.

Monate später wählt Alice 60.000.000 sat für Bob, 39.997.000 sat für geschütztes Wechselgeld und 2.000 sat als Gebühr von C. Sie veröffentlicht mit A eine erste Öffnung t₁ und eine versiegelte Festlegung q₁ auf diese Zahlung. Die erste Öffnung erlaubt genau einen Übergang vom alten Coin zum geschützten Nachfolger über 99.999.000 sat. A kann keinen frei gewählten Empfänger bezahlen. Erst nach Prüfung des tatsächlich bestätigten Nachfolgers und ausreichender Tiefe veröffentlicht sie in C die zweite Öffnung s₁. Die beiden Öffnungen sind aufeinanderfolgende Werte aus derselben geheimen Quelle. Für beide Transaktionen ist jeweils eine gültige gewöhnliche Bitcoin-Signatur erforderlich.

Eve kann vor Bestätigung von A die erste Öffnung kopieren und eine andere Festlegung in ihren Nachfolger schreiben. Sie kann weder den Schlüssel oder den nächsten Hashanker austauschen noch Geld an sich auszahlen. Alice erkennt den falschen Nachfolger. Nach Stabilisierung dieses Nachfolgers kann sie mit einem weiteren noch geheimen Urbild t₂ einen neuen, weiterhin geschützten Nachfolger erzeugen. Dafür fällt ein weiterer Übergang an. Zielbetrag, Wechselgeld und Gebühr müssen neu zueinander passen. Eine zweite Hilfstransaktion ist eine mögliche Störfallfolge, kein Bestandteil des normalen A+C-Ablaufs.

## Prüffähiges Referenzprofil

Hier gelten getrennte, versionierte SHA-256-Tags, ein eindeutiges Netzwerk G, feste 32-Byte-Felder für P, Kettenwerte und Festlegungen und kanonische Bitcoin-Kodierung. P ist Alices x-only-Public-Key. Beide Zustände verwenden verbindlich geschützte native Witness-Programme ohne elliptischen Ausweichpfad. Die Zustandsart wird über getrennte Lock-Tags und eindeutige Witness-Formen definiert. Ein fester Betrag f pro Übergang ist in diesem Rechenprofil Teil der Protokollversion. Bei individueller Wahl muss er im Lock und in allen Übergängen eindeutig gebunden und verfügbar sein.

Sei H der getrennte Kettenschritt. Ziehe x₂ₙ gleichverteilt aus 32 Bytes, berechne xⱼ₋₁=H(xⱼ) rückwärts. Für i=1,…,N gelten

    t_i = x_{2i−1}          s_i = x_{2i}
    H(s_i) = t_i            H(t_{i+1}) = s_i
    Start = H_start(G || P || x_0)
    Aktiv_i = H_active(G || P || t_i || q_i)
    q_i = HMAC-SHA256(s_i, Domäne || G || P || t_i || E_i)

E_i ist der Hash eines eindeutig kodierten Zahlungseffekts. Im engen Profil sind C-Version, Locktime und Sequenz fest, die native scriptSig ist leer, es gibt genau einen Input und keinen Annex. E_i bindet den tatsächlichen Wert dieses Inputs und den vollständigen Vektor der Outputs mit Anzahl, Beträgen, Scriptlängen, Scripts und Reihenfolge sowie die festen Transaktionsfelder. Jeder Wechselgeld-Lock verwendet frisches unabhängiges Material. G, P und t_i trennen die Instanz unter der ausdrücklichen Voraussetzung, dass Alice dieselbe Kette nur für einen einzigen Funding-Coin verwendet. Kein wiederverwendbares Empfangsscript. Eine Kopie des Lock-Scripts als fremde Einzahlung kann dieselben Bedingungen haben. Die Wallet muss die tatsächlichen Outpoints verfolgen und darf fremde Kopien nicht als ihr eigenes Funding behandeln.

Der historische Effekt enthält absichtlich weder den noch unbekannten Outpoint des Nachfolgers noch dessen von q_i abhängiges Script. Sonst entstünde eine Selbstreferenz. Die **gewöhnliche Signatur** wird gesondert über die tatsächliche, vollständig konstruierte Transaktion einschließlich des realen Outpoints und Prevout-Scripts geprüft. Das Profil verwendet die BIP-340-Prüfung mit dem BIP-341-DEFAULT-Nachrichtenschema ohne Annex, ext_flag 0. Dafür wäre bei einem neuen Witness-Typ eine explizite Konsensregel nötig. [BIP 340](https://bips.dev/340/), [BIP 341, SigMsg](https://bips.dev/341/#common-signature-message).

### Drei Fälle für den Node

Neben allen üblichen Bitcoin-Regeln und der echten Signatur gilt in jedem Fall genau eine kanonische Witness-Form. Es werden nur bereits in Vorfahren bestätigte Inputs akzeptiert. Gebühren und Werte sind vor Subtraktion und Ausgabe auf zulässige Bereiche zu prüfen.

| Vorgang | Witness-Inhalt zusätzlich zur gültigen Signatur | Erzwungene Bedingung |
| --- | --- | --- |
| Erstes A | P, t₁, q₁ | Der vorhandene Start-Lock ist H_start(G,P,H(t₁)). Ein Input, genau ein Output mit Wert V−f und Script für H_active(G,P,t₁,q₁). |
| C | P, sᵢ | Berechne tᵢ=H(sᵢ), E aus dem tatsächlichen C, daraus q. Rekonstruiere H_active(G,P,tᵢ,q) und fordere Gleichheit zum Prevout. Ein Input. Vorgeschriebene Tiefe des aktiven Coins erreicht. |
| Erneutes A | P, qᵢ, tᵢ₊₁, qᵢ₊₁ | Berechne tᵢ=H(H(tᵢ₊₁)) und prüfe den alten Aktiv-Lock mit P,tᵢ,qᵢ. Erzwinge genau einen Nachfolger mit V−f, demselben P, tᵢ₊₁ und qᵢ₊₁. |

Die Witness-Formen lassen sich hier über die feste Anzahl gleich langer Elemente und eine abschließende 64-Byte-Signatur unterscheiden. Die Darstellung H_tag(G,P,…) meint die feste Konkatenation. Als Tiefe kann die Zahl der Nachfolgerblöcke zwischen Erzeugung und Elternblock des geprüften Spend-Blocks dienen. Ein k im Konsens kann frühe Annahme blockieren. Alice muss zusätzlich **vor jeder Preisgabe** die Stabilität des tatsächlichen Vorgängers selbst beurteilen. Zwischen erstem A und C gibt es keinen letzten zulässigen Block.

**Wesentliche Datenverfügbarkeit.** Der Prevout enthält den Hash, aus dem C alle notwendigen Teile selbst rekonstruiert. Für einen erneuten Übergang muss die Wallet qᵢ kennen. Bei einem feindlichen Übergang ist dieser Wert in dessen Witness öffentlich. Eine offline gewesene Wallet mit ausschließlich gepruntem Bestand kann ihn aus dem Lock nicht zurückgewinnen. Sie braucht ein lokal gesichertes Übergangsprotokoll oder erneutes Verarbeiten der betreffenden authentischen Bitcoin-Blockdaten. Das ist eine Wallet-Einschränkung. Jeder validierende Node erhält die benötigten Werte im neuen Witness und hat keinen historischen Suchauftrag.

### Warum das spätere Urbild eine konkrete Aufgabe hat

Würde für das erneute A bereits sᵢ genügen, könnte Eve bei Beobachtung von C selbst einen Wechsel veranlassen. Würde der neue Hashanker dabei frei gewählt, könnte sie ihr eigenes Geheimnis einsetzen. Bei der Regel H²(tᵢ₊₁)=tᵢ muss Eve nach Kenntnis von sᵢ noch ein Urbild finden. Die alte und die neue Berechtigung entstehen aus genau einem unabhängigen Endwert. Der Endwert bleibt nach der ersten Zahlung normalerweise geheim. Wer fordert, dass nach Veröffentlichung von C **alles** verbliebene Wallet-Wissen einschließlich des Endwerts als kompromittiert gilt, erhält mit dieser Wiederholungsfunktion keinen Schutz. Ein Profil ohne Erneuerung kann mit N=1 auskommen und den entsprechenden Pfad ganz ausschließen. Es behält dann das Risiko einer dauerhaften Sperre durch ein vorgezogenes fehlerhaftes A.

Die verbleibende Prüfung betrifft falsche Festlegungen, die Sicherheit früherer Zustände bei Wiederholungen, Gebührendruck und Reorganisationen. [Angriffsprüfung](../../02-Technical-Research/07-Security-Research/Protected-Successor-Review-2026-12-11.md).
