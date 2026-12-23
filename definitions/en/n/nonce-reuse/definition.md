Mistake that consists in using the same nonce to sign two different messages with the same private key. Anyone who sees both signatures can then compute that key.

In ECDSA, the signature $(r, s)$ of a message with hash $z$, made with private key $d$ and nonce $k$, satisfies $s = k^{-1}(z + rd)$, modulo the order $n$ of the curve. The value $r$ depends only on $k$: two signatures that share it betray the reuse. The attacker then solves:

$$k = \frac{z_1 - z_2}{s_1 - s_2} \qquad d = \frac{s_1 k - z_1}{r}$$

Since low-s normalization may have replaced an $s$ with $n - s$, the attacker tries both signs and checks the result against the public key. With Schnorr, where $s = k + ed$ and where $e$ depends on the message, one directly obtains $d = (s_1 - s_2)/(e_1 - e_2)$. A nonce that is never repeated but poorly drawn can be enough: in 2019, Joachim Breitner and Nadia Heninger computed hundreds of Bitcoin private keys in this way.

In August 2013, users of Android wallets reported thefts. A BitcoinTalk thread observed that the funds left a few hours after a signature that reused a random number, and noted more than 55 bitcoin at the thief's address. On August 11, bitcoin.org warned that Android's random number generator was flawed and called for funds to be moved to new keys.

The defense consists in no longer depending on randomness alone. RFC 6979 derives the ECDSA nonce from the private key and the message, a method that Bitcoin Core follows. BIP-0340 adds the public key and auxiliary randomness to it, and BIP-0461 specifies a fully deterministic ECDSA signature. MuSig2, on the contrary, requires randomly drawn nonces, except in special cases: derived from the session data alone, they would allow a malicious cosigner to force a nonce reuse.
