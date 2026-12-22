Bibliothèque cryptographique et utilitaire *open source* développée par Blockstream, conçue pour faciliter l'intégration de fonctions Bitcoin dans des applications. Elle fournit des primitives bas niveau pour la gestion des clés, la construction de transactions, l'encodage d'adresses et les opérations sur les PSBT.

Libwally-core est écrite en C pour être portable et performante, avec des *bindings* disponibles pour Python, Java, JavaScript et d'autres langages. Elle s'appuie sur `libsecp256k1` pour les opérations cryptographiques sur la courbe elliptique.

Elle est notamment utilisée comme dépendance centrale de Core Lightning (CLN) pour toutes les opérations liées aux portefeuilles et aux transactions. D'autres projets comme la Blockstream App (anciennement Green) l'utilisent également.
