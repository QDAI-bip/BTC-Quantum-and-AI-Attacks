# Primärquellen und Code-Lesepunkte

Recherchestand 11. Dezember 2026. **C** verweist auf Bitcoin Core v32.1. Die Links führen zu versionierten Dateien und relevanten Zeilenbereichen. **B** bezeichnet Konsensspezifikationen, Schnittstellen und Entwürfe. **F** dokumentiert Forschung und Entwicklerdiskussion. Veröffentlichte Messergebnisse wurden als Angaben ihrer Autoren behandelt.

## Bitcoin Core v32.1

| ID | Konkrete Stellen und überprüfte Aussage |
| --- | --- |
| C1 | Transaktionsfelder in [primitives/transaction.h, COutPoint, CTxIn und CTxOut](https://github.com/bitcoin/bitcoin/blob/v32.1/src/primitives/transaction.h). TXID, WTXID und Fallback bei fehlendem Witness in [primitives/transaction.cpp, ComputeHash und ComputeWitnessHash](https://github.com/bitcoin/bitcoin/blob/v32.1/src/primitives/transaction.cpp#L63-L87). |
| C2 | Serialisierte Headerfelder in [primitives/block.h, CBlockHeader](https://github.com/bitcoin/bitcoin/blob/v32.1/src/primitives/block.h#L23-L56). Blockindex und Header-Rekonstruktion in [chain.h, GetBlockHeader und GetMedianTimePast](https://github.com/bitcoin/bitcoin/blob/v32.1/src/chain.h#L123-L226). PoW- und Kontextprüfung [validation.cpp, CheckBlockHeader](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L3516-L3527) und [ContextualCheckBlockHeader](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L3724-L3780). |
| C3 | Spend-Übergang und Scriptprüfung in [validation.cpp, UpdateCoins und CheckInputScripts](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L1826-L1958). Undo, Flags und Connect-Pfad in [DisconnectBlock und GetBlockScriptFlags](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L1993-L2096) und [ConnectBlock](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L2099-L2425). Zweigwechsel und Mempool-Interaktion in [ActivateBestChainStep](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L2933-L3030). |
| C4 | Script-Timelocks in [interpreter.cpp, OP_CHECKLOCKTIMEVERIFY / OP_CHECKSEQUENCEVERIFY](https://github.com/bitcoin/bitcoin/blob/v32.1/src/script/interpreter.cpp#L491-L580). Stack-Hashes in [OP_RIPEMD160 bis OP_HASH256](https://github.com/bitcoin/bitcoin/blob/v32.1/src/script/interpreter.cpp#L954-L991). Transaktions-Digests in [SignatureHashSchnorr und SignatureHash](https://github.com/bitcoin/bitcoin/blob/v32.1/src/script/interpreter.cpp#L1379-L1549). Prüfung von P2WSH, Taproot-Key-/Script-Path, Annex, Taproot-Commitment und Witness-Erweiterung in [VerifyTaprootCommitment, VerifyWitnessProgram und VerifyScript](https://github.com/bitcoin/bitcoin/blob/v32.1/src/script/interpreter.cpp#L1743-L1960). |
| C5 | Finalität, relative Locks, Beträge, Gebühren und Coinbase-Reife in [consensus/tx_verify.cpp, IsFinalTx und SequenceLocks](https://github.com/bitcoin/bitcoin/blob/v32.1/src/consensus/tx_verify.cpp#L17-L108) und [CheckTxInputs](https://github.com/bitcoin/bitcoin/blob/v32.1/src/consensus/tx_verify.cpp#L152-L194). Doppelte Inputs und Transaktionsstruktur in [consensus/tx_check.cpp, CheckTransaction](https://github.com/bitcoin/bitcoin/blob/v32.1/src/consensus/tx_check.cpp). |
| C6 | Persistierte Coin-Felder in [coins.h, Coin](https://github.com/bitcoin/bitcoin/blob/v32.1/src/coins.h#L35-L94), Auslassen von unspendable Outputs in [coins.cpp, AddCoin](https://github.com/bitcoin/bitcoin/blob/v32.1/src/coins.cpp#L66-L86), Txindex-Abfrage in [index/txindex.cpp, FindTx](https://github.com/bitcoin/bitcoin/blob/v32.1/src/index/txindex.cpp#L144-L179), Entfernung alter Blockdateien in [node/blockstorage.cpp, Pruning](https://github.com/bitcoin/bitcoin/blob/v32.1/src/node/blockstorage.cpp#L240-L375) und Snapshot-Aufbau in [validation.cpp, ChainstateManager und PopulateAndValidateSnapshot](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L5100-L5350). |
| C7 | Block- und Witness-Merkle-Bäume, Mutation und Coinbase-Nullblatt in [consensus/merkle.cpp](https://github.com/bitcoin/bitcoin/blob/v32.1/src/consensus/merkle.cpp#L11-L91). Headerbindung und Coinbase-Witness-Commitment in [validation.cpp, CheckMerkleRoot und CheckWitnessMalleation](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L3524-L3605). |
| C8 | Mempool-Zulassung und Policy-Prüfung in [validation.cpp, MemPoolAccept::PreChecks](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L715-L1010) sowie [policy/policy.cpp](https://github.com/bitcoin/bitcoin/blob/v32.1/src/policy/policy.cpp). Veröffentlichung der Referenzversion [Bitcoin Core 32.1](https://github.com/bitcoin/bitcoin/releases/tag/v32.1). |

## BIPs und Konsens

| ID | Referenz und Status für diese Untersuchung |
| --- | --- |
| B1 | [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki) definiert TXID/WTXID, BIP-141-Coinbase-Commitment, Witness-Versionen, P2WSH und Gewicht. [BIP 350](https://bips.dev/350/) beschreibt die Bech32m-Adresskodierung für neuere Witness-Versionen. Ein Adressformat allein aktiviert keine Konsenssemantik. |
| B2 | [BIP 9](https://bips.dev/9/) für versionsbasierte Aktivierungsmechanik. [BIP 30](https://bips.dev/30/) für UTXO-Überschreibung durch TXID-Duplikate und deren historische Ausnahmen. [BIP 34](https://bips.dev/34/) für Höhe im Coinbase-ScriptSig. [BIP 65](https://bips.dev/65/), [BIP 68](https://bips.dev/68/), [BIP 112](https://bips.dev/112/) und [BIP 113](https://bips.dev/113/) für absolute bzw. relative Sperren und Median Time Past. |
| B3 | [BIP 16](https://bips.dev/16/) für P2SH und [BIP 143](https://bips.dev/143/) für bindende Felder und SIGHASH-Auswahl bei Witness v0. |
| B4 | [BIP 340](https://bips.dev/340/) für die Schnorr-Prüfung. [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki) für Key-/Script-Path, Annex, TapTweak und SigMsg. [BIP 342](https://github.com/bitcoin/bips/blob/master/bip-0342.mediawiki) für Tapscript und seine Upgrade-Punkte. [BIP 327](https://bips.dev/327/) standardisiert das MuSig2-Signierprotokoll. |
| B5 | Konsensvorschläge [BIP 119 / CTV](https://bips.dev/119/), [BIP 118 / ANYPREVOUT](https://bips.dev/118/), [BIP 346 / TXHASH](https://bips.dev/346/), [BIP 347 / CAT](https://bips.dev/347/), [BIP 348 / CHECKSIGFROMSTACK](https://bips.dev/348/), [BIP 349 / INTERNALKEY](https://bips.dev/349/), [BIP 360 / P2MR](https://bips.dev/360/) und [BIP 443 / CHECKCONTRACTVERIFY](https://bips.dev/443/). [BIP 361](https://bips.dev/361/) ist ein informativer Entwurf für PQ-Migration und Legacy-Signature-Sunset. Die Bewertung behandelt sie als Vorschläge. BIP 347 trägt den Dokumentstatus „Complete“. Das ist von einer Aktivierung im Netzwerk getrennt. |
| B6 | [BIP 37](https://github.com/bitcoin/bips/blob/master/bip-0037.mediawiki) dokumentiert einen Teilbaum-Beleg. [BIP 54 / Consensus Cleanup](https://bips.dev/54/) beschreibt die 64-Byte-Mehrdeutigkeit und vorgeschlagene Minderung. Der BIP-Status „Complete“ ersetzt den Aktivierungsnachweis nicht. Historische Blöcke vor einer etwaigen Aktivierung bleiben nach den zu ihrer Höhe geltenden Regeln zu belegen. |
| B7 | [BIP 32](https://bips.dev/32/) für Wallet-Schlüsselableitung. [BIP 157](https://bips.dev/157/) und [BIP 158](https://bips.dev/158/) für kompakte Blockfilter. [BIP 325](https://bips.dev/325/) für die netzspezifische Signet-Challenge. [BIP 322](https://bips.dev/322/) für standardisierte Kontrolle via Message Signing und die Unterscheidung zur Ausgabetransaktion. |

## Forschung und Entwicklerdiskussionen

### F1 · Bedrohung und Commit–Delay–Reveal

- Aggarwal et al., *Quantum attacks on Bitcoin, and how to protect against them*. Technischer Kontext für ECDLP, Hashing und Mining. Die damaligen Zeitprognosen sind keine Voraussetzung dieser Untersuchung. [Autorenfassung](https://arxiv.org/abs/1710.10377).
- Stewart et al. (2018), *Committing to quantum resistance: a slow defence for Bitcoin against a fast quantum computing attack*. Das Modell von verdeckten Schlüsseldaten, Commit, Verzögerung und Reveal wird in Abschnitt 4 auf Migration bezogen. [Zeitschriftenfassung](https://pmc.ncbi.nlm.nih.gov/articles/PMC6030263/).
- Ilie et al. (2019), *Committing to Quantum Resistance, Better*. Weitere Analyse von Übergang, konkurrierendem Commit und User-Interaktion. [Autorenfassung](https://www.doc.ic.ac.uk/~wjk/publications/ilie-knottenbelt-stewart-marble-2019.pdf).
- Bitcoin-Blockordnung, kumulierte Arbeit und SPV als Ursprung des historischen Inklusionsmodells. [Nakamoto, Bitcoin Whitepaper, §§ 4–5 und 8](https://bitcoin.org/bitcoin.pdf).

### F2 · Einmalnachweise und Hashannahmen

- Lamport, *Constructing Digital Signatures from a One Way Function* (1979). Frühe nachrichtenabhängige Auswahl von Geheimnissen. [Originalbericht](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/Constructing-Digital-Signatures-from-a-One-Way-Function.pdf).
- Grover, *A fast quantum mechanical algorithm for database search* (1996). Referenz für generische Quadratwurzel-Query-Komplexität bei unstrukturierter Suche. [Autorenfassung](https://arxiv.org/abs/quant-ph/9605043).

### F3 · Transaktionsbindung mit heutigem Script

- Robin Linus, *Binohash*. Bestehende Signaturprüfregeln als indirekter Tx-Digest-Anker, eingeordnet durch die späteren Autorenarbeiten. [QSB-Forschungshub](https://quantum.starkware.co/research/quantum-safe-bitcoin).
- Avihu Mordechai Levy, *Quantum-Safe Bitcoin Transactions Without Softforks* (April 2026). [QSB-Paper](https://github.com/avihu28/Quantum-Safe-Bitcoin-Transactions/blob/main/paper/QSB.pdf), [Mainnet-Demonstration laut Autorenprojekt](https://starkware.co/blog/the-first-quantum-safe-bitcoin-transaction-has-been-mined/).
- Fireblocks Labs, *Efficient Post-Quantum Bitcoin Transactions Without Softforks*. [PQB-Paper](https://github.com/fireblocks-labs/pqb/blob/main/whitepaper/PQB.pdf), [Autoren-Repository und Einschränkungen](https://github.com/fireblocks-labs/pqb).
- Espresso Systems, *Practical Quantum Safe Bitcoin* (Dezember 2026), insbesondere Sicherheitsmodell, Legacy- und SegWit-Konstruktionen und quantitative Grenzen nach Offenlegung. [Autorenpapier als TeX](https://github.com/EspressoSystems/PQSB/blob/main/Paper/introspection-pqsb.tex), [Entwicklerdiskussion vom 5. Dezember 2026](https://delvingbitcoin.org/t/practical-quantum-safe-bitcoin/3228).
- Heilman et al., *ColliderScript: Covenants in Bitcoin via 160-bit hash collisions*. Weiteres Beispiel eines Covenant unter heutigen Script-Regeln mit anderen kryptografischen und betrieblichen Kosten. P2TR-Key-Path unter einem ECDLP-Bruch separat bewerten. [IACR ePrint 2024/1802](https://eprint.iacr.org/2024/1802).

### F4 · Hashbasierte Signaturen und Script-Integration

- Kudinov und Nick, *Hash-based Signature Schemes for Bitcoin*, mit stateful und stateless Varianten. [IACR ePrint 2025/2203](https://eprint.iacr.org/2025/2203), [Volltextspiegel](https://opencryptology.org/2025/2203/text).
- Diskussion zu Script-Bäumen und SHRINCS/P-521 im Dezember 2026. [Design for a Bitcoin cryptography upgrade](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338). Script-Ressourcengrenzen und Verifikationsschnittstelle. [Handling PQ signatures on the stack](https://delvingbitcoin.org/t/handling-pq-signatures-on-the-stack/3128).
- Entwicklerdiskussion über optionale Zweige und Auswirkungen auf Privacy und Kompatibilität in P2MR. [Bitcoin Development Mailing List](https://groups.google.com/g/bitcoindev/c/p8AVEmAtWdA/m/24Mu8GbBDgAJ).

### F5 · Rettung, Historie und öffentliche Timestamps

- [OpenTimestamps](https://opentimestamps.org/) beschreibt gebündelte, unabhängig überprüfbare Bitcoin-Zeitstempel. Ein Zeitstempel allein ist keine aktive Spend-Regel.
- Paradigm, [PACTs](https://www.paradigm.xyz/writing/pacts-protecting-your-bitcoin-from-a-quantum-sunset). Salting, BIP-322-Kontrollbeweis, Bitcoin-Inklusion und vorgeschlagene Rescue-Prüfung.
- [Commit-Reveal for PQ Migration](https://delvingbitcoin.org/t/commit-reveal-for-pq-migration/2419/1), Diskussion zu Commit-Veröffentlichung und späterer PQ-Migration. [DropKick](https://conduition.io/bitcoin/dropkick/), explorativer Rescue-Entwurf mit BIP32-Wissensasymmetrie und Risiken nach Reveal. [PQOP](https://delvingbitcoin.org/t/pqop-preserving-historical-bitcoin-ownership-through-confidential-pre-quantum-commitments/3306), Vorschlag vertraulicher Vorab-Eigentums-Commitments.
- [Sundial](https://github.com/yacinealloul/bips/blob/sundial/bip-sundial.md), unabhängiger Arbeitsentwurf für versiegelte Epochen und vorab festgelegte Autorisierungsbedingungen. Vergleichbar insbesondere bei Fragen nach Cutoff, Historie und Liveness. Die Quelle ist ein Vorschlagsbranch.

### F6 · Zustandsbeweise und weitere Forschung

- Dryja, *Utreexo: A dynamic hash-based accumulator optimized for the Bitcoin UTXO set*. Verdeutlicht die Verlagerung von Zustand zu Zeugen sowie die Anforderungen an Aktualisierung. [IACR ePrint 2019/611](https://eprint.iacr.org/2019/611), [öffentliche Entwurfsspezifikation](https://github.com/utreexo/biptreexo/blob/main/bip-0182.md).
- *Glock: Garbled Locks for Bitcoin*. Vergleichspunkt für Hashlocks und ausdrucksstärkere Nachweise mit zusätzlicher kryptografischer Struktur. [IACR ePrint 2025/1485](https://eprint.iacr.org/2025/1485).
