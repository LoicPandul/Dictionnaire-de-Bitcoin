Public key from which the output key of a Taproot (P2TR) output is computed. BIP-0341 denotes it $P$ and distinguishes it from the output key $Q$, the only one of the two that appears in the `scriptPubKey`.

Going from one to the other is a tweak. The wallet computes a `TapTweak` tagged hash from $P$ and from the root of the taptree, if there is one, then adds the corresponding point to $P$: $Q = P + tG$, where $t$ denotes this hash.

Take an example. Alice's wallet chooses one of its keys as the internal key and associates with it a tree containing a recovery script. It computes $Q$ and derives the receiving address from it. If Alice spends through the key path, she signs with the private key of $P$ adjusted by the same tweak, and $P$ does not appear on the blockchain. If she goes through the recovery script, she must publish $P$ in the control block, so that nodes can recompute $Q$ and check that the script was indeed committed to.

A signer therefore needs to know $P$, which cannot be recovered from the output key alone. PSBTs carry it in a dedicated field, and the `tr()` descriptor takes it as its first argument. The internal key can also aggregate the keys of several participants, or be a NUMS point when no key path is wanted. The `OP_INTERNALKEY` proposal (BIP-0349, in `Draft` status in December 2026) would allow a script to push it onto the stack.
