# Bitcoin’s Truthchain as an Approach to Defend against Quantum and AI Threats

*Exploring Bitcoin’s own timechain as an additional authorization layer (second factor) against quantum and AI attacks*

**Version 0.1 — Preliminary Discussion Draft**

> Bitcoin gives us a record of events that becomes increasingly difficult to alter. Why not make use of this fact and– following the ethos of Bitcoin – try to find an answer to AI and Quantum attacks from within the closed ecosystem of Bitcoin itself?

## 0. Introduction – skip if you wish

I am a Bitcoin enthusiast concerned about the long-term security of Bitcoin, particularly in light of potential advances in quantum computing and (AI-driven) cryptanalysis and attacks. Since I am neither a cryptographer nor a computer scientist nor a programmer, I did not pursue a defense from those angles. Those are in much better hands (with much brighter minds). However, that lack of expertise led me to think freely about and then investigate an approach against those attacks from outside of those fields. And perhaps therein lies a quantum of truth that I can hand to the experts to carry forward.

I am standing on the shoulders of giants – especially with the BIP proposals that exist regarding the topic – but I have reached my limitations. My approach is actually fairly simple – but there is one (rather big) Lego brick that is missing. And, in my opinion, that is where the music plays. I think I have found a fit, but I am not sure. How can Bitcoin nodes verify the earlier authorization efficiently when the payment is made?

I am fully aware that not all questions have been answered (yet). However, in the interest of time I have come to the conclusion that now is the time to publish this approach as a discussion paper.

I will continue to pursue this approach but I need your help.

## 1. The Basic Idea

I have been exploring a rather simple thought:

Why not secure Bitcoin transactions by using a second factor (2FA)?

A second factor that is random and unknown to an attacker could provide protection against hypothetical vulnerabilities of Bitcoin’s underlying cryptography. The hypothetical weak spot to an AI or quantum attacker would be the accessibility of the private key once the public key is disclosed. But what if, even with such a private key, an attacker could only spend the bitcoin with the eligible secret? Eligible is the keyword. If the second factor, the secret, were valid for registering an authorization only within a certain, predefined block-height window, disclosing it after that window has closed should no longer allow anyone to register a new authorization with it.

I have come to the conclusion that the eligibility of such a second factor cannot depend on the transaction itself or on something a user can freely choose when spending. It needs to depend on an objective and (more or less) easily verifiable condition. And such a condition should come from within Bitcoin itself.

I have come to the conclusion that this condition is the block height combined with the spending rules of a UTXO (unspent transaction output).

Thus, a node verifying an attacker’s validly signed transaction, even with the disclosed secret, would reject it if the attacker’s authorization was recorded too late, i.e. the secret would no longer be eligible. The true transaction however would be unaffected.

That would also lead to the somewhat ironic circumstance that Bitcoin itself brings to the table a property that could help defend it against forged signatures, namely the order in which transactions are recorded in its own blockchain.

As a side note, I am leaving out the possibility of a reorganization in the example below. How long the wallet should wait before disclosing the secret one of the open questions. Also because, one, we are, as is, living with such threat, two, that is another vector than the one we need to harden against now, and three, if Re-org Attacks really become a viable thing, then we have much, much bigger problems than trying to defend against forged signatures.

However, a gap of several blocks between the closing of the authorization window and transaction C is needed to reduce this risk. The wallet should disclose the secret only after a fixed number K of further blocks has been built on top of the last block of the window, and nodes should accept transaction C only from that height onwards. Without such a gap, a reorganization of a single block after the disclosure could reopen the window and allow an attacker who can forge signatures to record a competing authorization. With a gap of K blocks, he would have to replace at least K + 1 blocks, which quickly becomes much harder.

I would like to share the following concept as a starting point for discussion, not as a finished solution.

## 2. The Basic Idea – in a Nutshell

Imagine a new Bitcoin output type that requires two conditions to be satisfied for a regular payment.

- A conventional Bitcoin signature
- An additional authorization based on a previously confirmed, seemingly unrelated Bitcoin transaction that carries a hash binding the intended payment to a secret associated with a predefined block-height window

The signature remains necessary. The additional condition is intended to provide protection if the cryptographic security of the signature scheme is compromised.

Both conditions would have to be enforced by Bitcoin’s consensus rules.

The second authorization factor would be inherent to Bitcoin itself, without requiring an external authentication service or a trusted third party, thus relying on the closed ecosystem of Bitcoin, wherein lies the beauty of Bitcoin.

