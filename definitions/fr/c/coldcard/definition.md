Famille de *hardware wallets* fabriqués par la société canadienne Coinkite, conçus exclusivement pour Bitcoin. Les Coldcard peuvent être utilisés en mode *air-gapped*, c'est-à-dire sans jamais être connectés à un ordinateur, en échangeant les transactions par carte microSD, NFC ou QR codes. Ils intègrent des *secure elements* pour protéger les clés privées contre les accès physiques. Ils proposent de nombreuses fonctionnalités de sécurité avancées comme le « Brick Me PIN » (qui détruit les données) et le « Duress PIN » (qui ouvre un portefeuille leurre).

Il existe plusieurs Coldcard différents :
* La sous-famille des Mk (Mk3, Mk4, Mk5), qui intègre un clavier numérique uniquement, un petit écran, et ne dispose pas d'appareil photo pour scanner les QR codes ;
* La sous-famille des Q, le produit le plus haut de gamme de la marque, avec lecteur de QR codes, emplacement pour les piles et clavier QWERTY complet.

Entre mars 2021 et juillet 2026, une erreur de *firmware* a affaibli la génération des graines : environ 72 bits d'entropie au lieu de 128 sur les Mk4, Mk5 et Q, et moins encore sur les Mk2 et Mk3. Des attaquants ont recalculé des clés privées hors ligne et volé les fonds. Coinkite a publié des *firmwares* corrigés, mais une mise à jour ne répare pas une graine déjà créée : il faut en générer une nouvelle et y transférer ses bitcoins.
