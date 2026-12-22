Information qu'une facture Lightning BOLT-11 donne au payeur pour atteindre le destinataire à travers un canal non annoncé. Elle figure dans le champ `r`.

Le payeur calcule sa route à partir du graphe des canaux publics, où un canal privé n'apparaît pas. Supposons que Carol n'ait qu'un canal de ce type, avec Bob, son LSP. Sa facture indique la clé publique de Bob, le `short_channel_id` du canal, ainsi que les frais (part fixe et part proportionnelle) et le `cltv_expiry_delta` que Bob appliquera. Alice cherche une route jusqu'à Bob, puis y ajoute ce dernier saut. Une facture peut contenir plusieurs champs `r` pour proposer plusieurs accès, et chacun peut enchaîner plusieurs canaux. BOLT-11 impose au moins un indice à un destinataire sans aucun canal public.

La confidentialité en pâtit : quiconque lit la facture apprend la clé de Carol, son point d'entrée et l'existence du canal. Le `short_channel_id` réel désigne en outre la sortie de financement sur la blockchain. Un alias (`option_scid_alias`) le remplace par un identifiant sans rapport avec elle. Les canaux JIT utilisent eux aussi un indice de routage, avec un identifiant temporaire.

BOLT-12 recourt à une autre technique : sa facture donne des chemins aveuglés (`invoice_paths`), qui mènent au destinataire sans dévoiler les derniers canaux. Le bLIP-0039, à l'état de brouillon, propose d'en ajouter aux factures BOLT-11.

*En français, on parle d'« indice de routage ».*
