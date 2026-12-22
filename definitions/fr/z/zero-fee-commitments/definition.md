Type de canal Lightning, nommé `zero_fee_commitments` dans les BOLT, dont les transactions d'engagement ne fixent aucun frais de minage à l'avance. Les frais sont apportés au moment de la diffusion par une transaction enfant.

Dans les canaux précédents, les deux pairs doivent convenir d'un taux de frais et l'actualiser avec le message `update_fee`, alors que personne ne sait quand la transaction sera publiée. Un désaccord pendant une hausse des frais peut conduire à la fermeture forcée du canal. Ici, le taux vaut 0 et `update_fee` disparaît. La transaction d'engagement et les transactions HTLC passent en version 3, soumise aux règles TRUC. Les deux ancres habituelles sont remplacées par une seule sortie P2A, que n'importe qui peut dépenser.

Supposons qu'Alice ferme le canal sans l'accord de Bob. Elle diffuse sa transaction d'engagement avec un enfant qui dépense l'ancre et un UTXO de son portefeuille, au taux de frais du moment. Le réseau évalue les deux transactions en paquet. L'ancre reçoit la valeur des sorties trop petites pour être créées, dans la limite de 240 sats : au-delà, le surplus va aux frais.

Chaque nœud doit donc garder des bitcoins on-chain pour payer cet enfant, et la diffusion suppose des nœuds qui relaient ces formats, comme Bitcoin Core à partir de la version 29.0. La taille maximale des transactions TRUC limite aussi à 114 le nombre de HTLC que chaque pair accepte.

La spécification a été fusionnée le 4 mai 2026. LDK, depuis la version 0.2, et Eclair, depuis la version 0.14.0 et à titre expérimental, prennent ce type de canal en charge, désactivé par défaut en décembre 2026.

*En français, on parle d'engagements sans frais. Le sigle 0FC est aussi employé.*
