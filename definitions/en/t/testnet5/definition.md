Public Bitcoin test network, specified by BIP-0095 and intended to replace testnet4. As on other testnets, its bitcoin has no value. It has its own genesis block, so a transaction cannot be replayed from one network to the other, although the address formats are identical.

Its reason for being is an exception in testnet4: a block can be mined there at minimum difficulty when more than 20 minutes have passed since the previous one, unless it opens a difficulty adjustment period. Miners exploited this rule systematically, which caused frequent small reorganizations. Testnet5 removes it, and raises the minimum difficulty to about 1,000,000, compared with 1 on testnet4. This threshold curbs burst mining right after launch, while remaining within reach of a single ASIC.

Testnet5 also enforces, from the first block, the rules of BIP-0054 (consensus cleanup), a proposed soft fork that is not active on mainnet in December 2026. Miners can thus check that their software complies with them.

Its genesis block dates from November 14, 2026. The coinbase contains this date and the hash of mainnet block 975,744, which prevented blocks from being mined in advance. The network uses port `18353` and the message prefix `0x46495645`, that is, "FIVE" in ASCII.

As of December 2026, no released version of Bitcoin Core supports testnet5: the pull request that adds it is still open. The Sparrow wallet (since version 2.5.7) and the Rust Bitcoin library have already integrated it.
