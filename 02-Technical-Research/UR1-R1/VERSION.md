# Version manifest · UR1-R1

| Item | Identifier |
| --- | --- |
| Bitcoin Core base | v32.1 · `f0de87f040621468b956f01f526a43a010310501` |
| P2 and Section 7 review input | `7d738879134e49a91fd7dee064f215ed1990e612` |
| Correction patch in the research record, SHA-256 | `f2dff8bfac27c8a660fee631ded57fff9c472e768a2fe4f42390ab4bfd2efb5d` |
| Composed Core patch, SHA-256 | `383c5bf595f6407bfeee69357dc7622b88134c2b533ef07bc306e02c0b07dbe5` |
| Public reconstruction manifest, SHA-256 | `2d8f005dd6d3275d42aa7e3fb4f962e1b3828dedc539c227978735cff8c6d2d9` |
| Original research reconstruction manifest, SHA-256 | `2039ae798be3e937a7dcc2484b65e146d73ff9e6ff6067aced0fbdc867dbd112` |
| Release-facing P2 and Section 7 draft, SHA-256 | `8d806c9b9ca1006f873762a796f748a6aa911aea0427440e15f0e42faad03cf3` |
| Original research draft, SHA-256 | `ac57cbbca221fe137db1dc9da65458b9cc368334d1656f7b15ce4c069a9dc750` |
| Tested local Release daemon, SHA-256 | `5edbaed7465f73885e575581530d034126074cc44db7ae303a46c255562dfde1` |

The [Core patch](bitcoin-core-ur1-r1.patch), 17 project tools and fixtures and the build wrapper reconstruct the 3,066 technical paths in [SOURCE-SHA256SUMS](SOURCE-SHA256SUMS). Their expected hashes are unchanged from the verified research reconstruction. The original research manifest also pinned the original draft. This package provides an editorial rendering of that draft separately, with the same technical rules. The reconstruction check compared source contents only. The build and test evidence comes from the earlier fixed R1 tree.

Run `shasum -a 256 -c SHA256SUMS` from the repository root to verify the candidate's file list. The [reproduction guide](REPRODUCE.md) verifies the reconstructed sources separately. The [evidence index](evidence/README.md) records the scope of the functional results.
