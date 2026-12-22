Opération par laquelle l'utilisateur d'une surcouche récupère ses bitcoins sur la blockchain principale sans l'accord ni l'aide de ses partenaires ou de l'opérateur. Elle repose sur des transactions signées à l'avance, qu'il diffuse lui-même. Elle sert de recours quand l'autre partie disparaît ou refuse de coopérer.

Sur Lightning, il s'agit de la fermeture forcée : Alice publie sa dernière transaction d'engagement, puis attend le délai fixé par le canal avant de dépenser sa part, souvent de l'ordre d'une journée ou davantage. Sur Ark, elle diffuse une à une, de la racine à la feuille, les transactions qui mènent à son VTXO, chacune devant être confirmée avant la suivante, puis réclame les fonds après un verrou temporel relatif. Ces transactions doivent toutes être confirmées avant l'expiration du VTXO, et un VTXO reçu hors round reste exposé à une collusion entre l'expéditeur et le serveur. Sur Spark et les statechains, l'utilisateur diffuse de même des transactions à verrou temporel.

Ce recours a un coût : il faut payer les frais on-chain de chaque transaction publiée, ce qui peut dépasser la valeur d'un petit montant. Spark déconseille ainsi, en décembre 2026, de sortir une feuille d'environ 16 000 sats ou moins.

Certaines surcouches n'offrent aucune sortie de ce genre. Sur une sidechain fédérée comme Liquid, les bitcoins sont détenus par la fédération, et le retour vers la blockchain principale passe par elle.

*En anglais, on parle d'« unilateral exit », et parfois d'« emergency exit ».*
