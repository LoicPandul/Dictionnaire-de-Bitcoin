Specification by Matt Corallo that reserves 24 bits of the `nVersion` field of block headers for miners, as additional nonce space. It is intended to replace BIP-0320, which reserved only 16. That number was no longer enough: some mining devices were already modifying bits of the `nTime` timestamp to obtain new headers to hash.

Bits 5 to 28 are thus taken out of BIP-0009 soft fork signaling, which is left with bits 0 to 4. By combining these 24 reserved bits with the 32-bit nonce, a machine has $2^{56}$ variants of a header available, 256 times more than with BIP-0320, before it needs new work or has to change the timestamp.

No consensus rule changes. Since version 32.1, Bitcoin Core no longer issues an unknown soft fork warning for these bits, a change also carried over to versions 31.2 and 30.4. As of December 2026, BIP-0323 has `Draft` status.
