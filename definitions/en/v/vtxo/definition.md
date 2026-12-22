Acronym for *Virtual Transaction Output*. A VTXO is a virtual portion of an on-chain Bitcoin UTXO within the Ark protocol. Rather than each owning an individual UTXO on the blockchain (costly in fees and hard to scale), several users share a single UTXO through VTXOs managed by an Ark Service Provider (ASP).

![A single on-chain UTXO feeds a root transaction whose off-chain transaction tree ends in one VTXO, one output, per user.](../../../fr/v/vtxo/assets/image-1.png)

A VTXO is obtained either by depositing on-chain bitcoin to a boarding address, or by receiving it from another user of the same ASP. To pay Bob, Alice signs with the ASP an off-chain transaction that consumes her VTXO and creates a new one for Bob. During the rounds organized by the ASP, a user also swaps old VTXOs for new ones atomically: they lose the former only if the latter are actually created.

VTXOs have an expiration date (typically 4 weeks). The user must refresh them before the deadline, or the ASP reclaims the liquidity. Until then, the user can perform a unilateral on-chain exit to convert a VTXO into a regular UTXO, although this operation incurs transaction fees.
