# BIP Q-Day

![Bitcoin defends itself from within. Under BIP Q-Day, nodes would check a signed payment against an earlier commitment on Bitcoin's own blockchain.](BIP-Q-Day-Overview.png)

### BIP Q-Day - How It Works

BIP Q-Day proposes an optional second layer of authorization for Bitcoin. Its goal is to protect funds even if future advances in quantum computing or AI-assisted cryptanalysis using conventional computers make it possible to recover private signing keys.

Users can choose which funds they want to protect. Ordinary and protected bitcoin can coexist within the same wallet. Users may prefer conventional Bitcoin payments for everyday purchases and additional protection for long-term savings. Once protection is enabled for an output, it cannot be bypassed when spending it.

When Alice wants to send protected bitcoin to Bob, her wallet prepares the payment and generates a small authorization commitment. This commitment is linked to the intended payment, including the recipient's address and the amount to be transferred, as well as a secret that changes according to Bitcoin's block height.

The authorization commitment is then recorded on the Bitcoin blockchain through a registration transaction (Transaction A). Alice can use a third-party timestamping service that combines multiple users' commitments in a single transaction. Alternatively, she can publish the commitment herself. Neither approach requires her to share her private key or secret.

At this stage, the authorization commitment itself reveals neither the recipient nor the value of the intended payment. An observer monitoring the mempool cannot directly determine from the commitment whether it precedes a minor payment or the transfer of a substantial amount of bitcoin.

The blockchain itself provides the timestamp. No trusted intermediary or external clock is required.

After the required confirmation period, Alice's wallet broadcasts the actual payment transaction (Transaction C). It includes both the conventional Bitcoin signature and the additional authorization proof, revealing the previously committed secret. By the time the secret is revealed, its registration window has already closed. Under the proposed security assumptions, the disclosed secret should therefore no longer be useful to an attacker seeking to authorize a different payment.

Bitcoin nodes independently verify that the authorization commitment previously recorded through Transaction A was included within the required block interval. They also verify that the revealed secret corresponds to the correct period and that the original commitment matches the actual payment, including its recipient and amount.

In the current prototype, an authorization remains valid for approximately 100 days. Nodes retain approximately 14 days of relevant blockchain history, plus additional reserves. Older blocks can be retrieved when necessary.

The fundamental idea is simple. **Possession of the private signing key alone should no longer be sufficient to spend protected bitcoin.**

### Implementation and Current Status

BIP Q-Day has progressed beyond a theoretical proposal. A working reference implementation based on Bitcoin Core v32.1 has been developed and successfully tested in a controlled regtest environment.

With the proposed consensus changes implemented, participating nodes successfully verified and enforced the additional authorization requirements in the tested scenarios. This demonstrates the technical feasibility of integrating the proposed mechanism into Bitcoin's existing validation framework.

The implementation has undergone an AI-assisted code review, followed by targeted corrections and successful regression testing. All eight targeted regression test groups passed on the corrected implementation.

Independent cryptographic evaluation and broader network testing remain outstanding.

### Next Research Priorities

Following the publication of the current reference implementation (K1/AUTH-M UR1-R1), our next research phase will focus on two areas.

**Privacy and on-chain data efficiency.** We will investigate whether the current authorization commitment can be reduced to a standard 32-byte hash, making it less distinguishable from ordinary OP_RETURN timestamping entries while preserving the required security properties and acceptable node validation costs.

**Payment flexibility.** In the current implementation, Alice commits to a specific payment when registering Transaction A. We will investigate whether Alice can subsequently change her intended recipient by registering a new authorization transaction (Transaction A1). Upon Alice's final approval, Transaction C would then reference the new authorization instead of the original one. The objective is to enable users to change their payment instructions without having to wait approximately 100 days for the original authorization to expire.

Both research directions will be evaluated against the security requirements of the existing reference implementation. The current tested implementation will remain available as a reference. Any resulting changes will be documented, tested and published separately.

Broader network testing through a private Signet deployment is planned for a subsequent phase.

### Technical Reference and Evidence

UR1-R1 is a working Bitcoin Core v32.1 regtest research prototype for delayed payment authorization. It implements the K1 carrier with AUTH-M, including the P2 and Section 7 changes, using synthetic data on an isolated test chain.

| Start here | What you will find |
| --- | --- |
| [Protocol draft](02-Technical-Research/UR1-R1/BIP_ENTWURF_K1_AUTHM_14400_P2.md) | The P2 and Section 7 rules used by UR1-R1, in a release-facing draft. |
| [Build and reproduce](02-Technical-Research/UR1-R1/REPRODUCE.md) | The pinned upstream revision, source patch, checksums and existing functional tests. |
| [Evidence](02-Technical-Research/UR1-R1/evidence/README.md) | Eight selected functional test groups passed on the regular macOS regtest build. |
| [First Ultra Review](02-Technical-Research/UR1-R1/REVIEW-01.md) | The code review findings and their resolution in UR1-R1. |
| [Open research questions](01-Current-Proposal/OPEN-QUESTIONS.md) | Privacy and on-chain data efficiency, payment flexibility, security assessment, archive availability, resource use and proposed recovery. |

The tests establish the behavior of the documented fixtures. The first Ultra Review covered the code and related documentation. An independent cryptographic security assessment is still pending. Use the prototype on regtest with synthetic data.

The [16 December 2026 discussion draft v0.1](01-Current-Proposal/PROPOSAL.md) is the historical starting point. The [changelog](CHANGELOG.md) records which results belong to each development stage.

[Version manifest](02-Technical-Research/UR1-R1/VERSION.md) · [License notices](02-Technical-Research/UR1-R1/licenses/README.md) · [Contributing](CONTRIBUTING.md)
