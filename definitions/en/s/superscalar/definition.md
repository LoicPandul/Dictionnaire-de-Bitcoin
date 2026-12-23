Channel factory proposal through which an LSP can open Lightning channels for many clients from a single UTXO, without a soft fork and without being able to take their funds. Published by ZmnSCPxj on Delving Bitcoin in September 2024, it is notably aimed at newcomers, who do not yet have any bitcoin and must buy inbound liquidity.

It assembles three pieces. The first is a tree of transactions prepared in advance, which splits the on-chain output into branches down to the channels between the LSP and each client. The participants concerned sign these transactions at the outset, which stands in for a covenant, and a client who wants to exit publishes only their own branch. The tree has an expiry date (timeout tree).

The second, borrowed from Decker and Wattenhofer, makes it possible to modify the inside of the tree off-chain, for example to add capacity to Alice's channel with the signatures of Alice, of her leaf neighbor, and of the LSP. Each new version carries a shorter relative timelock than the previous one and can therefore be confirmed before it. The number of updates is consequently limited. A November 2024 revision adds pseudo-Spilman factories to the leaves, where each sale of liquidity chains a transaction to the previous one, without shortening a timelock.

The third, laddering, consists in the LSP running several of these factories with staggered expiries. Clients move to a new one before theirs ends.

In the first version, the LSP could take everything back at expiry. In October 2024, ZmnSCPxj proposed the opposite: a transaction signed from the outset then hands the clients their funds and the LSP's unsold liquidity, so the LSP must act beforehand.

SuperScalar remains a proposal. An implementation presented in July 2026 by the pseudonymous developer 8144225309 has been tested on regtest and signet; in December 2026, without an external audit, it is not recommended for use on mainnet.