Optional Use of the Additional Authorization Mechanism
 
The proposed mechanism is not intended to be mandatory for all Bitcoin transactions.
 
Wallet software supporting the proposed standard could generate the necessary UTXO secrets by default while allowing users to choose whether individual UTXOs are protected by the additional authorization mechanism.
 
For example, a user may wish to protect long-term savings while keeping smaller amounts of bitcoin available for everyday payments, such as buying a coffee, without the additional transaction costs or waiting periods.
 
Bitcoin's consensus rules would reflect this distinction. If a UTXO is designated as protected, the additional authorization must be verified. Otherwise, the ordinary spending rules apply.
 
In other words, the adoption of the second factor should be optional, but its enforcement, once chosen for a UTXO, must not be.

## 3. Alice, Bob and Malfoy

Imagine Alice uses bitcoin as her savings account but is afraid of Malfoy, who claims to have developed a magic spell that reveals private keys from public ones.

A new Bitcoin format is developed that claims to protect against such spells.

Alice transfers her bitcoin to a new wallet that runs the proposed format.

With the proposed scheme, her new wallet protects her incoming UTXO by an additional authorization mechanism or condition.

Now, she wants to send one bitcoin to Bob.

### Step 1 — Authorization

Alice’s new wallet prepares the payment to Bob. It uses a secret that was committed to her UTXO when the UTXO was created and is eligible only for the respective predefined block-height window. There are a lot more secrets, each committed to another block-height window, but the wallet only needs the one that is associated with the current block-height window.

Her wallet then broadcasts an auxiliary transaction A that prepares for the actual transaction C. Transaction A contains a hash-based commitment to the eligible secret, the UTXO in question and the details of the intended payment to Bob, including the amounts, fees and change. Preferably, transaction A is funded from another UTXO, possibly from another wallet, for reasons of privacy.

Once A is confirmed, the blockchain provides a verifiable record that the authorization for spending the UTXO was registered within the permitted window.

The secret itself remains private.

### Step 2 — Let Bitcoin Establish the Timeline

Alice’s wallet waits until transaction A has been correctly confirmed and checks the recorded commitment itself (the nodes are not involved). Once transaction A is confirmed and the corresponding authorization window for the eligible secret has closed, the wallet checks that the required confirmation depth has been reached and that there is no manipulation within the authorization. Only then does it take the next step.

### Step 3 — Execution

Alice’s wallet now broadcasts transaction C, which sends the bitcoin to Bob.

Transaction C contains the conventional signature, the previously undisclosed secret, the proof linking it to the UTXO and a reference to transaction A.

Bitcoin nodes can now verify that the payment of the UTXO in question to Bob was authorized by transaction A within the correct block-height window.

### Step 4 — What About Malfoy?

Once transaction C is in the mempool, Malfoy can see the disclosed secret. Under our assumption, he can also forge Alice’s conventional signature using his magic spell.

Malfoy also sees that Transaction C points to an older Transaction A within the blockchain.

He now tries to steal the bitcoin that are protected by Alice’s private key. Using his magic spell, he quickly prepares a Transaction “C-Attack” of his own.

However, he knows he would still need a valid additional authorization Transaction A to point to as a second factor.

He cannot use Alice’s Transaction A to steal the bitcoin. He may use the revealed secret that binds transactions A and C for his own Transaction C-Attack. But that would not be sufficient. The secret by itself would not reproduce the commitment in transaction A for a manipulated payment to Malfoy. Alice’s existing authorization A is bound to the secret and the receiver’s address, the amounts and the other payment details.

Being Malfoy, he does not give up. He quickly tries to insert a Transaction “A-Attack” into the blockchain that carries all the necessary (hashed) information to send the bitcoin to himself (especially the “stolen” secret but now also his own receiving address). Even if his transaction were confirmed before Alice’s transaction C, one thing would still be wrong. The secret would no longer be eligible for a new authorization at the block height at which his transaction A-Attack was mined.

The nodes would check the block height at which transaction A-Attack was mined against the window assigned to the disclosed secret. Therefore, they would dismiss transaction C-Attack. Alice’s transaction C remains unaffected.

So, even though the secret is revealed by Alice’s Transaction C (and has to be for the nodes to verify it), Malfoy cannot reproduce a Transaction A-Attack that would fulfil the conditions set by the UTXO to be spent by Transaction C (or C-Attack).

Malfoy could even have prepared multiple Transactions “A-Attack-prepped” to point to with his Transaction C-Attack to be quicker, once the real Transaction C is revealed. He could have even recorded a small transaction in each block. But those would not carry the correct secret originally committed to in Alice’s UTXO either.

