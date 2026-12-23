Mode de diffusion de Bitcoin Core qui envoie une transaction au moyen de connexions de courte durée passant par Tor ou I2P, afin de dissimuler le nœud d'où elle provient. Il s'active avec l'option `-privatebroadcast`, apparue dans la version 31.0 et désactivée par défaut, et s'applique aux transactions soumises par la commande RPC `sendrawtransaction`.

Dans la diffusion classique, le nœud place la transaction dans sa mempool puis l'annonce à ses pairs. Avec ce mode, lorsqu'Alice soumet une transaction, son nœud vérifie qu'elle serait acceptée sans l'ajouter à sa mempool. Il ouvre ensuite 3 connexions dédiées vers des pairs tirés de sa liste d'adresses, leur transmet la transaction, puis les ferme. Ces pairs peuvent être des services Tor, des nœuds I2P ou des adresses IPv4 et IPv6 jointes à travers Tor. Chaque connexion ne transporte qu'une seule transaction, et le message `version` n'y donne ni l'heure, ni l'adresse, ni le nom réel du logiciel d'Alice, ce qui évite de rattacher entre elles 2 de ses transactions.

Le nœud considère la diffusion réussie lorsqu'un pair lui renvoie la transaction. D'ici là, et tant qu'elle reste acceptable, il recommence l'envoi, dans la limite de 1 000 tentatives depuis la version 32.1. La commande `getprivatebroadcastinfo` permet de suivre les transactions en attente, et `abortprivatebroadcast` de les retirer.

![La transaction d'Alice sort par 3 connexions brèves à travers Tor ou I2P, se répand dans le réseau, puis revient à son nœud par un pair habituel.](./assets/image-1.png)

La fonction est déclarée expérimentale et la dissimulation n'est pas garantie : la version 31.1 a corrigé un cas où une connexion passait par le clearnet et révélait l'adresse IP. Les transactions du portefeuille intégré, ainsi que leur rediffusion, suivent toujours la voie classique.

*En français, on peut parler de « diffusion privée ».*
