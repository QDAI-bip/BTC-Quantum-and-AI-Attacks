> **Earlier draft · 2026-12-16**  
> [Read the current proposal selected by the author](../../01-Current-Proposal/PROPOSAL.md)

# BIP Q-Day — Can Bitcoin defend itself from within?

Using Bitcoin’s block history as a second factor for authorizing payments

Discussion draft for review, 16 December 2026

## 0. Introduction

What if an attacker could forge a valid Bitcoin signature instantly, even before the owner decided to spend? Could Bitcoin still distinguish the payment the owner authorized from one that sends the same coins elsewhere?

This paper explores a voluntary output type for that scenario. A quantum computer, AI-assisted cryptanalysis or an unforeseen mathematical advance could motivate the question. The proposal makes no prediction about how or when such a capability might arise.

The aim is to invite independent review of a design that would require new Bitcoin consensus rules. The name “BIP Q-Day” is a working title. The design has no assigned BIP number and has not been validated for use with real funds.

## 1. The Basic Idea

Why not require a second factor to spend bitcoin? Imagine that a wallet could commit to a payment while keeping a secret private. Later, anyone could check what the wallet had committed to, but the opportunity to register a different payment with that secret would already have passed.

The key word is “eligible.” Each secret has a predetermined window of block heights during which it can authorize a payment. After that window closes, the secret can still prove what was authorized during it. A later registration using the same secret is ineligible.

The wallet chooses whom to pay and how much. The protected output fixes the schedule in advance, and Bitcoin supplies the clock. A node can check the height of the block that contains the authorization even if the node joined the network years later.

The question for review is whether this separation between registration and disclosure can protect the payment even when the attacker already knows the signing key.

## 2. The Basic Idea in a Nutshell

Imagine a new Bitcoin output type that requires two conditions to be satisfied on its regular spending path.

- A conventional Bitcoin signature under the key committed to by the protected output.

- Proof that an earlier Bitcoin block contains a commitment to this particular payment, made with the secret assigned to that block’s authorization window.

The signature remains necessary. The additional condition is intended to provide protection if the cryptographic security of the signature scheme is compromised.

Both conditions would have to be enforced by Bitcoin’s consensus rules.

No external authentication service is required. An optional reserve path would pair the conventional signature with an independent post-quantum signature if the timed procedure became unavailable.

## 3. Alice, Bob and Malfoy

Alice keeps her savings in bitcoin. Malfoy claims to have invented a spell that reveals private keys from public keys. Alice assumes the spell works and that Malfoy already knows her signing key.

Alice has received bitcoin in a protected unspent transaction output (UTXO), which we will call U. Its terms were fixed when she received the funds.

Now she wants to send one bitcoin to Bob.

### Step 1 — Authorization

Alice’s wallet prepares the payment to Bob. It selects the secret assigned to the current three-block window. For this example, the eligible blocks are 900,000, 900,001 and 900,002.

The wallet commits to U, the secret and the full payment, including Bob’s one bitcoin, Alice’s change and the resulting fee. An auxiliary transaction, A, carries the commitment. Alice can pay for A with a separate small UTXO or ask someone else to carry it.

A is confirmed in block 900,001. Alice’s savings are still in U.

The secret itself remains private.

### Step 2 — Let Bitcoin Establish the Timeline

Alice’s wallet checks the entry. It still has to wait for block 900,002, the last block in which this secret can authorize a payment. Once it has checked that block and ruled out conflicting instructions, it can release the secret under the fixed-history assumption used here.

### Step 3 — Execution

Alice’s wallet now broadcasts transaction C, which sends the bitcoin to Bob.

C spends U. It contains the conventional signature, the previously undisclosed secret, proof that the secret belongs to U’s schedule and a reference to the entry in A.

Nodes can accept C in blocks 900,003 through 900,005 if all the checks pass. C does not have to spend an output of A.

### Step 4 — What About Malfoy?

Malfoy sees C and learns the secret. He can sign any payment he likes. Can he redirect Alice’s bitcoin?

If he points to Alice’s entry, the nodes compare his payment with the commitment. Changing Bob’s address, reducing Bob’s amount or diverting Alice’s change would break the match. Rebroadcasting Alice’s payment would still pay Bob.

If he records a new entry using the disclosed secret, the block height is too late. Even if miners leave C unconfirmed, the registration window for that secret stays closed as long as the relevant blocks remain in place.