As a side note, I first thought two transactions connected by a freely chosen secret would suffice for the proposed new standard given a predefined “block distance” between them. But the possibility of pre-recorded transactionsruled that out and led to the “revelation” that the eligible secret needs to be fixed independently of the later payment.

In conclusion, Malfoy may be able to forge Alice’s signature, but he should not be able to rewrite the established authorization history of Bitcoin.

This is the idea I was exploring: even if Alice’s signature can no longer be trusted, could Bitcoin’s own blockchain provide an additional, independently verifiable reason to accept her intended payment and reject an unauthorized one?

This example illustrates the intended security property, assuming the relevant hash-based commitments remain secure and the relevant blockchain history remains intact. It is not a security proof.

## 4. A More Detailed Description of the Proposed Mechanism

### 4.1 Preparing a Protected UTXO

Alice’s protected UTXO is cryptographically bound to a sequence of secrets, each associated with a specific block height or block-height window.

As the blockchain progresses, different secrets become eligible for new authorizations.

Alice can initiate a payment at any time and to anyone. Her wallet automatically selects the secret corresponding to the current authorization window.

The commitment remains unchanged throughout the lifetime of the UTXO. The destination and other details of a future payment do not need to be known at this stage.

The secrets must remain independent of the security of the conventional signing key. Compromising that signing key must not automatically reveal the additional authorization secrets. This is essential.

The secrets could be derived from a seed, but it should be a different seed from the one the wallet uses for addresses.

Wallet software should allow users to choose between protected and conventional UTXOs, with protection preferably enabled by default.
 
This choice must be established when the UTXO is created and must be binding under Bitcoin‚Äôs consensus rules. A protected UTXO must not be spendable through the conventional signature alone on its regular spending path.
 
An unprotected UTXO, by contrast, remains subject to the ordinary spending rules without requiring an additional authorization.

### 4.2 Why Blockchain-Enforced Timing Matters

A central consideration is that the sender must not be able to freely determine the secret that authorizes transaction C.

The validity of an authorization must rather be determined by the actual block height at which it was recorded, according to rules established before the payment is initiated.

Once that window has closed and the required confirmation depth has been reached, the corresponding secret may be disclosed without making it eligible for new authorizations in subsequent windows.

The blockchain does not merely record the authorization. It determines when the authorization is eligible.

### 4.3 Transaction A — Authorization

Transaction A contains a hash-based commitment binding together the following three elements.

- The secret associated with the relevant block-height window.
- The protected UTXO or UTXOs.
- The intended payment and its security-relevant parameters.

If multiple protected UTXOs are involved, their respective secrets must be included in the authorization.

### 4.4 Confirmation and Verification by the Wallet

The wallet waits until transaction A is included in the blockchain. It verifies that the confirmed authorization matches the commitment it originally calculated and that the relevant transaction parameters have not been manipulated.

Before disclosing the secret, the wallet also checks the entire window for a different payment authorized under the same secret, for example from another device.

If the verification fails, the wallet does not disclose the secret and does not broadcast transaction C. Instead, it may restart the authorization process within an eligible window, preferably using a different funding UTXO.

The confirmation of transaction A alone is therefore not sufficient to trigger the publication of transaction C.

### 4.5 Deferred Verification — Verify Only When Necessary

At this stage, transaction A merely records a cryptographic commitment. The underlying secret remains private.

Transaction A would still be subject to Bitcoin’s ordinary transaction validation rules. Only the authentication of its intended function as an additional authorization factor would be deferred.

> Record first. Reveal later. Verify only when used.

### 4.6 Transaction C — Execution

The validating nodes would independently verify the following conditions.

- The disclosed secrets correspond to the commitments of the protected UTXOs.
- Transaction A was confirmed within the block-height window assigned to the respective secrets.
- The authorization window has closed and the required confirmation depth has been reached.
- The commitment in A authorizes the actual payment made by C, including its security-relevant parameters.
- The conventional signature is valid.

Any change returned to the owner could be protected by a new set of secret commitments.

### 4.7 Failed Payments and Repeated Attempts

If transaction C has already been broadcast, the wallet must take account of how long it remains valid. Once the spending window has expired, the wallet can retry with a new secret if the UTXO remains unspent.

### 4.8 The Intended Security Property and Its Assumptions

