Implémentation du protocole Ark développée par l'entreprise Second. Son serveur, captaind, est écrit en Rust et publié sous licence MIT. Bark est ouvert sur le réseau principal de Bitcoin depuis juin 2026.

L'ensemble comprend captaind, accompagné de son processus watchmand, le portefeuille en ligne de commande bark et son démon barkd, des SDK dans plusieurs langages, dont Rust, Kotlin et Swift, et l'application Bark Wallet.

Le rafraîchissement des VTXO, appelé *refresh*, passe par un round : les participants signent un nouvel arbre de transactions, puis des forfeit transactions, rendues atomiques par des *hash-locks* (protocole hArk). Un paiement hors round passe par une checkpoint transaction puis une seconde transaction, cosignées par le serveur. Tant que le VTXO reçu n'a pas été inscrit dans un round, son bénéficiaire reste exposé à une double dépense organisée par l'expéditeur avec le serveur. Les paiements Lightning sont assurés par le serveur Ark lui-même.

Le code de Bark prend en charge mainnet, signet, mutinynet et regtest. En décembre 2026, Second exploite des serveurs publics sur mainnet et signet. À cette date, sa documentation conseille, sur mainnet, de commencer par de petits montants et de ne pas y conserver plus que ce que l'on accepte de perdre.

*La documentation de Bark nomme « Ark server » le serveur, « arkoor » le paiement hors round et « refresh » le rafraîchissement.*
