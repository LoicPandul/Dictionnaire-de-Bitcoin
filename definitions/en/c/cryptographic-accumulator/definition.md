Cryptographic structure that summarizes a set of elements into a short value and makes it possible to prove that an element belongs to that set without presenting all the others.

The verifier keeps only the summary value. Whoever wants to demonstrate that an element is a member provides the verifier with that element together with a piece of data called a proof, and the verifier redoes the computation to compare it with its value. Forging a proof for an absent element must be infeasible in practice.

The Merkle tree is the most common example on Bitcoin: the root written in a block header summarizes its transactions, and a Merkle proof uses one hash per level to show that one of them is included. Other accumulators rely on number theory. In 1993, Josh Benaloh and Michael de Mare described "one-way accumulators" based on modular exponentiation, whose proof fits in a single number, provided that the factorization of the modulus remains unknown.

A dynamic accumulator additionally supports adding and removing elements. Utreexo, designed by Tadge Dryja, applies one to the UTXO set by means of a forest of Merkle trees: a node keeps only their roots, and spends reach it accompanied by their proofs. The storage gain has a cost, because other nodes must keep what is needed to produce these proofs, which change as the set evolves.

Summarizing a set is not enough to make an accumulator. The `MuHash` that Bitcoin Core uses to condense the UTXO set is updated with each addition or removal, but does not make it possible to prove that an element belongs to it.
