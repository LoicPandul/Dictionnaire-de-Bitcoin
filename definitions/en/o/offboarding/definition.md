Cooperative withdrawal of bitcoin from Ark to an on-chain address: the user gives up VTXOs to the Ark server, which pays them the corresponding sum, minus fees, in a Bitcoin transaction. It is the normal way to leave Ark.

Alice provides the destination address. The server builds a transaction that pays this address and includes a connector output. Alice checks the payment, then signs for each VTXO a forfeit transaction that spends it together with a connector taken from this output. These transactions are therefore valid only if the payment transaction exists on the blockchain: the server cannot take her VTXOs without paying her the funds. It then broadcasts the transaction.

The timing differs between implementations. Arkade, which also speaks of a collaborative exit, includes the withdrawal in a batch swap: the on-chain transaction of that batch pays the address. Since adopting hArk, bark has built a dedicated transaction for the withdrawal, without waiting for a round. The same mechanism makes it possible to pay a third party's address.

Offboarding is not the same as a unilateral exit. It requires the server's cooperation and fits in one on-chain transaction. A unilateral exit does without the server, but requires publishing a chain of transactions, paying their fees, and waiting for a timelock.

*It is also called a cooperative withdrawal.*
