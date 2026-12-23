Schéma de signature dans lequel au moins $t$ participants parmi $n$ doivent coopérer pour produire une signature unique, vérifiable avec une seule clé publique. Tant que moins de $t$ d'entre eux sont compromis, aucune signature ne peut être forgée.

Prenons un 2-sur-3 entre Alice, Bob et Charlie. Une génération de clés, confiée à un distributeur de confiance ou à un protocole distribué (DKG), remet à chacun une part de la clé privée selon le partage de secret de Shamir, ainsi que la clé publique commune. Pour dépenser, Alice et Charlie produisent chacun une signature partielle avec leur part, puis les combinent. La clé privée complète n'est pas reconstituée pour signer et, avec un DKG, personne ne la connaît jamais.

La différence avec un multisig par script tient à ce que montre la chaîne. Un script 2-sur-3 fixe les 3 clés publiques et le seuil, révélés à la dépense et contrôlés par `OP_CHECKMULTISIG` ou `OP_CHECKSIGADD`. Avec une signature à seuil, la dépense ressemble à celle d'un portefeuille à clé unique : elle pèse moins lourd et ne révèle ni le seuil ni le nombre de participants. En contrepartie, la signature ne dit pas qui a participé, et la création des clés demande une étape commune que le multisig par script n'exige pas.

![Pour un même 2-sur-3 signé par Alice et Charlie, le multisig par script publie 3 clés, le seuil et 2 signatures, la signature à seuil une seule clé et une seule signature.](./assets/image-1.png)

Yvo Desmedt et Yair Frankel décrivent des cryptosystèmes à seuil à la conférence CRYPTO de 1989. La RFC 9591 spécifie FROST depuis 2024, mais ses signatures sont incompatibles avec le BIP-0340, donc avec Taproot. Le BIP-0445, entré dans le dépôt des BIP en décembre 2026 avec le statut de brouillon (*Draft*), en définit une variante compatible, qui couvre la signature et laisse de côté la génération des clés.

*En anglais, on parle de « threshold signature ». Lorsque tous les participants doivent signer, une multisignature comme MuSig2 suffit, sans partage de secret.*
