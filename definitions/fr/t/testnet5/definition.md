Réseau de test public de Bitcoin, spécifié par le BIP-0095 et destiné à remplacer testnet4. Comme sur les autres testnets, ses bitcoins n'ont aucune valeur. Il possède son propre bloc de Genèse, si bien qu'une transaction ne peut pas être rejouée d'un réseau à l'autre, alors que les formats d'adresses sont identiques.

Sa raison d'être tient à une exception de testnet4 : un bloc peut y être miné à la difficulté minimale lorsque plus de 20 minutes se sont écoulées depuis le précédent, sauf s'il ouvre une période d'ajustement de la difficulté. Des mineurs ont exploité cette règle de façon systématique, ce qui provoquait de fréquentes petites réorganisations. Testnet5 la supprime, et relève la difficulté minimale à environ 1 000 000, contre 1 sur testnet4. Ce seuil freine le minage en rafale juste après le lancement, tout en restant à la portée d'un seul ASIC.

Testnet5 applique aussi dès le premier bloc les règles du BIP-0054 (*consensus cleanup*), un soft fork proposé qui n'est pas actif sur le mainnet en décembre 2026. Les mineurs peuvent ainsi vérifier que leurs logiciels les respectent.

Son bloc de Genèse date du 14 novembre 2026. La coinbase contient cette date et le hachage du bloc 975 744 du mainnet, ce qui empêchait de miner des blocs à l'avance. Le réseau utilise le port `18353` et le préfixe de message `0x46495645`, soit « FIVE » en ASCII.

En décembre 2026, aucune version publiée de Bitcoin Core ne prend en charge testnet5 : la *pull request* qui l'ajoute est encore ouverte. Le portefeuille Sparrow (depuis la version 2.5.7) et la bibliothèque Rust Bitcoin l'ont déjà intégré.
