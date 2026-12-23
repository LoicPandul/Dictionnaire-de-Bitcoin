Operation by which the user of a layer 2 recovers their bitcoin on the main blockchain without the consent or help of their partners or of the operator. It relies on transactions signed in advance, which the user broadcasts themselves. It serves as a recourse when the other party disappears or refuses to cooperate.

On Lightning, this is the force close: Alice publishes her latest commitment transaction, then waits out the delay set by the channel, often on the order of a day or more, before spending her share. On Ark, she broadcasts one by one, from root to leaf, the transactions that lead to her VTXO, each of which must be confirmed before the next, then claims the funds after a relative timelock. All these transactions must be confirmed before the VTXO expires, and a VTXO received out of round remains exposed to collusion between the sender and the server. On Spark and statechains, the user likewise broadcasts timelocked transactions.

This recourse has a cost: the on-chain fees of each published transaction must be paid, which can exceed the value of a small amount. As of December 2026, Spark thus advises against exiting a leaf of about 16,000 sats or less.

Some layer 2s offer no exit of this kind. On a federated sidechain such as Liquid, the bitcoin is held by the federation, and the return to the main blockchain goes through it.

*It is sometimes called an "emergency exit".*
