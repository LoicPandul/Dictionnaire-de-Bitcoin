Acronym for *Miner Extractable Value*. Value that a miner can derive from the composition of a block, by choosing, excluding, or ordering transactions, beyond what a simple fee-rate-based selection like that of Bitcoin Core earns.

The term comes from the paper *Flash Boys 2.0*, posted online in April 2019 by Philip Daian and seven coauthors. They study bots that pay high fees to get ahead of the users of decentralized exchanges. In the case of Ethereum, the term is now Maximal Extractable Value, since validators have replaced miners there.

On Bitcoin, the UTXO model makes the most exposed protocols harder to set up. MEV does appear, however, when the order of transactions decides an outcome, as in some token protocols. Alice may then want to pay a miner so that her transaction goes ahead of any other involving the same contract.

This payment can take the form of out-of-band fees, paid directly to the miner instead of appearing in the transaction. The risk is mining centralization: large miners find blocks more regularly and therefore attract these payments, and exploiting MEV requires capital and expertise. Their additional revenue would make them grow further, which would make censorship easier.

In February 2025, Matt Corallo and a developer named 7d5x9 proposed on Delving Bitcoin a public marketplace for transaction ordering, MEVpool. Miners, even small ones, would work there on blocks whose full content they would only discover after finding the proof of work.
