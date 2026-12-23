Ability of a script to examine elements of the transaction that spends the funds it protects, such as its outputs or amounts, in order to place conditions on them. Most covenant proposals rely on it.

Script already has very limited access to the transaction. `OP_CHECKSIG` verifies a signature over data from the transaction, designated by the sighash flag, but the script only receives the result: valid or not. `OP_CHECKLOCKTIMEVERIFY` compares a value with the `nLockTime` field, and `OP_CHECKSEQUENCEVERIFY` with the `nSequence` field of the input. None of these opcodes makes it possible to require that an output pay a given address.

The proposals differ in what they would let a script see. `OP_CHECKTEMPLATEVERIFY` compares a hash of the transaction with a value fixed in advance, `OP_TEMPLATEHASH` pushes such a hash onto the stack, and `OP_TXHASH` lets the script choose the hashed fields. `OP_CHECKCONTRACTVERIFY` checks the script, data, and amount of an output. `OP_CHECKSIGFROMSTACK` reads nothing on its own, but, combined with `OP_CHECKSIG` and `OP_CAT`, it would make it possible to reconstruct the signed data on the stack, then constrain its content.

Take a vault: Alice wants her funds to be spendable only to an output that imposes a delay. Without introspection, she can for example sign the desired transaction in advance and then destroy the key. With introspection, the script checks the destination itself.

The freer the access, the more varied the possible contracts, and the harder their effects are to assess. As of December 2026, none of these proposals is activated on Bitcoin.

*It is also called transaction introspection.*
