Mechanism used by bitcoin exchanges to demonstrate that they actually hold their customers' assets. The goal is to prove the company's solvency by verifying that its bitcoin equals or exceeds the user balances it is supposed to hold.

Exchanges often use Merkle trees that include all of their users' balances. Each user can then verify that their balance is part of the total set, without revealing information about the other accounts. In parallel, the exchange publicly signs a message with the keys of the addresses that secure the bitcoin to prove that it controls them.

![Each customer balance is a leaf of a Merkle tree: the customer climbs from their leaf up to the root published by the exchange, without seeing the other balances.](../../../fr/p/preuve-de-reserves/assets/image-1.png)

However, these methods have significant limits, because proof of possession of funds does not prove the company's solvency. The exchange could, for example, secretly take on debt through collateralized loans secured by the same bitcoin used in the proof of reserves. It could also display a balance of borrowed bitcoin while remaining insolvent. The problem with proof of reserves is that it compares the exchange's assets only with its customers' balances, without taking its other debts into account.

Since 2019, at the initiative of Trace Mayer, every January 3, the anniversary of the genesis block, is "Proof of Keys" day (or Proof-of-Key Day). Bitcoin holders are invited to all withdraw their funds from exchanges and store them in self-custody wallets, in order to test the solvency of these platforms.

But in the end, the only real protection against the risk of an exchange going bankrupt is to keep one's bitcoin in self-custody.
