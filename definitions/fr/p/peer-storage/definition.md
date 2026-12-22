Service du protocole Lightning par lequel un nœud conserve pour un pair un petit bloc de données chiffrées et le lui rend à chaque reconnexion. Il sert surtout à retrouver de quoi récupérer les fonds des canaux après une perte de données.

Un nœud qui offre ce service l'annonce par `option_provide_storage`. Supposons qu'Alice ait un canal avec Bob. Elle chiffre sa sauvegarde et la lui confie dans un message `peer_storage`. Ce bloc est limité à 65 531 octets, et la spécification recommande de le compléter jusqu'à cette taille pour que Bob ne déduise rien de sa longueur. Bob garde la dernière version reçue et la renvoie dans un message `peer_storage_retrieval` après chaque reconnexion. Si Alice a perdu son disque, elle restaure son nœud à partir de sa graine, récupère le bloc, le déchiffre et sait quels canaux faire fermer.

Bob ne peut pas lire les données, et une modification se détecte grâce au chiffrement. Il peut en revanche les effacer ou rendre une version périmée, si bien qu'Alice ne doit pas compter recevoir la plus récente. La spécification recommande à Bob d'attendre au moins 2 016 blocs après la fermeture de ses canaux avec Alice avant de supprimer le bloc.

Le mécanisme est entré dans le BOLT-01 en janvier 2025. Core Lightning s'en sert pour distribuer sa sauvegarde statique des canaux (SCB) et offre ce stockage par défaut depuis sa version 25.05. LDK le prend aussi en charge, avec un plafond de 1 024 octets par pair, ainsi qu'Eclair, qui ne l'active pas par défaut.

*En français, on peut parler de « stockage chez les pairs ».*
