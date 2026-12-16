> **Earlier draft · 2026-12-11**  
> [Read the current proposal selected by the author](../../01-Current-Proposal/PROPOSAL.md)

# A Bitcoin Inherent Resistance against AI- and Quantum-Attacks

I am new to this and I most certainly do not have not even nearly the answers to implement the full change that might be necessary for the standard I am proposing. However, in laymen’s terms, imagine a valid signature wasn’t enough to spent a UTXO. Imagine you would need a second factor to authorize a transaction, as is known in banking nowadays (2-FA). In such case AI nor Quantum-Computers would be able to illegitimately transfer your bitcoin just by recalculating your private key from an exposed public key. The attacker would also need to know the second Factor.

The hard thing is of course to implement a second factor that is acceptable to the ethos of Bitcoin.

Since the beauty of Bitcoin is in my eyes its complete and utter self-referencing mechanism – no data form outside of Bitcoin is needed for Bitcoin to run//Bitcoin doesn`t care – I am convinced that the second factor should come from within the Bitcoin network itself. Thus, using the inalterable Blockchain to harden Bitcoin. The beauty of this approach is to use the inalterable truthchain of Bitcoin itself as the most hardened defense against AI- and/or Quantum-Attackers. Ai or Quantum may break elliptic curves but it will not be able to go back in time. For the first time in human existence there is a medium that cannot be altered once it has reached a certain block-depth. So why not use this unique feature to Bitcoin’s advantage (once again).

Therefore, my approach was and is that the existence of an – to the attacker – unknown second factor within Bitcoin`s blockchain is the key.

My first intuition led me to explore the dependency of a main transaction (“tx”) to a (or more) helping-tx. This led to the Erkenntnis that

## Bitcoin Intrinsic Two-Factor Authorization

The objective is not to make Bitcoin's existing signature schemes quantum-resistant or to replace them with post-quantum signatures.

Instead, the objective is to introduce an independent, Bitcoin-native second authorization factor at the consensus level.

A valid Bitcoin signature remains necessary but is no longer sufficient to spend a protected UTXO.

Even an adversary capable of generating valid signatures for arbitrary transactions must remain unable to spend the protected funds without satisfying the independent second authorization condition.

Existing cryptographic primitives and consensus mechanisms should be preserved wherever possible. Additional protocol complexity must be justified by demonstrable security requirements.
