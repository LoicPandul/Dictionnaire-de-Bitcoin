Metric that quantifies the total number of hashes expected to produce a given blockchain. Chainwork is the criterion for determining the valid chain: nodes always follow the chain with the greatest chainwork, not simply the one with the most blocks. The calculation relies on the difficulty target of each block. For a given block, the average number of hashes needed to obtain a hash less than or equal to the target is:
$$\frac{2^{256}}{target\ +\ 1}$$

The total chainwork of a chain is the sum of these values for every block, from the genesis block up to the block in question. Because difficulty varies over time, two chains of identical length can have very different chainwork: a chain mined under high difficulty can have more chainwork than a longer chain built under an artificially low difficulty.

![Two branches start from the same ancestor: the longer one has 6 low-difficulty blocks (chainwork 6), the shorter one 3 high-difficulty blocks (chainwork 12), and nodes follow the shorter one.](../../../fr/c/chainwork/assets/image-1.png)

In the first version of the software, Satoshi Nakamoto used the number of blocks as the criterion for selecting the valid chain. This approach was vulnerable to manipulation, because an attacker could build a longer chain by keeping the difficulty low. Chainwork replaced this metric to guarantee that the valid chain is the one that required the most actual work. The value is available through the `bitcoin-cli getblock` command in the `chainwork` field.
