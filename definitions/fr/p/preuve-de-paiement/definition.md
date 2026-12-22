Donnée qui permet de démontrer à un tiers qu'un paiement a eu lieu. Sur Lightning, sa forme ordinaire est la préimage, présentée avec la facture signée qui contient son empreinte.

Supposons que Bob vende un article à Alice. Il tire au hasard une préimage, en calcule le *payment hash* par `SHA256` et signe une facture qui porte ce hachage, avec la clé de son nœud. Alice n'obtient la préimage que lorsque le paiement aboutit. Elle peut ensuite montrer la facture et ce secret : chacun vérifie la signature de Bob, puis que le hachage de la préimage est bien celui de la facture.

Cette paire établit qu'une facture donnée a été réglée, sans dire par qui. Les nœuds intermédiaires de la route apprennent eux aussi la préimage, et toute personne à qui elle est communiquée peut prétendre avoir payé. Avec un paiement spontané (*keysend*), l'expéditeur choisit lui-même la préimage et aucune facture n'est signée : cette preuve n'existe pas.

Avec BOLT-12, le payeur demande la facture à l'aide d'une clé, `invreq_payer_id`. Les *payer proofs*, ajoutées à la spécification le 27 juillet 2026 sous le préfixe `lnp`, réunissent la préimage, la signature du destinataire sur la facture et une signature faite avec cette clé. Elles lient ainsi le paiement à celui qui a demandé la facture. Celui-ci peut masquer des champs de la facture tout en laissant la signature du destinataire vérifiable, et un vérificateur peut exiger que la signature porte une note de son choix. Core Lightning propose une prise en charge expérimentale depuis sa version 26.06.

*En anglais, on parle de « proof of payment ».*
