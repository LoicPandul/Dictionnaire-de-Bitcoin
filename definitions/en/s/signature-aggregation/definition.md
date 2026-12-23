Process that replaces several signatures, over keys and messages that may differ, with a shorter signature whose verification is equivalent to verifying one signature per key and per message. The linearity of Schnorr signatures makes it possible.

It should not be confused with the key aggregation of MuSig2, where signers combine their keys into a single one to sign the same message. Here, each keeps their own key, and verification covers the list of public keys and messages.

It comes in two forms, specified for BIP-0340 public keys. Half-aggregation (BIP-0458) requires no interaction: anyone can combine signatures already produced, and $n$ signatures go from $64n$ to $32n + 32$ bytes. Full aggregation (BIP-0459, the DahLIAS scheme) directly produces a 64-byte signature whatever $n$ is, but requires all signers to cooperate in two rounds of communication. For a transaction with 10 inputs, 640 bytes of signatures thus drop to 352 with the former and to 64 with the latter.

![At the same scale, 10 signatures take 640 bytes, their half-aggregation 352 (the 10 r values and a single s), and full aggregation 64 (a single r and a single s).](./assets/image-1.png)

Applied to the inputs of a single transaction, aggregation goes by the name of CISA. On Bitcoin, it requires a soft fork. BIP-0460 proposes one, with a new SegWit witness version, 2, for Taproot-like key path spends. It offers both forms and lets an input opt out, which is needed by some protocols based on adaptor signatures, which must see a specific signature on the chain.

As of December 2026, these three BIPs, published in November, have `Draft` status, and Bitcoin does not aggregate the signatures of its inputs. The batch verification described in BIP-0340 is a different technique: it checks several signatures together to save time, without reducing their size.
