# Regtest evidence · UR1-R1

On 22 December 2026, the project lead ran the eight selected groups against the regular wallet-enabled Release build in a macOS terminal. All eight groups passed and the project lead reported exit status 0.

- [Result CSV](regtest-results.csv) is byte-identical to the runner export.
- [Runner excerpt](regtest-runner-excerpt.txt) reproduces the eight completion lines and elapsed time. The raw log contains local paths and run-directory identifiers.
- The [version manifest](../VERSION.md) records the tested daemon checksum. A checksum identifies the local binary for that run.

The groups cover Section 7 ordering, snapshot handling, peer switching, block template behavior, automatic history retrieval, profile compatibility, pruning and removal of dependent mempool transactions. The earlier sandbox attempt stopped at loopback RPC initialization. The later macOS run reached the functional checks.

The local R1 verification also recorded a successful Release build, the functional framework unit suite, 24 model vectors and 19 rejected invalid startup inputs. The earlier 21-group P2 run used predecessor builds. The functional tests and the code review provide their respective results. Independent cryptographic security assessment remains pending.
