Facture BOLT-12 sans hachage de paiement ni montant, signée à l'avance par un destinataire souvent hors ligne et servie à sa place par un nœud toujours connecté. Elle sert aux paiements asynchrones (*async payments*).

Avec une *offer* ordinaire, le destinataire doit être en ligne pour répondre à la demande de facture, puis pour révéler la préimage. Supposons que Bob, dont le nœud tourne sur un téléphone, confie à un serveur une facture statique, et que les chemins aveuglés de son offre mènent à ce serveur. Quand Alice demande une facture, le serveur lui renvoie celle de Bob. Comme elle ne contient aucun hachage, Alice tire elle-même la préimage au hasard, comme dans un paiement *keysend*. Alice prévient ensuite Bob, par un message en oignon, qu'un paiement l'attend, et n'envoie le HTLC qu'après sa réponse. Si elle compte se déconnecter, elle confie d'abord le HTLC à son LSP, qui le retient, et son message demande à Bob de répondre à ce LSP : lorsque Bob se reconnecte, sa réponse libère le paiement, même si Alice est repartie hors ligne.

Ce fonctionnement a un coût : Alice connaît la préimage dès le départ, et elle n'obtient aucune preuve de paiement.

En décembre 2026, la facture statique n'est pas dans les BOLT fusionnés : elle relève d'une proposition ouverte depuis mars 2024 (PR 1149 du dépôt BOLT). LDK la met en œuvre depuis sa version 0.2, de décembre 2025, et annonçait alors être seul à savoir la payer. Les autres payeurs BOLT-12 sont censés pouvoir utiliser la même offre quand Bob est en ligne, puisqu'il leur répond avec une facture ordinaire.

*En anglais, on parle de « static invoice ».*
