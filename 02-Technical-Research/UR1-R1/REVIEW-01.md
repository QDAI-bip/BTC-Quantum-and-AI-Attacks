# First Ultra Review · UR1-R1

The first Ultra Review was a code review of the K1/AUTH-M P2 and Section 7 reference. This summary records how the findings were addressed.

| Finding | UR1-R1 disposition |
| --- | --- |
| UR1-01 · Functional test integration | Registered all 26 project scripts. Twenty are in the extended suite and six are selectable by name for specialized daemon setups. |
| UR1-02 · Historical block retrieval | Automatic requests now use the known peer header chain to check whether the peer is a candidate source for the required block. The peer-switch case exercises an unanswered request and delivery from an eligible replacement peer. |
| UR1-03 · Numeric configuration | Invalid startup values are rejected. The pruning limit uses a wider intermediate. The required shared profile loading also addresses the directly related part of UR1-05. |
| UR1-04 · Specification references | Two source references now point to the P2 specification incorporating Section 7. |
| UR1-05 · Duplicate profile handling | The parts directly needed for UR1-03 were consolidated. Further refactoring is deferred. |
| UR1-06 · Reorg resource use | Repeated historical disk reads during mempool rechecks remain a resource question. |
| UR1-07 · Repeated hash setup | Reuse of tagged-hash prefixes is deferred. |

The correction keeps the existing profile parameters, reserve calendar and Section 7 verdict rule. The [functional evidence](evidence/README.md) applies to the selected regtest fixtures. An independent cryptographic security assessment is still pending.
