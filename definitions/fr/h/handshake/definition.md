Échange de messages par lequel 2 machines ouvrent une communication et conviennent de ses paramètres avant de se transmettre des données utiles. Sur le réseau pair-à-pair de Bitcoin, il repose sur les messages `version` et `verack`.

Prenons un nœud d'Alice qui se connecte à celui de Bob. Alice envoie un message `version`, qui indique notamment sa version du protocole, les services qu'elle offre, son heure, l'adresse de son correspondant, le nom de son logiciel, la hauteur de sa chaîne et si elle souhaite recevoir les transactions. Il contient aussi un nombre aléatoire, grâce auquel un nœud détecte qu'il s'est connecté à lui-même. Bob répond avec son propre `version`, puis chacun accuse réception de celui de l'autre par un `verack`, un message sans contenu. La connexion emploie alors la plus basse des deux versions de protocole.

Certaines fonctionnalités se négocient entre ces deux messages. `wtxidrelay` annonce que les transactions seront désignées par leur wtxid, et `sendaddrv2` que le nœud comprend le format d'adresses `addrv2`. Le BIP-0434 ajoute un message générique, `feature`, destiné aux nouveautés à venir, que Bitcoin Core gère depuis la version 32.1. Avec le transport chiffré P2P v2, un échange de clés précède tous ces messages.

![Pendant le handshake, Alice et Bob échangent leurs messages version, puis chacun annonce ses options avant d'envoyer son propre verack.](./assets/image-1.png)

Sur Lightning, le terme désigne l'ouverture de la connexion chiffrée décrite par le BOLT-08. Fondée sur le protocole Noise, elle se déroule en 3 actes, après quoi les deux nœuds s'envoient un message `init` qui annonce les fonctionnalités prises en charge.

*En français, on parle de « poignée de main ».*