Once the authorization window has closed, the disclosed secret should no longer be usable to establish a new authorization within that window, assuming the relevant blockchain history remains intact. An existing authorization should also be valid only for the payment to which it was originally committed.

The blockchain can show where an authorization was recorded. It cannot prove that the wallet kept the secret private until the window closed.

> This is a security hypothesis, not a proven security property.

## 5. Refining the Idea — Does Transaction A Have to Exist?

As an iterative refinement of the original A/C model, I identified a second possible approach.

### 5.1 OP_RETURN Timestamping

Instead of funding a separate transaction A, Alice could use a compatible timestamping service to record the hash binding her UTXO, its block-height-dependent secret and the details of her intended payment in an OP_RETURN output.

The underlying security mechanism remains unchanged. Once the relevant block window has closed and her wallet has verified the confirmed commitment and the required depth, Alice publishes Transaction C and reveals the secret.

This approach could significantly reduce the amount of additional on-chain data without introducing a trusted third party.

### 5.2 Third-Party Funding and Aggregated Authorizations

Another wallet could include Alice’s commitment in a transaction it already intends to make. Several users could share one OP_RETURN output. If only a common Merkle root is recorded, Alice’s wallet would also need a proof of inclusion and a way to check for conflicting authorizations.

### 5.3 Independent Self-Funded Authorization

If no timestamping service is available, Alice can fall back to creating her own transaction A, provided she has a separate UTXO to fund it.

### 5.4 Limitations of Existing Timestamping Services

Could a service such as OpenTimestamps be adapted to a three-block window? The wallet would need to verify actual inclusion within that window. A promise to timestamp the commitment later would not suffice. This might play into how large a block-height-window has to be.

## 6. Potential Benefits and Trade-Offs

Would Alice be prepared to wait a few blocks before spending bitcoin from her savings account? Whether the same delay is acceptable for an everyday payment is another question.

### 6.1 Transaction Size and Confirmation Delays

For one protected input and two outputs, our preliminary estimates for a single successful payment are as follows.

- 291 vB for transaction C alone, excluding the earlier authorization via third parties.
- 379 vB in total if the existing transaction carries an additional 88 vB.
- 498 vB in total if Alice funds a separate transaction A of 207 vB.

These estimates exclude the creation of the protected UTXO. The model allows three blocks to register the authorization, whereas transaction C may be confirmed at its own time.

### 6.2 Privacy and the Cost of Verification

Funding A separately could reduce the visible connection to the protected funds until C is published. Once C points to A, the two transactions can be linked. How much recent history would nodes have to retain and how much work would it take to verify each payment?

### 6.3 Long-Term Usability and Recovery

What happens if Alice loses the seed for her second factor, or the last window passes? One option is to provide for an independent quantum-resistant spending path when the UTXO is created. Alice would need the keys for that path. The earlier authorization would no longer be required.

## 7. Related Work and Existing Proposals

Sundial was brought to my attention just as I was finishing this draft. At first glance, the main difference seems to be that Sundial uses hash-based authorization in place of a conventional Bitcoin signature on its regular spending path, while my proposal keeps the signature and requires a second, independent authorization enforced through Bitcoin’s block history. I haven’t had the time or capacity to check that comparison as carefully as I’d like. I’ve grown more uneasy with each additional day of delay, so I’ve decided to share this preliminary draft now. I’d welcome corrections from anyone who knows Sundial well.

Fawkescoin is an earlier example of committing to a payment before disclosing the information needed to complete it. SHRINCS is of particular interest to us because it combines a stateful signing path with a stateless alternative.

Other useful points of comparison are BIP 360 for public-key exposure, BIP 141 for witness versions and FIPS 205 for the SLH-DSA signature considered as a fallback.

## 8. Boy Cries Wolf and Wolf Cries HELP

I am not a cryptographer or a computer scientist. And I need your help.

The basic idea is established, but several technical questions remain open. There may be better solutions. I would particularly welcome contributions in the following areas. For each question, I have outlined the current approach and, where available, alternative solutions considered during the research with AI.

### 1. Secret generation

How can we efficiently generate and manage block-height-dependent secrets covering a period of at least 100 years?

- Current approach: Generate secrets deterministically from a separate seed for the second factor, with a different secret for every three blocks.
- Alternatives considered: Hash-chain constructions; optimized hash-based constructions inspired by SHRINCS.

### 2. UTXO commitment

What is the most efficient way to link all these future secrets to a UTXO when it is created?

- Current approach: Commit to all future secrets through a single cryptographic root when the UTXO is created.
- Alternatives considered: A conventional Merkle tree; a more compact hash-chain construction.

