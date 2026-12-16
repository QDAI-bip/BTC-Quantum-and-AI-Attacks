"""Necessary gross size conditions, even with zero framing for both anchors."""

TARGET_MAX_VB = 299
PAYMENT_BASE = 137


def remaining_wu(setup_base, setup_witness, payment_base):
    """Reserve the individually rounded setup vsize and stripped payment size."""
    setup_vb = setup_base + (setup_witness + 3) // 4
    return 4 * (TARGET_MAX_VB - setup_vb - payment_base)


def main():
    print("Analytische Restbudgets für höchstens 299 vB, unabhängige Einzelausgabe.")
    print("Setup voll verrechnet. A/B-Rahmen sowie C-Witness-Framing zunächst kostenlos gesetzt.")
    print("Bei einem tatsächlich übertragenen Byte wird hier mindestens 1 WU angesetzt.")
    print("Positiver Rest ist nur eine notwendige Größenbedingung.")
    layouts = [
        ("Setup-Untergrenze", 94, 0),
        ("Coinbase-Setup der Messfixture", 145, 36),
    ]
    # All listed bytes occupy DISJOINT fields, wherever carried on chain.
    costs = [
        ("zwei Secrets + zwei PK + zwei Signaturen + drittes Blatt", 64 + 64 + 128 + 32),
        ("zwei Secrets + zwei Signaturen + drittes Blatt + zwei Rootfelder", 64 + 128 + 32 + 64),
        ("zwei Secrets + zwei Signaturen + zwei Rootfelder", 64 + 128 + 64),
        ("nur zwei offene Secrets", 64),
    ]
    print("Setup\tFelder\tverfügbar_WU\tMindestverbrauch_WU\tRest_WU")
    for label, base, witness in layouts:
        available = remaining_wu(base, witness, PAYMENT_BASE)
        for fields, required in costs:
            print(label, fields, available, required, available - required, sep="\t")


if __name__ == "__main__":
    main()
