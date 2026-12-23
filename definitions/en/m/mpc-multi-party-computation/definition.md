Acronym for *Multi-Party Computation*, also called secure multi-party computation. It refers to cryptographic protocols that allow several parties to jointly compute a result from their private data, without revealing that data to one another.

Andrew Yao posed the problem in 1982 with two millionaires who want to know which of them is richer without disclosing their wealth. Goldreich, Micali, and Wigderson addressed the case of an arbitrary computation in 1987, under the assumption of an honest majority of participants.

Applied to signing, the computation involves a private key split into shares, and the parties sign without having to reconstruct it. It is one way of building a threshold signature, used in custody: for example, one share can be entrusted to the client, another to a service provider, and a third to a backup device, with two of them required.

The comparison with a multisig concerns where the rule is enforced. With MPC, the chain sees only an ordinary signature: the threshold is neither written into the script nor verified by nodes, it depends on the protocol and on the participants' software. A script multisig, by contrast, places the public keys and the threshold in the spending condition. MPC hides this policy and saves on fees, at the cost of more complex cryptography, particularly with ECDSA. In August 2023, for example, Fireblocks published vulnerabilities that could allow an attacker with privileged access to extract keys: one stemmed from the GG18 and GG20 protocols themselves, the other from implementations that deviated from Lindell17.

*In the RGB protocol, the acronym MPC refers to something else, the Multi Protocol Commitment.*
