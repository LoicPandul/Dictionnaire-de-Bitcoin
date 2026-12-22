Valeur aléatoire de 32 octets que le destinataire d'un paiement Lightning place dans sa facture et que le payeur doit lui renvoyer. Elle prouve au destinataire que le HTLC reçu a été construit par quelqu'un qui connaît la facture.

BOLT-11 la transporte dans le champ `s`. Le payeur la recopie dans la couche de l'oignon réservée au dernier nœud (champ `payment_data`). Les nœuds intermédiaires, qui voient le hachage de paiement, ignorent ce secret.

Supposons qu'Alice paie Carol en passant par Bob, et que Bob soupçonne que Carol est la destinataire. Sans secret, il pourrait lui envoyer son propre HTLC d'un montant minuscule avec le même hachage : si Carol le gardait en attente d'autres fractions, comme dans un paiement multiparties, Bob saurait qu'elle attend ce paiement. Avec une facture sans montant, ce serait pire. Carol pourrait accepter la petite somme et révéler la préimage, que Bob utiliserait pour encaisser le HTLC d'Alice en entier. Avec le secret, Carol rejette le HTLC de Bob et lui renvoie la même erreur que pour un hachage inconnu.

Introduit dans les spécifications fin 2019, ce champ est obligatoire : depuis avril 2025, un payeur doit refuser une facture BOLT-11 qui en est dépourvue. Les paiements vers un chemin aveuglé, comme ceux de BOLT-12, s'en passent : des données chiffrées que le destinataire a placées dans le chemin (`path_id`) lui permettent de vérifier le contexte du paiement.

*En français, on parle de « secret de paiement ».*
