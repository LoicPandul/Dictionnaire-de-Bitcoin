Tapscript opcode, proposed by BIP-0446, that pushes onto the stack a hash of the transaction that is spending the output. It would redefine `OP_SUCCESS206` (`0xce`) through a soft fork.

This hash covers the version, the locktime, the input sequences, the outputs, the index of the current input, and the annex, if any. It covers neither the spent UTXOs nor their amounts: including the former would, among other problems, create a cycle, since the identifier of a UTXO depends on the very script that would contain this hash.

A first use consists in fixing the authorized transaction in advance. Alice prepares the transaction, computes its hash $h$, and locks the funds with `OP_TEMPLATEHASH <h> OP_EQUAL`. With this script, only a transaction that reproduces these fields can spend the funds, with no need to have signed it in advance.

A second use combines it with `OP_CHECKSIGFROMSTACK` and `OP_INTERNALKEY`:

```text
OP_TEMPLATEHASH OP_INTERNALKEY OP_CHECKSIGFROMSTACK
```

The witness then provides a signature of the hash, verified with the internal key. Since this signature does not designate the spent UTXO, it can be reattached to any output carrying the same condition and the same internal key, as long as the transaction keeps the hashed fields, which is what the Eltoo (LN-Symmetry) protocol requires. BIP-0448 proposes activating these three opcodes together.

Unlike `OP_CHECKTEMPLATEVERIFY`, `OP_TEMPLATEHASH` exists only in Tapscript, provides the hash to the script instead of merely comparing it, does not commit to the `scriptSig` fields, and commits to the annex.

Gregory Sanders, Antoine Poinsot, and Steven Roose are the authors of these two BIPs, published in 2026 and still in `Draft` status in December. Bitcoin Inquisition activates `OP_TEMPLATEHASH` on signet, but Bitcoin Core does not implement it.
