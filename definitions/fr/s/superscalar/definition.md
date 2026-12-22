Proposition de *channel factory* grâce à laquelle un LSP peut ouvrir des canaux Lightning à de nombreux clients à partir d'un seul UTXO, sans soft fork et sans pouvoir leur prendre leurs fonds. Publiée par ZmnSCPxj sur Delving Bitcoin en septembre 2024, elle vise notamment les nouveaux venus, qui n'ont pas encore de bitcoins et doivent acheter de la liquidité entrante.

Elle assemble trois pièces. La première est un arbre de transactions préparées à l'avance, qui découpe la sortie on-chain en branches jusqu'aux canaux entre le LSP et chaque client. Les participants concernés signent ces transactions au départ, ce qui tient lieu de covenant, et un client qui veut sortir ne publie que sa branche. L'arbre a une date d'expiration (*timeout tree*).

La deuxième, empruntée à Decker et Wattenhofer, permet de modifier l'intérieur de l'arbre hors chaîne, par exemple pour ajouter de la capacité au canal d'Alice avec les signatures d'Alice, de son voisin de feuille et du LSP. Chaque nouvelle version porte un timelock relatif plus court que la précédente et peut ainsi être confirmée avant elle. Le nombre de mises à jour est donc limité. Une révision de novembre 2024 ajoute aux feuilles des usines *pseudo-Spilman*, où chaque vente de liquidité enchaîne une transaction à la précédente, sans raccourcir de timelock.

La troisième, l'échelonnement (*laddering*), consiste pour le LSP à faire vivre plusieurs de ces usines aux échéances décalées. Les clients passent dans une nouvelle avant la fin de la leur.

Dans la première version, le LSP pouvait tout reprendre à l'expiration. En octobre 2024, ZmnSCPxj a proposé l'inverse : une transaction signée dès l'origine remet alors aux clients leurs fonds et la liquidité invendue du LSP, qui doit donc agir avant.

SuperScalar reste une proposition. Une implémentation présentée en juillet 2026 par le développeur pseudonyme 8144225309 a été testée sur regtest et signet ; en décembre 2026, faute d'audit externe, elle est déconseillée sur mainnet.
