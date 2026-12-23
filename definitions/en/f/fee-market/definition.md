Ongoing auction in which Bitcoin users compete for the limited space in blocks. Each offers a fee, and miners first pick the transactions that pay the most per unit of size.

The supply of space does not follow demand. Consensus caps the weight of a block at 4,000,000 units, and the difficulty adjusts so that a block arrives every 10 minutes on average. When transactions pour in, they wait in mempools and the price of space rises.

Imagine that Alice and Bob each broadcast a 200 vB transaction. Alice offers 2 sat/vB, that is, 400 sats, and Bob 20 sat/vB, that is, 4,000 sats. If space runs short, a miner picks Bob's. Alice can wait for a lull or bump her fee with RBF or CPFP. Each selected transaction pays what its sender offered, even if others got into the block for less.

When blocks do not fill up, the fee rate can drop to the minimum relay fee rate, a policy threshold and not a consensus one, set by default to 0.1 sat/vB since Bitcoin Core 29.1. Conversely, block 840,000, on April 20, 2024, the day of the halving and of the launch of the Runes protocol, earned about 37.6 BTC in fees against 3.125 BTC in subsidy.

According to the white paper, once issuance is over, miners can be compensated by fees alone. The block size, which governs the amount of space for sale, was also the subject of the blocksize war.
