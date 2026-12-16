"""Endliches Modell der Konsensauswahl nach einem Reveal. Python 3, ohne Pakete."""
from itertools import product


def earliest_authenticated(blocks):
    for block in blocks:
        for record in block:
            if record in {"Bob", "Eve"}:
                return {record}
    return set()


def first_marker_block(blocks):
    for block in blocks:
        if block:
            return set(block) & {"Bob", "Eve"}
    return set()


def mature_candidates(blocks, successors):
    mature = blocks[:len(blocks) - successors] if len(blocks) >= successors else ()
    return {entry for block in mature for entry in block if entry in {"Bob", "Eve"}}


def run():
    # Alle Einträge betreffen einen UTXO. Junk trägt den sichtbaren Marker,
    # hat aber einen falschen Authentikator. Bob/Eve stehen für gültige Tags.
    # Vor Reveal ist Eve ohne frühen Schlüssel- oder Hashbruch ausgeschlossen.
    before = [(), ("Junk",), ("Bob",), ("Junk", "Bob"), ("Bob", "Junk")]
    after = before + [("Eve",), ("Eve", "Bob"), ("Junk", "Eve"), ("Bob", "Eve")]
    n_histories = n_locked = 0
    for prefix in product(before, repeat=3):
        if not any("Bob" in block for block in prefix):
            continue
        for suffix in product(after, repeat=2):
            history = prefix + suffix
            n_histories += 1
            if earliest_authenticated(history) != {"Bob"}:
                raise ValueError(("Authentische Erstwahl verletzt", history))
            allowed = first_marker_block(history)
            if "Eve" in allowed:
                raise ValueError(("Markerblock umgeleitet", history))
            if not allowed:
                n_locked += 1

    examples = [
        ("Mindestalter allein nach Nachreifen", mature_candidates(
            (("Bob",), (), ("Eve",), ()), successors=1), {"Bob", "Eve"}),
        ("Vorgezogener Fehlmarker", first_marker_block(
            (("Junk",), ("Bob",), (), ("Eve",))), set()),
        ("Fehlmarker bei authentischer Erstwahl", earliest_authenticated(
            (("Junk",), ("Bob",), (), ("Eve",))), {"Bob"}),
        ("Kopierter Bob-Record im ersten Block", first_marker_block(
            (("Junk", "Bob", "Bob"), ("Eve",))), {"Bob"}),
        ("Reorg ersetzt Gewinnerblock nach Reveal", earliest_authenticated(
            (("Junk",), ("Eve",), ("Bob",))), {"Eve"}),
        ("Neuer Zweig ersetzt nur Nachfolger", earliest_authenticated(
            (("Bob",), ("Eve",))), {"Bob"}),
        ("Frühes Leck vor ehrlicher Registrierung", earliest_authenticated(
            (("Eve",), ("Bob",))), {"Eve"}),
        ("Zweite echte Wahl widerruft Bob nicht", earliest_authenticated(
            (("Bob",), ("Eve",))), {"Bob"}),
    ]
    for name, result, expected in examples:
        if result != expected:
            raise ValueError((name, result, expected))
        print(f'{name}: {", ".join(sorted(result)) or "gesperrt"}')
    print(f'{n_histories} Historien mit bestätigtem Bob vor Reveal geprüft.')
    print(f'{n_locked} davon beim ersten Markerblock gesperrt.')


if __name__ == "__main__":
    run()
