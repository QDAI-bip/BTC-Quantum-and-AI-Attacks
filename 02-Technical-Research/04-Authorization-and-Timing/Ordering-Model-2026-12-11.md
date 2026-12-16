# Endliche Prüfung der Prioritätsregeln

[Ordnungsmodell](Ordering-Simulation-2026-12-11.py), ausführbar mit Python 3 ohne Zusatzpakete. Jede Historie hat drei Blöcke vor und zwei nach der Offenlegung. Ein abstrakter gültiger Bob-Record ist vorab möglich. Ein gültiger Eve-Record ist in der Enumeration erst nach Offenlegung möglich. Leere Blöcke, Fehlrecords, Kopien und verschiedene Reihenfolgen sind erlaubt. Enumeriert werden die im Programm aufgeführten Blockformen mit mindestens einem Bob-Record im erhaltenen Präfix. Das Experiment prüft die anschließende Auswahl auf einem festen Zweig. Es simuliert weder Mining noch MAC-Fälschung oder die Erzeugung von Transaktionsbytes.

| Beobachtung | Ausgeführtes Ergebnis |
| --- | --- |
| 9.477 modellierte Historien mit bestätigtem Bob vor Reveal | Authentische Erstwahl erlaubt in allen Fällen nur Bob. |
| Erste Markerblockregel auf denselben Historien | 1.944 Blockierungen durch einen früheren Block nur mit Fehlmarker. Keine Umleitung. Das sind Anzahlen von Modellfällen ohne probabilistische Gewichtung. |
| Mindestalter als einzige Regel | Nach Reife beider Records sind Bob und Eve zugelassen. |
| Reorg ersetzt nach Reveal den Gewinnerblock | Authentische Erstwahl kann Eve ergeben. Bleibt der Gewinnerblock bestehen, bleibt Bob der Gewinner. |
| Frühzeitiges Geheimnisleck, kopierte Records, zweite echte Freigabe | Ein vor Bob entstandener gültiger Eve-Record kann gewinnen. Identische Bob-Kopien sind unschädlich. Ein späterer authentischer Konflikt widerruft Bob nicht. |

Die sechs verschiedenen Rollen von Zeit und Daten sind dabei explizit: tatsächliche Einschreibeposition, Herkunft des Präfixes, Zeitpunkt des Wissensgewinns, Zeitpunkt der Wallet-Freigabe, Haftung eines Records für genau eine Nachricht und erneute Zweigauswertung. Nur Einschreibeposition und Zweig sind objektive Eingaben der späteren Konsensprüfung. Der geheime Wissensstand und der Zeitpunkt seines Lecks sind Voraussetzungen des Sicherheitsarguments. Die Nachrichtenbindung ist ein kryptografisches Prädikat über den Record.

Reproduktion aus dem Projektverzeichnis:

    python3 Bitcoin_Inherent_2FA/Zeitliche_Autorisierung/ordnungsmodell.py
