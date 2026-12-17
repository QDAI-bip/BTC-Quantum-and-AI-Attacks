# BIP Q-Day

## [Read the proposal — Bitcoin’s Truthchain as an Approach to Defend against Quantum and AI Threats](01-Current-Proposal/PROPOSAL.md)

**Discussion draft v0.1 · 16 December 2026**

**License: CC0 1.0 Universal: You may copy, modify, and reuse the project's original material without attribution - a credit is appreciated but optional**

If an attacker could forge a Bitcoin signature, could Bitcoin’s own block history still help distinguish the payment Alice authorized from a payment to someone else?

Start with [Alice, Bob and Malfoy](01-Current-Proposal/PROPOSAL.md#3-alice-bob-and-malfoy) or go directly to the [26 research questions](01-Current-Proposal/OPEN-QUESTIONS.md).

The Core Idea
 
Imagine needing a second factor to validate a bitcoin transaction. That factor being a hash derived from inter alia a set of secrets that are inscribed into a bitcoin UTXO. The set of secrets will “rotate“ with the block height so that only one of the secrets will be eligible for a predefined block-height-window.
 
Once the sender has anchored the hash of the eligible secret and the information of the planned transaction into the blockchain and the eligibility period for the secret has passed (plus maybe 1 or 2 blocks to defend against Re-org attacks), the actual transaction C will be spent. Beforehand the wallet checks that the second factor, that is now anchored into the blockchain, is correct, I.e. not manipulated. If it is manipulated, the wallet alerts the user. He will then have to anchor another second factor and try again.
 
An AI- or Quantum-attacker may forge a signature — but that alone should not enable the theft of the protected bitcoin.
 
•            If Transaction A is compromised, Transaction C is never disclosed by the wallet.
•            If Transaction A is correctly anchored and the authorization window securely closed, compromising the signing key should no longer enable the redirection of funds. And the disclosed secret is no longer valid for the block height at that time. And since the second factor is linked to the receiver, an attacker cannot make use of the anchored authorisation hash.
 
Therefore, both stages are linked by the precommitted, block-height-dependent secret.
 
Bitcoin’s own blockchain becomes part of its defense mechanism.
 
Side note: Using the second factor will be optional by the wallet. A user spending a small UTXO only to pay for a coffee will not have to rely on this complex set up. He can simply opt out.

## Explore the project

| Section | What you’ll find |
| --- | --- |
| [01 · Current proposal](01-Current-Proposal/README.md) | The English paper, its assumptions, and the proposed sequence of events. |
| [02 · Technical research](02-Technical-Research/README.md) | Research notes, comparisons, data and models, primarily in German. |
| [03 · Development history](03-Development-History/README.md) | Earlier papers, dated decisions and alternatives that were set aside. |

This is a research proposal. Earlier models use different assumptions and figures. The paper describes a security hypothesis that still needs independent review.

[Contribute](CONTRIBUTING.md)  ·  [Change log](CHANGELOG.md)
