Programme enregistré dans la mémoire d'un appareil électronique, qui pilote directement son matériel. Il reste en place lorsque l'appareil est éteint et peut souvent être remplacé par une mise à jour.

Dans un hardware wallet, le firmware génère la graine, gère le code PIN et produit les signatures. Un firmware malveillant pourrait donc détourner les fonds : des appareils comme le Coldcard ou le Passport vérifient la signature d'une mise à jour avant de l'installer. Dans une machine de minage, il règle la fréquence et la tension des puces ASIC, pilote les ventilateurs et communique avec la pool. Celui du Bitaxe, ESP-Miner, est open source.

La signature atteste l'origine d'un firmware, sans rien dire de ses défauts. Fin juillet 2026, des attaquants ont volé des bitcoins sur des portefeuilles dont la graine avait été générée par un Coldcard. Depuis la version 4.0.1 de mars 2021, le firmware la tirait d'un générateur pseudo-aléatoire logiciel au lieu du générateur matériel de la puce. Sur les modèles les plus touchés, le fabricant, Coinkite, estime l'entropie effective à environ 40 bits, au lieu des 128 attendus. Un correctif a paru le 31 juillet, mais une mise à jour ne répare pas une graine existante : les utilisateurs exposés devaient en créer une nouvelle et y déplacer leurs fonds.

*En français, on parle parfois de « micrologiciel ».*
