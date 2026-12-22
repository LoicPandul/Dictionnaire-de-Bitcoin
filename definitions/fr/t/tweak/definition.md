Dans le domaine de la cryptographie, « tweaker » une clé publique consiste à modifier cette clé en utilisant une valeur additive appelée le « tweak » de telle sorte qu'elle reste utilisable avec la connaissance de la clé privée d'origine et du tweak. Techniquement, un tweak est une valeur scalaire $t$ dont le point correspondant $tG$ est ajouté à la clé publique initiale. Si $P$ est la clé publique et $t$ est le tweak, la clé publique tweakée $Q$ devient :
$$
Q = P + tG
$$

Où $G$ est le générateur de la courbe elliptique utilisée. Cette opération permet d'obtenir une nouvelle clé publique dérivée de la clé originale tout en conservant certaines propriétés cryptographiques permettant de l'utiliser. Par exemple, on utilise cette méthode pour les adresses Taproot (P2TR) afin de pouvoir dépenser soit en présentant une signature Schnorr de façon traditionnelle, soit en remplissant l'une des conditions énoncées dans un arbre de Merkle, également appelé « MAST ». Le BIP-0341 recommande de tweaker aussi une sortie sans arbre de scripts, avec $t$ calculé à partir de la seule clé $P$, pour qu'aucun chemin de script caché ne soit possible.

![Taproot : la clé publique interne P et la racine de l'arbre de scripts (MAST) donnent le tweak t = H(P ‖ racine), d'où la clé publique tweakée Q = P + tG.](./assets/image-1.png)
