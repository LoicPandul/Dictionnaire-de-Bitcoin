Spending condition that requires revealing the preimage of a hash written into the locking script. Where a timelock makes spending depend on time, a hashlock makes it depend on knowledge of a secret.

Whoever creates the lock chooses a secret value $s$, computes its hash $h$, and places $h$ in the script. To spend, $s$ must be provided: the node hashes it with an opcode such as `OP_SHA256` or `OP_HASH160` and compares the result with $h$. Here, for example, is a script that reserves the funds for Bob, provided he knows the secret:

```text
OP_SHA256 <h> OP_EQUALVERIFY <Bob's public key> OP_CHECKSIG
```

The signature is necessary. As soon as Bob broadcasts his transaction, $s$ becomes public, and a lock based on the secret alone would let anyone copy it to send the funds elsewhere.

This publication is also what makes the mechanism useful. If two contracts carry the same hash, spending the first one gives away the secret that opens the second. Combined with a refund path after a delay, a hashlock forms an HTLC, used to route Lightning payments and in atomic swaps. The downside is that this shared hash makes it possible to link the contracts together, a flaw that PTLCs fix with elliptic curve points.

Lightning HTLC scripts and Miniscript also require the preimage to be 32 bytes long, notably to prevent an overly long secret from making the transaction impossible to relay.
