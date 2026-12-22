# Protocol

The [UR1-R1 specification](../../02-Technical-Research/UR1-R1/BIP_ENTWURF_K1_AUTHM_14400_P2.md) is the P2 draft incorporating Section 7. A wallet registers a commitment to a specific payment before it discloses the authorization secret. Validators verify the registration in the required ancestor block. Section 7 defines the final outcome when some history is temporarily unavailable.

The prototype uses a 14,400-block spend window and a local retention parameter of 2,016 blocks before technical reserves. These are research profile settings. The existing reserve calendar is part of the prototype. The later post-quantum recovery path remains an open project question.

[Implementation](../04-Implementation/README.md) · [Open research questions](../OPEN-QUESTIONS.md) · [Historical discussion draft v0.1](../PROPOSAL.md)
