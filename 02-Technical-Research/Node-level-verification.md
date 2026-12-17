One of the central technical questions of this proposal is how
Bitcoin full nodes can independently and deterministically verify
the dependencies between the protected UTXO (U), the authorization
anchor (A), and the spending transaction (C).

The objective is to identify the least invasive implementation
that provides consensus-enforced verification while minimizing
additional storage, computational overhead, and on-chain data.

## Required Verification

When validating transaction C, a supporting full node must be
able to establish that:

- The protected UTXO contains a valid cryptographic commitment
  to the required secret or secrets.
- The authorization anchor A was confirmed in the active
  blockchain within the prescribed block-height window.
- A contains the required authorization commitment.
- The secrets disclosed in C satisfy the original commitment
  associated with U.
- The commitment recorded in A matches the relevant information
  disclosed or referenced by C, including the applicable
  transaction-specific and block-height-dependent conditions.
- All existing Bitcoin consensus requirements remain satisfied.

The verification must remain effective even if the conventional
signing key associated with U has been compromised.

## Existing Bitcoin Infrastructure

Bitcoin already provides several potentially relevant mechanisms,
including:

- UTXO-based transaction validation
- Cryptographic hash commitments
- Block-height-dependent spending conditions
- Relative timelocks (BIP 68 and BIP 112)
- OP_RETURN data commitments
- Merkle roots contained in block headers
- Segregated Witness (BIP 141)

However, the availability of information within the blockchain
does not automatically make that information accessible to
Bitcoin Script or available for consensus-enforced spending
conditions.

In particular, OP_RETURN outputs are generally excluded from
the UTXO set. Establishing a consensus-enforced dependency on
an independently funded authorization transaction therefore
requires further investigation.

## Potential Implementation Approaches

The following approaches are currently under consideration.
They are neither exhaustive nor intended to prescribe a
particular implementation.

### 1. Direct Blockchain Verification

Nodes retrieve and verify the relevant authorization data
directly from previously validated blocks.

A limited authorization window could restrict the amount of
historical data that needs to be examined.

### 2. Temporary Authorization State

Nodes maintain a bounded set of recently confirmed authorization
commitments alongside existing validation state.

Commitments expire once their respective authorization windows
have closed.

This approach may be particularly suitable for short
block-height windows.

### 3. UTXO-Based Authorization

Authorization information is represented through existing or
extended UTXO structures, potentially allowing established
validation mechanisms to be reused.

### 4. Proof-Carrying Spending Transactions

Transaction C supplies cryptographic evidence demonstrating
that A was included in a specific block of the active blockchain.

A Merkle inclusion proof could allow nodes to verify this
relationship against an existing block header without maintaining
a separate permanent authorization database.

The proof must also establish the actual content of the
authorization commitment in A. Proof of transaction inclusion
alone is insufficient.

The additional transaction weight, potential use of witness
data, and consensus requirements of this approach remain to
be evaluated.

## Open Technical Questions

- Which parts of the proposed verification can already be
  implemented under existing Bitcoin consensus rules?
- How can nodes efficiently access and authenticate the
  authorization commitment recorded in A?
- How should the original secret commitment associated with
  U be represented and verified?
- How can all dependencies between U, A, and C be enforced
  without requiring A and C to share funding inputs?
- Would new opcodes, witness versions, output types, or
  additional validation state be required?
- What changes to Bitcoin Core would be necessary?
- Could the required functionality be introduced through
  a backward-compatible soft fork?
- How would each approach affect pruned nodes, initial block
  download, block reorganizations, and denial-of-service
  resistance?
- Can the combined authorization and spending process remain
  below the preliminary target of 500 vB without compromising
  security?

## Design Priorities

1. Security
2. Data efficiency
3. Implementation feasibility
4. Practical usability

The solution should remain entirely Bitcoin-native, without
trusted third parties, external oracles, or reliance on a
mandatory additional post-quantum signature scheme.

## Contributions Requested

We particularly welcome contributions from developers and
researchers familiar with Bitcoin Core consensus validation,
Bitcoin Script, UTXO management, cryptographic commitments,
and Merkle proofs.

The fundamental research question is:

**How can Bitcoin full nodes verify that a spending transaction
satisfies a previously established, independently anchored
authorization condition with the smallest possible extension
to Bitcoin's existing consensus and validation architecture?**

Alternative architectures, critical assessments, implementation
proposals, and demonstrations of technical limitations are
explicitly encouraged.
