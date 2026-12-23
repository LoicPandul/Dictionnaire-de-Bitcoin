Opcode proposed for Tapscript by BIP-0443, which checks that a Taproot input or output of the transaction matches an expected script and expected data. Abbreviated `OP_CCV`, it would redefine `OP_SUCCESS187` (`0xbb`) through a soft fork.

It relies on a simple construction. The contract is described by an x-only public key and a taptree. To attach data to it, the key is first tweaked with a hash of this key and the data, which yields the internal key, then the usual Taproot tweak is applied with the tree. The output thus carries a state without being any larger.

The opcode consumes five items: the data, the index of the targeted input or output, the key, the tree root, and a mode. The value `-1` makes it possible to reuse the internal key or the tree of the current input. The mode indicates whether an input or an output must be examined and, for an output, how to treat the amount: assign to the output everything that remains of the input, deduct only a part from that remainder, or ignore the amount.

![OP_CCV computes the expected key from a key, data, and a tree root, then checks that it is identical to that of the targeted input or output, here output 0.](./assets/image-1.png)

Take a vault, with which Alice imposes a delay on any withdrawal of her funds. To start a withdrawal, the script requires the created output to be a second contract, which imposes the wait, with the destination written into its data and the whole amount preserved. Once the delay has elapsed, this second contract reads the destination back. Imposing a complete final transaction, with several outputs for example, requires another mechanism, such as `OP_CHECKTEMPLATEVERIFY`. The fees must come from another input or go through an anchor output.

Derived from the MATT proposal of 2022, BIP-0443 is in `Draft` status in December 2026 and its activation mechanism remains to be defined. It has a more general purpose than `OP_VAULT` (BIP-0345), a proposal now closed, and occupies the same opcode.
