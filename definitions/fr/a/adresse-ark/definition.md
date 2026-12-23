Chaîne de caractères qu'un utilisateur du protocole Ark communique à un payeur pour recevoir des VTXO sur un serveur Ark donné. Elle est encodée en `Bech32m`, comme les adresses Taproot, et commence par `ark1` sur le réseau principal ou `tark1` sur les réseaux de test. Elle désigne un destinataire à l'intérieur d'Ark.

Une adresse Ark indique au payeur sur quel serveur se trouve le destinataire, et à quelle clé ou à quelles conditions attribuer le nouveau VTXO. Si Bob donne son adresse à Alice, le portefeuille d'Alice vérifie d'abord que le serveur désigné est le sien, puis construit pour Bob un VTXO conforme à ce que l'adresse décrit.

La spécification BOAT-0001, commune aux implémentations, fixe le préfixe et un numéro de version, puis laisse chaque version définir son contenu. La version 0, celle d'Arkade, contient la clé publique du serveur (32 octets) et la clé de sortie Taproot du destinataire (32 octets), qui engage ses conditions de dépense. La version 1, celle de Bark, contient un identifiant du serveur sur 4 octets (tiré du `SHA256` de sa clé publique), la politique de VTXO voulue, en pratique la clé publique de l'utilisateur, et des moyens de lui remettre le VTXO, comme une boîte aux lettres hébergée par le serveur.

En décembre 2026, les deux formats sont incompatibles : Bark rejette une adresse de version 0 et arkd n'accepte que la version 0. Les premiers caractères les distinguent, `ark1q` pour Arkade et `ark1p` pour Bark sur le réseau principal.

*La documentation d'Arkade parle d'« Arkade address ».*