The commitment should remain small regardless of the number of future secrets.

### 3. Proof size

How can we minimize the amount of data needed in Transaction C to prove that a revealed secret is valid?

- Current approach: A cryptographic proof linking the revealed secret to the original UTXO commitment.
- Alternatives considered: Optimized hash-tree constructions developed in our previous research; cryptographic building blocks from SHRINCS.

A conventional Merkle tree appears feasible, but there may be considerably more efficient solutions.

### 4. Block windows

What is the optimal length of the authorization and spending windows?

- Current approach: Three blocks per authorization window, with the secret changing continuously from one window to the next.
- Alternatives considered: Longer authorization windows; separate authorization and spending windows of different lengths; binding a second hash into the authorization (“Tx A”) that links to the secret and to the one that comes after the current one so to prolong the window that the authorization can be mined. Could an attacker use that to his advantage?

The authorization window must close before the corresponding secret is revealed.

### 5. Payment authorization

Which transaction details need to be included in the hash to ensure that the intended payment cannot be redirected or otherwise altered?

- Current approach: Bind the block-height-dependent secret to the UTXO and the intended transaction, including the recipient, amounts, fees and change.
- Open question: What is the smallest set of transaction information that provides sufficient security?

### 6. Timestamping

How can existing OP_RETURN timestamping services be integrated into the model without introducing a trusted third party?

- Current approach: Use a compatible timestamping service to record the payment authorization in the blockchain.
- Alternatives considered: A separate Transaction A containing an OP_RETURN commitment; direct inclusion in another suitable Bitcoin transaction.

The owner must remain able to act independently of external services.

### 7. Historical verification

How can Bitcoin nodes verify the earlier authorization efficiently, without maintaining a large additional database?

- Current approach: Maintain only the historical information relevant to the short authorization and spending windows.
- Alternatives considered: A rolling index of relevant commitments; proof-based verification of historical block inclusion.

The objective is to minimize additional storage and computational requirements for Bitcoin nodes. But what if I simply want to anker a secret into the blockchain but transact 10 years later pointing to that authorization secret?

### 8. Wallet recovery and state management

Can the blockchain itself provide the necessary state information so that a wallet can be safely restored from its original backup alone?

- Current approach: Derive the relevant secret from a separate seed, using the current block height to select the window, rather than relying exclusively on a locally maintained counter.
- Alternatives considered: Local state management as used by stateful hash-based signature schemes; an independent stateless recovery path.

We would particularly welcome research into whether our approach could also improve the state management of existing hash-based signature schemes.

### 9. Failed payments

How should wallets handle delayed, rejected or unconfirmed transactions “C”, particularly after a secret has already been revealed?

- Current approach: Allow the authorization to expire, check that the UTXO remained unspent and retry using a new secret in a later block window.
- Alternatives considered: An alternative funding UTXO for Transaction A; switching from external timestamping to a self-funded Transaction A.

A failed payment should not result in permanently locked funds.

### 10. Long-term recovery

How can Bitcoin remain spendable after the 100-year secret calendar expires?

- Current approach: An independent quantum-resistant recovery path that does not require the original calendar secrets and can be restored from a static wallet backup.
- Alternatives considered: A standardized hash-based signature scheme such as SLH-DSA; the stateless recovery mechanism developed for SHRINCS.

Transaction size is of secondary importance for this exceptional spending path.

### 11. Bitcoin integration

What is the simplest way to implement the necessary consensus changes without modifying the existing block and transaction formats?

- Current approach: Continue using the existing Bitcoin transaction structure and OP_RETURN, while extending the rules for validating protected UTXOs.
- Alternatives considered: A new witness version; an extension of Bitcoin’s scripting capabilities.

I would prefer an implementation that requires as few changes to Bitcoin Core as possible.

### 12. Resource efficiency

How close can we get to the size of an ordinary Bitcoin transaction?

- Current approach: Use external OP_RETURN timestamping to avoid the overhead of a separate Transaction A wherever possible.
- Alternatives considered: A standalone A/C model; more compact commitment and proof constructions.

Our latest preliminary calculations suggest approximately 291 vBytes for Transaction C and 498 vBytes for the standalone A/C model with classical funding of A. The additional proof requirements for external timestamping still need to be determined.

### 13. Security

Are there weaknesses or scenarios in which the proposed mechanism fails, particularly when classical private keys are assumed to be fully compromised?

- Current approach: Combine the classical signature with an independently committed, block-height-dependent secret and a previously confirmed payment authorization.

