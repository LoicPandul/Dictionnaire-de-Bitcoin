Implémentation du protocole Ark développée par l'entreprise Ark Labs. Son serveur, arkd, est écrit en Go et publié sous licence MIT. Arkade est ouvert sur le réseau principal de Bitcoin depuis octobre 2025.

L'ensemble comprend arkd, accompagné de ses services arkd-wallet et arkd-signer, des SDK dans plusieurs langages, dont TypeScript, Go et Rust, et le portefeuille Arkade Wallet.

Le rafraîchissement des VTXO, appelés *virtual outputs*, passe par un *batch swap* : les participants signent un nouvel arbre de transactions, puis des forfeit transactions, rendues atomiques par des *connectors*. Un paiement hors round passe par une checkpoint transaction puis une seconde transaction, cosignées par le serveur. Tant que le VTXO reçu n'a pas été inscrit dans un round, son bénéficiaire reste exposé à une double dépense organisée par l'expéditeur avec le serveur. Les paiements Lightning sont assurés par des *solvers*, des prestataires au rôle distinct de celui du serveur.

Le code d'arkd prend en charge mainnet, testnet3, signet, mutinynet et regtest. En décembre 2026, Ark Labs exploite des serveurs publics sur mainnet, mutinynet et signet. À l'ouverture sur mainnet, en bêta publique, Ark Labs prévenait qu'Arkade n'était pas prêt à recevoir les économies de toute une vie.

*La documentation d'Arkade nomme « operator » le serveur Ark, « commitment transaction » la transaction de round et « renewal » le rafraîchissement. Son site présente Arkade comme une extension ouverte et programmable de Bitcoin.*
