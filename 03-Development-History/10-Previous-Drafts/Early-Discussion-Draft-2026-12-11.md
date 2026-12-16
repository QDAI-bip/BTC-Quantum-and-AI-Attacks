> **Earlier draft · 2026-12-11**  
> [Read the current proposal selected by the author](../../01-Current-Proposal/PROPOSAL.md)

# Bitcoin-Inherent Resistance to AI and Quantum Attacks

A Bitcoin-Native Two-Factor Authorization Proposal

I am new to this field, and I most certainly do not have anywhere near all the answers regarding the technical changes that might be necessary to implement the standard I am proposing.

However, in layman's terms, imagine that a valid signature was no longer sufficient to spend a UTXO. Imagine that a second factor was required to authorize a transaction, similar to the two-factor authentication (2FA) commonly used in banking today.

In such a system, neither AI nor quantum computers would be able to illegitimately transfer your bitcoin merely by deriving your private key from an exposed public key. An attacker would also have to satisfy the second authorization condition.

Importantly, this approach does not require Bitcoin's existing signatures to become quantum-resistant. A valid Bitcoin signature would remain necessary. It would simply no longer be sufficient.

The difficult part, of course, is implementing a second factor that is consistent with the ethos of Bitcoin.

Bitcoin as Its Own Defense

To me, one of the most beautiful characteristics of Bitcoin is its self-contained nature. Bitcoin does not depend on external authorities or external sources of truth to determine whether a transaction is valid.

Bitcoin does not care.

I am therefore convinced that the second factor should come from within Bitcoin itself, rather than relying on external information, trusted third parties or oracles.

Why not use Bitcoin's own blockchain to harden Bitcoin?

The beauty of this approach lies in using Bitcoin's own established history as a defense against future AI and quantum attacks.

AI or quantum computers may eventually break elliptic curve cryptography. But the ability to break elliptic curves does not, in itself, grant an attacker the ability to rewrite Bitcoin's established history.

Bitcoin provides a remarkable technological property: the ability to establish a history that becomes increasingly difficult to alter as time passes and additional blocks are added.

So why not use this unique property to Bitcoin's advantage, once again?

The Second Factor

My initial intuition was, and remains, that a second authorization factor, unknown to a potential attacker and cryptographically anchored within Bitcoin's blockchain, could provide the foundation for such a defense.

My first approach was to explore the dependency of a main transaction (transaction C) on one or more auxiliary transactions (transactions A and B).

The basic idea was simple: transaction C would only be valid if its ordinary Bitcoin signature was valid and the required auxiliary transaction had previously been confirmed on the blockchain.

However, this led to an important realization.

The mere existence of a previously confirmed transaction is not sufficient to establish authorization.

An attacker could create auxiliary transactions in advance, anticipating a future opportunity to attack. Once the attacker had obtained the private key associated with a protected UTXO, they could create their own competing transaction and refer to one of their previously prepared auxiliary transactions.

In other words, the attacker could prepare the past for a future attack.

This would defeat the very purpose of using Bitcoin's history as a second authorization factor.

Binding the Future to the Past

The question therefore became:

How can we ensure that the historical authorization of a future transaction can only have been prepared by the legitimate owner of the bitcoin?

This led me to explore the idea of secrets that are committed to before an attack becomes possible.

Imagine that, when a protected UTXO is created, it is also associated with a cryptographic commitment to one or more secrets known only to its legitimate owner.

These secrets could be organized within a Merkle tree, allowing a potentially large number of future authorization secrets to be committed to through a single 32-byte Merkle root.

Individual secrets could also be associated with specific future authorization windows.

An attacker would then no longer be able to prepare arbitrary auxiliary transactions and subsequently use them to authorize a competing transaction. Their commitments would have to correspond to secrets that had already been cryptographically bound to the protected UTXO.

However, another problem remains.

If the legitimate owner reveals the secret when broadcasting transaction C, an attacker could potentially copy the disclosed secret, generate a valid signature and attempt to authorize a competing transaction.

The second factor must therefore authorize not merely the spending of a particular UTXO, but the specific intended transaction.

This brings us back to the idea of a previously confirmed auxiliary transaction.

Such a transaction could contain a commitment linking the secret to the protected UTXO and the intended payment, without revealing the secret itself.

Only after this commitment has been sufficiently confirmed, and the relevant authorization window has closed, would the owner reveal the secret and broadcast transaction C.

An attacker observing transaction C might then be able to reproduce its classical signature authorization. But the attacker would still lack a sufficiently early, valid commitment authorizing a different payment.

The attacker could create a competing transaction. That does not mean Bitcoin would accept it.

The Fundamental Principle

The objective is not to prevent an attacker from creating a valid Bitcoin signature.

The objective is to prevent an attacker from creating a valid Bitcoin transaction without satisfying an independent second authorization condition.

A miner would continue to verify the ordinary Bitcoin signature. However, the miner and every validating node enforcing the new consensus rule would also have to verify the second authorization factor.

Both conditions would have to be satisfied.

A transaction failing either condition would be invalid.

Whether this can be achieved with a single auxiliary transaction, whether the number of required transactions can be reduced even further, and how the necessary protection against blockchain reorganizations can be established remain subjects of further research.

The guiding principle, however, should remain simple:

Preserve Bitcoin's existing cryptography wherever possible. Introduce only the additional consensus conditions that are demonstrably necessary. Avoid external dependencies and unnecessary complexity.

Do not attempt to replace Bitcoin's existing security architecture if Bitcoin's own unique properties can be used to strengthen it.

Let Bitcoin defend Bitcoin.