The security of the protected UTXO must be distinguished from the availability and security of the transaction used to record the authorization.

We particularly welcome independent security reviews and identification of weaknesses in the underlying assumptions.

### 14. Future attack capabilities

Should we already prepare for a scenario in which quantum computers or AI-assisted attacks become so fast and inexpensive that reliably recording the payment authorization (“Tx A”) within a block interval becomes impractical?

- Current approach: Keep the funding and recording of the authorization independent of the protected UTXO.
- Alternatives considered: Fallback by bypassing the historical authorization mechanism through an independent quantum-resistant spending path.

It remains important to distinguish attacks on the funding mechanism from broader attacks on transaction inclusion.

### 15. Quantum-resistant fallback

Could we implement an optional quantum-resistant signature path from the outset, allowing the owner to spend the protected UTXO directly if the historical authorization mechanism becomes unreliable?

- Current approach: Provide an independent quantum-resistant spending option that the owner can voluntarily use at any time, including before the 100-year period expires.
- Alternatives considered: A standardized post-quantum signature scheme; a more compact post-quantum signature scheme, provided its security is sufficiently established.

This fallback should not require Transaction A or the disclosure of a calendar secret.

The following questions were suggested by AI. I’ve kept them because reviewers may see connections I’ve missed. I’d welcome feedback on which ones are relevant to this proposal.

### 16. Multiple inputs

How should one payment combine several protected inputs with different schedules? Compare separate proofs with a shared commitment that preserves an independent check for every input.

### 17. Address reuse

If two deposits arrive at the same address years apart, do they assign the same deadline to each shared secret? Compare a fixed schedule start with mandatory fresh addresses and measure the remaining lifetime of late deposits.

### 18. Multiple devices

Can two offline wallets accidentally approve different payments under the same secret? The current design requires a full check for conflicting entries. Compare this with explicit coordination between devices.

### 19. Fee changes

What can a wallet safely do when the fee rate rises after registration? The reference path fixes the fee through the inputs and outputs. Compare a fresh authorization with a separate transaction paying for faster confirmation.

### 20. Privacy

Which links between the carrier, the protected UTXO and C become visible before and after disclosure? Compare separate funding, shared carriers and a possible check value used to coordinate devices.

### 21. Denial of service and censorship

How many paid retries can a user tolerate if entries arrive late or proofs are withheld? Compare changing carriers, waiting for another window and using the reserve.

### 22. Node resource consumption

What is the worst-case cost of validating a full block of these spends? Measure hash operations, signature checks, memory and disk access for both short and long proof paths.

### 23. Inheritance and loss of secrets

Can heirs recover the funds with the intended backup material if the calendar seed is lost? Specify which keys and public data each path needs and what happens if the conventional signing key is also lost.

### 24. Migration

How can existing holders move funds into protected outputs? This proposal protects funds only after receipt into a protected UTXO. A safe transition for already exposed keys requires separate analysis.

### 25. Chain reorganizations

How many blocks should separate the last eligible registration block from disclosure? Reassess the three-block spending window if a reorganization can reopen a period after its secret has become public.

### 26. Independent implementation and verification

Can an independent implementation reproduce the size estimates and validity decisions at every window boundary? Publish test vectors for both successful and failed attempts, including restores, multiple devices and delayed blocks.

### General Research Principles

The objective is not necessarily to reinvent existing cryptographic mechanisms. Wherever possible, we would prefer to use established building blocks and benefit from existing research.

We are open to replacing individual components of the proposed mechanism. However, changes to the fundamental architecture should offer a substantial improvement without increasing overall complexity or compromising security.

Security, simplicity and minimal changes to Bitcoin should take priority over further reductions in transaction size.

The proposed solutions and transaction sizes remain preliminary research results, not a fully validated protocol specification.

## 9. Concluding Remarks and Invitation to Collaborate

We would particularly like to understand whether Bitcoin’s existing transaction structures and UTXO set could provide most of the functionality required by this concept.

We do not claim to have solved Bitcoin’s quantum security problem, nor do we claim that the underlying ideas are entirely new.

We would welcome critical feedback, references to related work, alternative approaches and, above all, collaboration with people who have a deeper understanding of Bitcoin’s consensus rules and cryptography.

Perhaps Bitcoin’s own blockchain can become part of its defense against future cryptographic threats.

The links between files in this repository have been updated and checked, but time constraints meant that older research reports still show some original file names, paths, and commands, which may need to be adapted to the current layout.
