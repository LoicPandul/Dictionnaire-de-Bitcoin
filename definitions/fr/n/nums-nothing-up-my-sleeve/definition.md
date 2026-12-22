Sigle de *Nothing Up My Sleeve* (« rien dans les manches »). Qualifie une valeur cryptographique tirée d'un procédé public et vérifiable, afin que chacun puisse constater que son auteur ne l'a pas choisie pour se ménager un secret. Les 64 constantes de `SHA256`, issues des racines cubiques des 64 premiers nombres premiers, en donnent un exemple.

Sur Bitcoin, le terme désigne surtout un point de la courbe secp256k1 dont personne ne connaît la clé privée. BIP-0341 en propose un, noté $H$, dont l'abscisse est le haché `SHA256` de l'encodage non compressé du point générateur $G$ :

```text
H = 0x50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0
```

Comme cette abscisse sort d'un haché, personne n'a pu fabriquer $H$ à partir d'une clé privée connue. Supposons qu'Alice et Bob veuillent une sortie Taproot qui ne se dépense que par ses scripts. Ils prennent $H$ comme clé interne, ce qui rend le chemin de clé inutilisable.

Employé tel quel, $H$ est reconnaissable dès qu'une dépense par script révèle la clé interne. BIP-0341 recommande donc d'utiliser $H + rG$, où $r$ est un entier tiré au hasard. Un observateur ne peut plus savoir que le chemin de clé était désactivé, et Alice peut le prouver à qui elle veut en communiquant $r$.

La spécification des canaux Taproot simples de Lightning définit son propre point NUMS, généré à partir de la phrase « Lightning Simple Taproot ». Il sert de clé interne à des sorties de la transaction d'engagement, dont les fonds ne sortent alors que par leurs scripts.

*On parle aussi d'« unspendable key » pour une clé de ce type.*