What if Malfoy prepared an entry in every block? He could choose his own secrets, but U already specifies which secret qualifies for each window. Under the assumptions below, he could not commit to a different payment with the required secret before learning it.

Malfoy may be able to delay Alice’s payment. If C misses block 900,005, it expires and U remains unspent, assuming no other valid spend. Alice can try again with a fresh secret. The proposed protection concerns where the money can go, not when it will arrive.

This example illustrates the intended security property, assuming the relevant hash-based commitments remain secure and the relevant blockchain history remains intact. It is not a security proof.

## 4. A More Detailed Description of the Proposed Mechanism

### 4.1 Preparing a Protected UTXO

When a protected UTXO is created, it contains a cryptographic commitment to a set of secrets associated with predefined block-height windows or epochs. The same output also binds the signing key, the start of the schedule and any reserve path.

The commitment remains unchanged throughout the lifetime of the UTXO. As the blockchain progresses, different secrets become eligible for authorizing a future payment depending on the block height.

The destination and other details of a future payment do not need to be known at this stage. No recurring transaction is needed to advance the schedule.

The secrets must remain independent of the security of the conventional signing key. Compromising that signing key must not automatically reveal the additional authorization secrets. The reference design uses separate key material. The block height selects a secret and cannot generate it on its own.

### 4.2 Why Blockchain-Enforced Timing Matters

A wallet must be able to choose a payment without being free to substitute an arbitrary secret when it spends U.

Simply recording a secret commitment in the blockchain before broadcasting a payment would not necessarily provide sufficient security. An earlier entry alone does not establish that an authorization is legitimate.

A minimum delay between A and C would leave two questions unanswered. What prevents a signer from using a secret of their own choosing? What prevents a late registration from becoming old enough while the intended payment is delayed?

Each protected UTXO must establish in advance which secrets are eligible for which block-height windows. Each window must have a definite last block.

The validity of an authorization must then be determined by the actual block height at which it was recorded, according to rules established before the payment is initiated.

Bitcoin’s block history determines whether the authorization was recorded while the secret was eligible.

The intended security property arises from the combination of the original secret commitment, blockchain-enforced timing and the binding to the intended payment.

### 4.3 Transaction A — Authorization

When the owner wants to make a payment, the wallet prepares the authorization in the background. We use A for the transaction carrying that authorization, whoever funds it.

The wallet computes a hash-based commitment binding together three elements.

- The secret associated with the relevant block-height window.

- The protected UTXO, identified by its previous transaction ID and output index, with its amount and locking script.

- The intended payment, including all inputs, output scripts, amounts, change and ordering. The input and output totals determine the fee.

A payment with several protected inputs must satisfy each input’s authorization conditions. The most efficient way to combine the proofs remains open.

A separate funding source can keep the protected input out of A. Once C identifies the earlier entry, observers may be able to link the two transactions.

The secret itself is not disclosed at this stage.

### 4.4 Confirmation and Verification by the Wallet

The wallet waits until transaction A is included in the blockchain.

It verifies that the confirmed authorization matches the commitment it originally calculated. It also checks the entire window for a different payment authorized under the same secret, including instructions submitted from another device.

If the verification fails, the wallet does not disclose the secret and does not broadcast transaction C. Missing evidence or an incomplete scan also stops disclosure.

The wallet must wait until the applicable authorization window has closed and any required confirmation depth has been reached. Additional waiting leaves fewer blocks for C in a short spending window.

The confirmation of transaction A alone is therefore not sufficient to trigger the publication of transaction C.

### 4.5 Deferred Verification

Bitcoin nodes do not need to authenticate a proposed payment when transaction A is included in the blockchain.

At this stage, transaction A merely records a cryptographic commitment. The underlying secret remains private.

Transaction A would still be subject to Bitcoin’s ordinary transaction validation rules. Only the authentication of its intended function as an additional authorization factor would be deferred.

When C is presented, every validating node enforcing the proposed rules checks the earlier entry against U and the actual payment. The wallet’s decision to disclose a secret cannot substitute for this independent check.

Record first. Reveal later. Verify the authorization when it is used.

Deferring this check may save proof data in A. The cost of retaining and locating the relevant entries still needs to be measured.

### 4.6 Transaction C — Execution

Once these conditions are satisfied, the wallet broadcasts transaction C.

In addition to the conventional signature, transaction C provides the following evidence.

- The relevant secret or secrets.

