Signature scheme in which at least $t$ participants out of $n$ must cooperate to produce a single signature, verifiable with a single public key. As long as fewer than $t$ of them are compromised, no signature can be forged.

Take a 2-of-3 between Alice, Bob, and Charlie. Key generation, handled by a trusted dealer or a distributed protocol (DKG), gives each of them a share of the private key according to Shamir's secret sharing, along with the common public key. To spend, Alice and Charlie each produce a partial signature with their share, then combine them. The full private key is not reconstructed to sign and, with a DKG, nobody ever knows it.

The difference from a script multisig lies in what the chain shows. A 2-of-3 script sets the three public keys and the threshold, revealed at spending time and checked by `OP_CHECKMULTISIG` or `OP_CHECKSIGADD`. With a threshold signature, the spend looks like that of a single-key wallet: it weighs less and reveals neither the threshold nor the number of participants. The trade-off is that the signature does not say who took part, and creating the keys requires a joint step that a script multisig does not.

![For the same 2-of-3 signed by Alice and Charlie, a script multisig publishes three keys, the threshold, and two signatures, while a threshold signature publishes a single key and a single signature.](./assets/image-1.png)

Yvo Desmedt and Yair Frankel described threshold cryptosystems at the CRYPTO conference in 1989. RFC 9591 has specified FROST since 2024, but its signatures are incompatible with BIP-0340, and therefore with Taproot. BIP-0445, added to the BIP repository in December 2026 with `Draft` status, defines a compatible variant of it, which covers signing and leaves key generation aside.

*When all participants must sign, a multisignature such as MuSig2 is enough, without secret sharing.*
