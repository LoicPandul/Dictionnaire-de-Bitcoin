Type of zero-knowledge proof used in Confidential Transactions to demonstrate that a committed amount lies within a valid range, without revealing its exact value. Rangeproofs prevent a user from creating negative or excessively large amounts that would allow units of money to be fraudulently generated, while preserving the privacy of the transaction.

On Liquid, rangeproofs rely on Borromean ring signatures, still in use in 2026. Bulletproofs and Bulletproofs++ produce more compact proofs, but Elements, the software behind Liquid, does not use them for amounts.