- A reference to the previously confirmed entry in A.

- A proof linking each secret to its original commitment and, for a bundled root, any required proof of inclusion.

Each validating node independently checks five conditions.

- The disclosed secrets correspond to the commitments of the protected UTXOs.

- Transaction A was confirmed within the block-height window assigned to the respective secrets.

- The authorization window has closed and C is within its permitted spending window.

- The commitment in A authorizes the actual payment made by C, including its security-relevant parameters.

- The conventional signature is valid.

Any change returned to the owner can be protected by a new set of secret commitments. A conventional change output would lose this additional protection.

### 4.7 Failed Payments and Repeated Attempts

If the entry or its proof is missing, the wallet withholds the secret. A second carrier can record the identical commitment within the same window. A different payment requires a fresh secret. If C has already been published, the wallet must account for its remaining validity before treating the attempt as failed.

If C expires without confirmation and U remains unspent, the wallet can retry in a later window. Fees paid for confirmed registrations are lost. Persistent censorship can prevent payment indefinitely.

### 4.8 The Intended Security Property and Its Assumptions

For a protected UTXO, a party that can forge conventional signatures should still be unable to redirect a payment, even after the corresponding secret becomes public.

This claim assumes that the relevant blocks remain in place, the hash commitments hold, future secrets remain private and the wallet discloses a secret only after checking the closed window. A compromised wallet with access to both factors falls outside this model.

The blockchain can show where an entry was recorded. It cannot prove that a wallet kept a secret private until the prescribed time. That responsibility stays with the wallet.

This is a security hypothesis, not a proven security property.

## 5. Does Transaction A Have to Exist?

A separate transaction funded by Alice can disappear. The earlier, independently verifiable commitment to her payment must remain on the timed path. The question is who records it and how a node can find it.

### 5.1 Recording a commitment in OP_RETURN

The preferred design places a visible list of one or more entries in an OP_RETURN output of an existing Bitcoin transaction. Each entry contains a payment commitment and a check value that helps the owner’s devices recognize competing instructions. The underlying secret stays with the wallet.

### 5.2 Third-party funding and aggregation

Another wallet or service can include an entry in a transaction it already plans to send. It receives the commitment and check value. Its signature pays for the carrier transaction and gives it no authority to spend U.

Several users can share one output. A visible list lets nodes locate each entry directly. A shared Merkle root can reduce the space used by the carrier, but each user then needs an inclusion proof and a way to detect conflicting authorizations before disclosure.

### 5.3 Independent registration

If no suitable carrier is available, Alice can fund her own A, provided she has a separate spendable input. A wallet holding only U would need another source of fees, a cooperating carrier or an available reserve path.

### 5.4 Limits of existing timestamping services

The OpenTimestamps client illustrates how many commitments can share a Bitcoin transaction. Its documentation describes a confirmation process that typically takes hours. A pending receipt does not establish inclusion in the required three blocks.

A compatible service would need to meet the deadline, use an agreed format and supply any proof in time for the wallet to verify it. Service failure can delay the payment. The wallet must never treat the service’s assurance as permission to disclose.

## 6. Potential Benefits and Trade-Offs

A saver might accept an extra wait before spending in exchange for an independent check on the destination of a payment. This trade-off may suit cold storage and long-term custody. It is harder to justify for a purchase that needs immediate settlement.

### 6.1 What one payment would cost

The estimates below assume one input and two outputs in C, one successful attempt and the reference schedule. A virtual byte (vB) measures transaction weight for fee estimation. The actual fee depends on the fee rate.

| Payment or component | C or spend | Added anchor | Total |
| --- | --- | --- | --- |
| Taproot key-path comparison | 154 vB | — | 154 vB |
| Regular spend C alone | 291 vB | Excluded | 291 vB |
| One entry in an existing transaction | 291 vB | 88 vB | 379 vB |
| One of four visible entries | 291 vB | 76.75 vB | 367.75 vB |
| Dedicated A with change | 291 vB | 207 vB | 498 vB |
| Independent reserve spend | 7,744 vB | — | 7,744 vB |

Model estimates from the Q-Day research journal, §22, 15 December 2026. Shared costs assume all four entries are used. Figures exclude the earlier creation of U.

The 291 vB figure covers C alone. The 379 vB estimate includes the 88 vB added to an existing transaction. A dedicated A costs 207 vB, bringing the total to 498 vB. Two confirmed registrations and one successful C would cost 705 vB. A target below 500 vB is therefore conditional.

