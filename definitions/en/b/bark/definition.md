Implementation of the Ark protocol developed by the company Second. Its server, captaind, is written in Rust and released under the MIT license. Bark has been open on Bitcoin mainnet since June 2026.

The stack comprises captaind, along with its watchmand process, the bark command-line wallet and its barkd daemon, SDKs in several languages, including Rust, Kotlin, and Swift, and the Bark Wallet app.

Refreshing VTXOs goes through a round: the participants sign a new transaction tree, then forfeit transactions, made atomic by hashlocks (hArk protocol). An out-of-round payment goes through a checkpoint transaction and then a second transaction, both cosigned by the server. Until the received VTXO has been included in a round, its recipient remains exposed to a double spend arranged by the sender with the server. Lightning payments are handled by the Ark server itself.

The Bark code supports mainnet, signet, mutinynet, and regtest. As of December 2026, Second runs public servers on mainnet and signet. As of that date, its documentation advises users on mainnet to start with small amounts and not to keep more there than they are prepared to lose.

*Bark's documentation calls the server the "Ark server", an out-of-round payment "arkoor", and the renewal of VTXOs a "refresh".*
