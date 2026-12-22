Instant payment mechanism within the Ark protocol that makes it possible to transfer VTXOs between users without waiting for the next round. Since Ark rounds are infrequent (one per hour on Second's server in 2026) and require liquidity from the ASP, OOR payments offer a fast and less costly alternative for routine transfers.

To make an OOR payment, the sender creates a transaction that reuses the forfeit clause of the VTXO's policy, which redirects the VTXO to a new VTXO owned by the recipient. The ASP co-signs this transaction, then the sender passes it to the recipient. In both Bark and Arkade, the transfer actually goes through two off-chain transactions: a checkpoint transaction, which spends the original VTXO, then the one that creates the recipient's VTXO. If the sender tries to exit on-chain with a VTXO that has already been spent, the ASP thus has only the first one to broadcast. The resulting OOR VTXO has the same properties as a regular VTXO: it can be used as an input in a round or serve for a new OOR payment.

![OOR payment: Alice and the ASP co-sign an out-of-round transaction that redirects Alice's VTXO to a VTXO owned by Bob, which Bob can then refresh in the next round.](../../../fr/o/oor-payment/assets/image-1.png)

The trust model differs, however, from payments made in a round. The recipient of an OOR payment must trust the sender and the ASP not to collude to carry out a double spend. In case of fraud, the signatures of both spends become public, which allows the recipient to prove the violation cryptographically. The user can at any time submit their OOR VTXO in the next round to refresh it into a regular, fully trustless VTXO.

OOR payments are sometimes referred to as "arkoor".
