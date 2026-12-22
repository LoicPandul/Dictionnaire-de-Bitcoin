Clé publique à partir de laquelle se calcule la clé de sortie d'une sortie Taproot (P2TR). BIP-0341 la note $P$ et la distingue de la clé de sortie $Q$, la seule des deux qui figure dans le `scriptPubKey`.

Le passage de l'une à l'autre est un *tweak*. Le portefeuille calcule un haché étiqueté `TapTweak` à partir de $P$ et de la racine du taptree, s'il y en a un, puis ajoute à $P$ le point correspondant : $Q = P + tG$, où $t$ désigne ce haché.

Prenons un exemple. Le portefeuille d'Alice choisit une de ses clés comme clé interne et y associe un arbre qui contient un script de récupération. Il calcule $Q$ et en tire l'adresse de réception. Si Alice dépense par le chemin de clé, elle signe avec la clé privée de $P$ ajustée du même tweak, et $P$ n'apparaît pas sur la blockchain. Si elle passe par le script de récupération, elle doit publier $P$ dans le bloc de contrôle, afin que les nœuds recalculent $Q$ et vérifient que le script était bien engagé.

Un signataire a donc besoin de connaître $P$, que la clé de sortie ne permet pas de retrouver à elle seule. Les PSBT la transportent dans un champ dédié, et le descripteur `tr()` la prend comme premier argument. Elle peut aussi agréger les clés de plusieurs participants, ou être un point NUMS quand aucun chemin de clé n'est souhaité. La proposition `OP_INTERNALKEY` (BIP-0349, au statut de brouillon en décembre 2026) permettrait à un script de la pousser sur la pile.

*En anglais, on parle d'« internal key ».*
