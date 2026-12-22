Concatenates the top two items of the stack (that is, joins them end to end). This opcode is disabled in Bitcoin, so it cannot be used: a legacy or SegWit v0 script that contains it is invalid, and in Tapscript its value is that of an `OP_SUCCESS`, which makes the script valid outright without concatenating anything. However, BIP-0347 proposes adding it to Tapscript to allow items on the stack to be combined, which would improve the expressiveness of the language. This one additional tool could enable:
* The use of Lamport signatures, which are in principle resistant to quantum attacks;
* The creation of vaults;
* The use of covenants;
* Or the use of non-equivocation contracts.

![OP_CAT pops the top two stack elements, a then b, and replaces them with a single element ab, their concatenation, which cannot exceed 520 bytes.](../../../fr/o/op-cat-0x7e/assets/image-1.png)