The ordinary Taproot comparison uses two 34-byte output scripts. With two 42-byte scripts matching the proposed output lengths, the comparison rises to 170 vB.

### 6.2 Costs beyond transaction size

The proposed rules would require nodes to locate recent entries and check proofs within a predictable time. A short window limits the history needed, but increases the risk of missing a deadline. The wallet also has to coordinate devices and protect independent backup material.

A separate funding source can itself be vulnerable if its conventional key is compromised. Losing those funds or failing to confirm A can prevent registration. Neither event should authorize a different payment from U.

### 6.3 Recovery and the reserve path

The reference design commits at receipt to an alternative requiring both the classical signature and an independent SLH-DSA-SHAKE-256s signature. It can be used before or after the schedule expires, without A or a calendar secret. It still requires access to the relevant keys and recovery data.

The modeled reserve spend costs 7,744 vB. Its availability means the historical authorization requirement applies to the regular path only. The reserve must be evaluated as an independent way to spend the same funds.

## 7. Related Work and Existing Proposals

Sundial is the closest comparison. Its 5 December 2026 proposal also commits to a specific payment during an epoch, waits for that epoch to close and then reveals a secret. Its regular path uses hashes alone. Q-Day retains a BIP 340 Schnorr signature alongside the time-based condition. What additional protection does that requirement buy, relative to its cost?

Fawkescoin, especially §2.2, describes an earlier transfer commitment followed by a delayed disclosure. This commit–delay–reveal pattern is central to the proposal here. Q-Day assigns each secret a fixed final registration height before a payment is chosen.

BIP 360 (Pay-to-Merkle-Root) proposes removing Taproot’s key-path spend. It addresses exposure of a public key while funds remain unspent. Our question concerns authorization even when a conventional signature can already be forged.

SHRINCS combines compact stateful signatures with a stateless signing option. The distinction between a routine path and a recovery path informed this design. A block-height schedule does not by itself solve the problem of signer state in other schemes.

NIST FIPS 205 specifies SLH-DSA, the stateless hash-based signature scheme used for the modeled reserve. A direct post-quantum spending path offers a useful comparison because it avoids advance registration and its delay.

BIP 141 provides the witness-version framework relevant to deployment. Recording an entry is possible with existing transaction structures. Enforcing the proposed condition when U is spent would require consensus changes.

## 8. Boy Cries Wolf and Wolf Cries HELP

We invite review of the questions below. The priorities are payment integrity, an enforceable rule with bounded cost and a wallet that remains usable after a failed payment or a restore. The choices described here are provisional.

### 1. Secret generation

How can we efficiently generate and manage block-height-dependent secrets covering a period of at least 100 years?

The reference schedule uses independent secret material and segmented hash chains with one value per three blocks. Compare the cost of deriving each value separately and the effect of prior disclosures.

### 2. UTXO commitment

What is the most efficient way to link all these future secrets to a UTXO when it is created?

A fixed-size commitment binds the schedule, its start and the reserve. Compare a tree of individual secrets with a tree of segment commitments, including the cost of creating an address.

### 3. Proof size

How can we minimize the amount of data needed in transaction C to prove that a revealed secret is valid?

The reference proof uses a tree path and a bounded number of hash operations. Shorter paths should be compared at equal security and with a fixed limit on verification work.

### 4. Block windows

What is the optimal length of the authorization and spending windows?

We model three blocks for registration and the next three for spending. Compare longer or unequal windows under varying confirmation delays and reorganization assumptions.

### 5. Payment authorization

Which transaction details need to be included in the hash to ensure that the intended payment cannot be redirected or otherwise altered?

Start with the complete payment described in §4.3. Can any field be omitted without giving a signer discretion over recipients, amounts, change or fees?

### 6. Timestamping

How can existing OP_RETURN timestamping services be integrated into the model without introducing a trusted third party?

Compare a visible list, a Merkle proof delivered before disclosure and a self-funded A. Each option must let the wallet check the actual entry and detect competing instructions.

### 7. Historical verification

How can Bitcoin nodes verify the earlier authorization efficiently, without maintaining a large additional database?

Compare a rolling index of recent entries with proofs supplied by C. A receipt UTXO consumed by C is another option. How would it affect UTXO growth and independent funding?

### 8. Wallet recovery and state management

Can a restored wallet identify every outstanding authorization before it releases a secret?

