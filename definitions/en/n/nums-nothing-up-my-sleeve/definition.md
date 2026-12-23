Acronym for *Nothing Up My Sleeve*. Describes a cryptographic value drawn from a public and verifiable process, so that everyone can see that its author did not choose it in order to keep a secret for themselves. The 64 constants of `SHA256`, taken from the cube roots of the first 64 prime numbers, are an example.

On Bitcoin, the term mostly refers to a point on the secp256k1 curve for which nobody knows the private key. BIP-0341 proposes one, denoted $H$, whose x-coordinate is the `SHA256` hash of the uncompressed encoding of the generator point $G$:

```text
H = 0x50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0
```

Since this x-coordinate comes out of a hash, nobody could have produced $H$ from a known private key. Suppose Alice and Bob want a Taproot output that can only be spent through its scripts. They take $H$ as the internal key, which makes the key path unusable.

Used as is, $H$ is recognizable as soon as a script path spend reveals the internal key. BIP-0341 therefore recommends using $H + rG$, where $r$ is a randomly drawn integer. An observer can no longer tell that the key path was disabled, and Alice can prove it to whomever she wishes by disclosing $r$.

The specification of Lightning's simple Taproot channels defines its own NUMS point, generated from the phrase "Lightning Simple Taproot". It serves as the internal key of some outputs of the commitment transaction, whose funds can then only leave through their scripts.

*A key of this type is also called an "unspendable key".*
