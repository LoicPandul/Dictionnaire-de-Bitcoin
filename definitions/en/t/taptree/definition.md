Merkle tree that gathers the alternative scripts of a Taproot (P2TR) output and whose root is committed to in the output key. It is the form that the idea of MAST takes in BIP-0341.

Each leaf (tapleaf) associates a script with a leaf version, a byte that designates the rules to apply to that script. As of December 2026, the only version in force is `0xc0`, that of Tapscript. The others are reserved for future soft forks.

The wallet first computes the `TapLeaf` tagged hash of each leaf, from its version and its script. It then combines the hashes in pairs using the `TapBranch` hash, after sorting the two hashes of each pair, until it obtains the root. Thanks to this sorting, the proof for a leaf does not need to indicate on which side each sibling node is.

Take three scripts, A, B, and C. Alice expects to use A most often: she places it at depth 1, then B and C at depth 2, under a common node. Spending with A requires providing a single 32-byte hash, against two for B or C. The tree therefore does not need to be balanced, and BIP-0341 suggests a Huffman tree when the probabilities are known. The depth is limited to 128.

![In this unbalanced taptree, the proof for script A, at depth 1, takes a single 32-byte hash, against two hashes, or 64 bytes, for B and C, at depth 2.](./assets/image-1.png)

The blockchain shows only the leaf used and the hashes needed for its proof. The wallet must therefore keep the tree, for example in a `tr()` descriptor, in order to build these proofs. The P2MR proposal (BIP-0360) reuses the same tree, without an internal key.

*It is also written TapTree, and called a script tree.*
