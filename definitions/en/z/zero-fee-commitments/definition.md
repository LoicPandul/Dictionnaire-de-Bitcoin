Type of Lightning channel, named `zero_fee_commitments` in the BOLTs, whose commitment transactions set no mining fee in advance. The fees are supplied at broadcast time by a child transaction.

In earlier channels, the two peers must agree on a fee rate and update it with the `update_fee` message, although nobody knows when the transaction will be published. A disagreement during a fee spike can lead to the channel being force-closed. Here, the rate is 0 and `update_fee` disappears. The commitment transaction and the HTLC transactions move to version 3, subject to the TRUC rules. The two usual anchors are replaced by a single P2A output, which anyone can spend.

Suppose Alice closes the channel without Bob's consent. She broadcasts her commitment transaction with a child that spends the anchor and a UTXO from her wallet, at the current fee rate. The network evaluates the two transactions as a package. The anchor receives the value of the outputs too small to be created, up to a limit of 240 sats: beyond that, the surplus goes to fees.

Each node must therefore keep some on-chain bitcoin to pay for this child, and broadcasting requires nodes that relay these formats, such as Bitcoin Core from version 29.0 onwards. The maximum size of TRUC transactions also limits to 114 the number of HTLCs that each peer accepts.

The specification was merged on May 4, 2026. LDK, since version 0.2, and Eclair, since version 0.14.0 and on an experimental basis, have supported this channel type, disabled by default as of December 2026.

*The abbreviation 0FC is also used.*
