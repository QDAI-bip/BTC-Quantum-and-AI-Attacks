# Open research questions

## Next research priorities

- **Privacy and on-chain data efficiency.** Can the authorization commitment be reduced to a standard 32-byte hash, so it is less distinguishable from ordinary OP_RETURN timestamping entries while preserving the security requirements of UR1-R1 and acceptable node validation costs?
- **Payment flexibility.** Can a user register a new authorization, Transaction A1, for a different recipient and have the final payment, Transaction C, reference A1 without waiting approximately 100 days for the original authorization to expire? Which wallet approval and authorization conditions must hold to preserve the existing protection?

These questions follow publication of the tested UR1-R1 reference implementation. Any resulting changes will be documented, tested and published separately. A private Signet deployment for broader network testing is planned for a subsequent phase. [Project priorities](../README.md#next-research-priorities)

## Other open questions for UR1-R1

- **Independent cryptographic security assessment.** Review the assumptions behind payment binding, secret disclosure and the availability of authenticated history.
- **Archive availability.** Determine how often a node lacks sufficient information about peers with the required history and what limits apply to retrieval and relay.
- **Resource use.** Measure disk reads and lock contention during reorg-driven mempool checks under representative conditions. UR1-06 remains open. UR1-07, reuse of tagged-hash prefixes, remains a deferred efficiency item.
- **Recovery beyond the reserve calendar.** Specify the proposed post-quantum recovery path and determine its additional regular transaction weight.
- **Deployment and compatibility.** Review activation, mixed-node behavior and migration before considering any production deployment.
- **Evidence coverage.** The eight regular R1 groups have passed. The full predecessor P2 matrix, including specialized daemon runs, remains evidence for P2.

The Section 7 verdict rule and the N3 local mempool behavior are settled for this reference profile.

## Historical discussion questions · v0.1

[Proposal v0.1](PROPOSAL.md)  ·  [Full discussion](PROPOSAL.md#8-boy-cries-wolf-and-wolf-cries-help)  ·  [Invitation to collaborate](PROPOSAL.md#9-concluding-remarks-and-invitation-to-collaborate)

Each topic links to the corresponding section in the paper.

### Questions 1–15

| Topic | Question |
| --- | --- |
| [1. Secret generation](PROPOSAL.md#1-secret-generation) | How can we efficiently generate and manage block-height-dependent secrets covering a period of at least 100 years? |
| [2. UTXO commitment](PROPOSAL.md#2-utxo-commitment) | What is the most efficient way to link all these future secrets to a UTXO when it is created? |
| [3. Proof size](PROPOSAL.md#3-proof-size) | How can we minimize the amount of data needed in Transaction C to prove that a revealed secret is valid? |
| [4. Block windows](PROPOSAL.md#4-block-windows) | What is the optimal length of the authorization and spending windows? |
| [5. Payment authorization](PROPOSAL.md#5-payment-authorization) | Which transaction details need to be included in the hash to ensure that the intended payment cannot be redirected or otherwise altered? |
| [6. Timestamping](PROPOSAL.md#6-timestamping) | How can existing OP_RETURN timestamping services be integrated into the model without introducing a trusted third party? |
| [7. Historical verification](PROPOSAL.md#7-historical-verification) | How can Bitcoin nodes verify the earlier authorization efficiently, without maintaining a large additional database? |
| [8. Wallet recovery and state management](PROPOSAL.md#8-wallet-recovery-and-state-management) | Can the blockchain itself provide the necessary state information so that a wallet can be safely restored from its original backup alone? |
| [9. Failed payments](PROPOSAL.md#9-failed-payments) | How should wallets handle delayed, rejected or unconfirmed transactions “C”, particularly after a secret has already been revealed? |
| [10. Long-term recovery](PROPOSAL.md#10-long-term-recovery) | How can Bitcoin remain spendable after the 100-year secret calendar expires? |
| [11. Bitcoin integration](PROPOSAL.md#11-bitcoin-integration) | What is the simplest way to implement the necessary consensus changes without modifying the existing block and transaction formats? |
| [12. Resource efficiency](PROPOSAL.md#12-resource-efficiency) | How close can we get to the size of an ordinary Bitcoin transaction? |
| [13. Security](PROPOSAL.md#13-security) | Are there weaknesses or scenarios in which the proposed mechanism fails, particularly when classical private keys are assumed to be fully compromised? |
| [14. Future attack capabilities](PROPOSAL.md#14-future-attack-capabilities) | Should we already prepare for a scenario in which quantum computers or AI-assisted attacks become so fast and inexpensive that reliably recording the payment authorization (“Tx A”) within a block interval becomes impractical? |
| [15. Quantum-resistant fallback](PROPOSAL.md#15-quantum-resistant-fallback) | Could we implement an optional quantum-resistant signature path from the outset, allowing the owner to spend the protected UTXO directly if the historical authorization mechanism becomes unreliable? |

### Additional questions 16–26

The author retained these AI suggestions for discussion and explicitly leaves their relevance open for review.

| Topic | Question |
| --- | --- |
| [16. Multiple inputs](PROPOSAL.md#16-multiple-inputs) | How should one payment combine several protected inputs with different schedules? |
| [17. Address reuse](PROPOSAL.md#17-address-reuse) | If two deposits arrive at the same address years apart, do they assign the same deadline to each shared secret? |
| [18. Multiple devices](PROPOSAL.md#18-multiple-devices) | Can two offline wallets accidentally approve different payments under the same secret? |
| [19. Fee changes](PROPOSAL.md#19-fee-changes) | What can a wallet safely do when the fee rate rises after registration? |
| [20. Privacy](PROPOSAL.md#20-privacy) | Which links between the carrier, the protected UTXO and C become visible before and after disclosure? |
| [21. Denial of service and censorship](PROPOSAL.md#21-denial-of-service-and-censorship) | How many paid retries can a user tolerate if entries arrive late or proofs are withheld? |
| [22. Node resource consumption](PROPOSAL.md#22-node-resource-consumption) | What is the worst-case cost of validating a full block of these spends? |
| [23. Inheritance and loss of secrets](PROPOSAL.md#23-inheritance-and-loss-of-secrets) | Can heirs recover the funds with the intended backup material if the calendar seed is lost? |
| [24. Migration](PROPOSAL.md#24-migration) | How can existing holders move funds into protected outputs? |
| [25. Chain reorganizations](PROPOSAL.md#25-chain-reorganizations) | How many blocks should separate the last eligible registration block from disclosure? |
| [26. Independent implementation and verification](PROPOSAL.md#26-independent-implementation-and-verification) | Can an independent implementation reproduce the size estimates and validity decisions at every window boundary? |

[General research principles](PROPOSAL.md#general-research-principles)  ·  [How to contribute](../CONTRIBUTING.md)
