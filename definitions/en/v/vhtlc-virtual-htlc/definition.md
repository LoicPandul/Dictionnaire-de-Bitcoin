Acronym for *Virtual Hash Time Lock Contract*. HTLC carried by a VTXO: the funds go to the recipient in exchange for the preimage of a hash, or return to the payer after a deadline. It connects Ark to the Lightning Network and is used for atomic swaps, without publishing anything on-chain as long as the participants cooperate.

Like an ordinary HTLC, it provides one outcome through the preimage and another through a refund. Cooperative paths, cosigned by the Ark server, are executed off-chain, without waiting for the delay of an on-chain exit. Unilateral paths, subject to timelocks, are used after an on-chain exit, when cooperation fails.

Take Alice, who pays a Lightning invoice from Ark. She spends a VTXO to an HTLC that carries the invoice's hash. Her intermediary pays over Lightning, obtains the preimage, and can then claim the funds. If the payment fails, Alice gets them back through the refund path.

The intermediary differs between implementations. With bark, it is the Ark server itself, which runs Lightning nodes. With Arkade, in December 2026 it is a solver, whose role is distinct from that of the operator, which only cosigns. When receiving, the direction is reversed: the server or the solver funds the HTLC, and the user reveals the preimage to claim it.

The term is used by Arkade, whose TypeScript SDK provided a contract named `VHTLC`, replaced in December 2026 by a contract named `UnifiedHTLC`, and by Lightning Labs for Wavelength, its own VTXO-based system. bark's documentation simply speaks of HTLCs.
