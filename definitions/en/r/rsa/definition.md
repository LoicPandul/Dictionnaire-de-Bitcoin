Public-key cryptography algorithm, designed by Ron Rivest, Adi Shamir, and Leonard Adleman, which makes it possible to encrypt and to sign. Its security rests on the difficulty of factoring the product of two large prime numbers.

Alice chooses two large prime numbers $p$ and $q$, then publishes their product $n$ with an exponent $e$. She keeps secret an exponent $d$, computed from $p$, $q$, and $e$. To encrypt for her a message represented by a number $m$, Bob computes $c = m^e \bmod n$, which Alice decrypts by computing $c^d \bmod n$. To sign, Alice applies her secret exponent, and anyone can verify the result with $e$. In practice, the message is first encoded according to a standardized scheme.

Bitcoin does not use RSA: it signs with ECDSA or Schnorr on the secp256k1 elliptic curve. For a 128-bit security level, NIST specifies a 3,072-bit RSA modulus, compared with at least 256 bits for an elliptic curve. An RSA signature of that size takes up 384 bytes, six times the size of a Schnorr signature. RSA signatures would therefore weigh heavily in blocks.

RSA nevertheless turns up in the history of electronic money, since David Chaum's blind signatures are built on it: a bank could sign a digital note without seeing it. It also turns up in connection with quantum computing. On a powerful enough quantum computer, Shor's algorithm would break RSA by factoring $n$, and its variant for the discrete logarithm would break elliptic curves, which would even require fewer qubits at comparable security, according to an estimate published in 2017.

The original paper, received in April 1977, appeared in February 1978 in *Communications of the ACM*.
