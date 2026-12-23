Branch of cryptography in which each user holds two mathematically linked keys, a private key that they keep secret and a public key that they can share. Knowing the latter does not make it possible, in practice, to recover the former, because that computation amounts to solving a problem believed to be hard, such as factoring large integers for RSA or the elliptic curve discrete logarithm for Bitcoin.

It has two major uses. For a digital signature, Alice signs a message with her private key and anyone can verify the signature with her public key. For encryption, Bob encrypts a message with Alice's public key, and only Alice can decrypt it. Symmetric cryptography, by contrast, uses a shared secret, which must have been exchanged beforehand. A public key does not say, however, to whom it belongs: an attacker who manages to pass off their own key as Alice's receives what was intended for her.

Bitcoin uses it first of all to sign: a transaction generally spends bitcoin by presenting ECDSA or Schnorr signatures. Transactions are not encrypted, since every node must read them in order to verify them. Encryption does, however, protect communications. With the BIP-0324 transport, two nodes derive from an ECDH exchange the symmetric keys that encrypt their connection, and Lightning nodes also encrypt their exchanges.

James Ellis conceived the principle in 1970 at the British GCHQ, in work that remained secret until 1997. Whitfield Diffie and Martin Hellman published it in 1976, then RSA provided a practical realization of it, published in 1978. Shor's algorithm, run on a sufficiently large quantum computer, would threaten both RSA and elliptic curves.

*It is also called asymmetric cryptography.*
