Proposition d'Anthony Towns qui laisse chaque pair d'une connexion chiffrée BIP-0324 choisir ses propres identifiants d'un octet pour les messages qu'il envoie. Ce transport désigne en effet un type de message soit par un octet tiré d'une table fixe, soit par un octet nul suivi de son nom ASCII sur 12 octets. Or ajouter une entrée à la table demande une coordination globale, avec un risque de conflit.

Avec le nouveau message `set324alias`, Alice déclare à Bob que tel octet désigne désormais tel type de message. Déclarer une correspondance coûte 13 octets, puis chaque message ainsi abrégé en économise 12. Elle vaut pour le seul sens d'Alice vers Bob, qui déclare les siennes s'il le souhaite. Alice ne peut envoyer ce message qu'à un pair qui a annoncé, pendant la poignée de main, qu'il le prend en charge, avec le mécanisme de BIP-0434.

BIP-0333 est un brouillon (*Draft*) en décembre 2026. Il permet d'expérimenter de nouveaux messages sans réserver d'identifiant pour tout le réseau.