Block height selects the period. Recovery still needs the correct keys, schedule, format and a complete view of relevant entries. Compare a rescan with retaining local state or skipping an uncertain period.

### 9. Failed payments

How should wallets handle delayed, rejected or unconfirmed transactions, particularly after a secret has already been revealed?

Let the current spending window expire, check that U remains unspent and retry with a fresh secret. Compare the cost of switching carriers before disclosure.

### 10. Long-term recovery

How can funds remain spendable after the secret schedule expires?

The reference reserve remains available without the calendar seed. Compare it with renewing the output before expiry, including the case of a wallet restored decades later.

### 11. Bitcoin integration

What is the simplest way to implement the necessary consensus changes without modifying the existing block and transaction formats?

Compare a new witness version with an extension to script validation. Specify the historical data each needs and how a pruned node would resume validation.

### 12. Resource efficiency

How close can we get to the size of an ordinary Bitcoin transaction?

Compare complete payments, including the carrier’s incremental cost, proofs and unsuccessful registrations. The estimates in §6.1 give a baseline for independent reproduction.

### 13. Security

Does the payment remain bound to the owner’s instructions when conventional signing keys are fully compromised?

A formal argument should cover precomputed registrations, competing authorizations and repeated disclosures across many users. State precisely which hash properties and wallet behavior the argument requires.

### 14. Future attack capabilities

Can owners reliably fund registration if conventional keys can be compromised within a single block interval?

Compare independent carriers, post-quantum protection of the fee input and direct reserve spending. Distinguish loss of the funding input from network-wide censorship.

### 15. Quantum-resistant fallback

Should an independent post-quantum spending path be available from the outset?

The reference output supports it at any time. Compare this with a delayed reserve, including key loss, cost and the consequences of allowing a spend without a historical commitment.

### 16. Multiple inputs

How should one payment combine several protected inputs with different schedules? Compare separate proofs with a shared commitment that preserves an independent check for every input.

### 17. Address reuse

If two deposits arrive at the same address years apart, do they assign the same deadline to each shared secret? Compare a fixed schedule start with mandatory fresh addresses and measure the remaining lifetime of late deposits.

### 18. Multiple devices

Can two offline wallets accidentally approve different payments under the same secret? The current design requires a full check for conflicting entries. Compare this with explicit coordination between devices.

### 19. Fee changes

What can a wallet safely do when the fee rate rises after registration? The reference path fixes the fee through the inputs and outputs. Compare a fresh authorization with a separate transaction paying for faster confirmation.

### 20. Privacy

Which links between the carrier, U and C become visible before and after disclosure? Compare separate funding, shared carriers and the extra check value used to coordinate devices.

### 21. Denial of service and censorship

How many paid retries can a user tolerate if entries arrive late or proofs are withheld? Compare changing carriers, waiting for another window and using the reserve.

### 22. Node resource consumption

What is the worst-case cost of validating a full block of these spends? Measure hash operations, signature checks, memory and disk access for both short and long proof paths.

### 23. Inheritance and loss of secrets

Can heirs recover the funds with the intended backup material if the calendar seed is lost? Specify which keys and public data each path needs and what happens if the conventional signing key is also lost.

### 24. Migration

How can existing holders move funds into protected outputs? This proposal protects funds only after receipt into U. A safe transition for already exposed keys requires separate analysis.

### 25. Chain reorganizations

How many blocks should separate the last eligible registration block from disclosure? Reassess the three-block spending window if a reorganization can reopen a period after its secret has become public.

### 26. Independent implementation and verification

Can an independent implementation reproduce the size estimates and validity decisions at every window boundary? Publish test vectors for both successful and failed attempts, including restores, multiple devices and delayed blocks.

## 9. Concluding Remarks and Invitation to Collaborate

Wherever possible, we would prefer to use established building blocks and benefit from existing research. We make no claim to have solved Bitcoin’s quantum security problem or to have originated all the ideas discussed here.

Security, simplicity and minimal changes to Bitcoin should take priority over further reductions in transaction size.

The proposed solutions and transaction sizes remain preliminary research results. A security analysis, independent implementation and measurements under realistic conditions are still needed.

We would particularly welcome a comparison with Sundial, a precise statement of the assumptions needed for safe disclosure and an independent estimate of the cost to validating nodes.

Could Bitcoin’s own block history give us a second, independently verifiable reason to accept Alice’s payment to Bob?
