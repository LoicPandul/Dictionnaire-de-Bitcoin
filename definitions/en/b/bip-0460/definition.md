Soft fork proposal by Fabian Jahr that creates SegWit witness version 2, whose key path spends, modeled on Taproot, can aggregate their signatures across the inputs of a transaction (CISA). A new version is necessary because BIP-0341 requires each version 1 spend of this type to have its own signature.

Each input chooses half-aggregation (BIP-0458), full aggregation (BIP-0459), or an ordinary signature. The last input of a group completes the aggregate signature, and its witness ends with a marker byte, `0xbc` or `0xbd`. With 3 inputs in half-aggregation, the first 2 each provide 32 bytes and the third 65, for 129 bytes including the marker, instead of 192. The signed message indicates the chosen mode, which prevents a third party from aggregating an ordinary signature without its author's consent. Script path spends are not aggregated.

BIP-0460 has `Draft` status as of December 2026. Since BIP-0360 also targets version 2, this number could change.
