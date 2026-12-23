Implementation of the Ark protocol developed by the company Ark Labs. Its server, arkd, is written in Go and released under the MIT license. Arkade has been open on Bitcoin mainnet since October 2025.

The stack comprises arkd, along with its arkd-wallet and arkd-signer services, SDKs in several languages, including TypeScript, Go, and Rust, and the Arkade Wallet.

Refreshing VTXOs, called virtual outputs, goes through a batch swap: the participants sign a new transaction tree, then forfeit transactions, made atomic by connectors. An out-of-round payment goes through a checkpoint transaction and then a second transaction, both cosigned by the server. Until the received VTXO has been included in a round, its recipient remains exposed to a double spend arranged by the sender with the server. Lightning payments are handled by solvers, service providers whose role is distinct from that of the server.

The arkd code supports mainnet, testnet3, signet, mutinynet, and regtest. As of December 2026, Ark Labs runs public servers on mainnet, mutinynet, and signet. When Arkade opened on mainnet, in public beta, Ark Labs warned that it was not ready to hold anyone's life savings.

*Arkade's documentation calls the Ark server the "operator", the round transaction the "commitment transaction", and a refresh a "renewal". Its website presents Arkade as an open and programmable extension of Bitcoin.*
