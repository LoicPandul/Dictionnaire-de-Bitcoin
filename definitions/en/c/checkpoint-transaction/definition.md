Transaction signed in advance and kept off-chain, inserted between a VTXO spent out of round and the new VTXOs resulting from that payment. It spares the Ark server from having to publish a long chain of transactions when a user publishes the beginning of that chain after having given up what stems from it.

Without it, Alice could pay herself out of round hundreds of times, refresh all the VTXOs obtained, then start a unilateral exit limited to her initial VTXO. To enforce its forfeit transactions, the server would have to publish the whole chain at its own expense, sometimes more than a thousand transactions, or leave the funds to Alice.

The payment is therefore made in two steps: the checkpoint transaction spends the VTXO, then a second transaction spends the checkpoint output and creates the new VTXOs. This output keeps a path cosigned by the user and the server, through which the already signed payment goes, and adds a path that the server can take on its own later. Faced with Alice's exit, the server publishes only the checkpoint. Alice can no longer take back her old VTXO, and the recipients of the payment keep their transactions.

The forms differ. Bark creates separate checkpoint outputs for the recipient and for the change, and the server can sweep them on its own at expiry. arkd builds for each spent VTXO a checkpoint with a single value-bearing output, which the server can take back after a relative delay of about seven days on Ark Labs' main server in December 2026. In both cases, each out-of-round payment lengthens the path of a unilateral exit by two transactions.

*It is unrelated to the checkpoints formerly hardcoded in Bitcoin Core.*
