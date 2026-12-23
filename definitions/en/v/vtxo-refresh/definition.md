Operation by which a user exchanges VTXOs, before they expire, for new VTXOs included in a round. Bark calls it a refresh, Arkade a renewal, carried out through a batch swap.

It serves first of all to push back the deadline beyond which the server can take back the funds. When the user signs the new tree themselves, it also restores the trust model of a VTXO received out of round: that model then stops resting on the absence of collusion between the sender and the server. Finally, it shortens the chain of transactions of a unilateral exit, when out-of-round payments have lengthened it.

Alice announces the VTXOs she wants to replace, signs with the server her branch of the new transaction tree, then a forfeit transaction for each old VTXO. The exchange is atomic, thanks to hashlocks in Bark and to connectors in Arkade. The server advances the new funds and may charge for this service.

In practice, the wallet takes care of it. As of December 2026, Bark starts a refresh by default on mainnet when 216 blocks remain, about 36 hours, and the Arkade SDK three days before the deadline, as long as the application is running.

Bark and Arkade both document a delegated refresh, for a device that may be turned off at the wrong moment. With Bark, the server signs the new branches in the user's place; the user must come back to sign their forfeit transaction before the old VTXO expires and must trust that this server has destroyed the key with which it signed on their behalf. With Arkade, the user first places their funds in a delegate contract, which a third-party delegate can renew near the deadline without holding the user's keys. A rule checked by the operator prevents this delegate from diverting the funds.
