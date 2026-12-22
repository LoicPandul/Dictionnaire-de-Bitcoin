Extension du protocole Lightning qui permet à l'expéditeur d'un paiement de savoir où un échec s'est produit, même quand le message d'erreur a été altéré en route, et combien de temps chaque saut a retenu le HTLC.

Sans elle, le nœud qui fait échouer un paiement renvoie une erreur authentifiée, que chaque intermédiaire chiffre à son tour en la relayant. L'expéditeur retire les couches une à une jusqu'à trouver l'auteur. Supposons qu'Alice paie Dave en passant par Bob et Carol. Si Dave refuse le paiement et que Carol modifie quelques octets de la réponse, Alice ne peut plus rien en tirer : elle ignore quel canal éviter au prochain essai. Elle n'apprend pas davantage quel nœud a fait attendre le paiement.

Des données d'attribution (`attribution_data`) accompagnent désormais ce message. Chaque saut y inscrit la durée pendant laquelle il a retenu le HTLC, par unités de 100 ms, et ajoute des codes d'authentification (HMAC) qui couvrent aussi ce qu'il a reçu de l'aval. Un nœud qui altère le contenu se trahit à la vérification. La faute n'est toutefois imputable qu'à une paire de nœuds voisins, car Alice ne peut pas savoir si c'est celui qui envoie ou celui qui reçoit qui a modifié le message. Quand un nœud ne gère pas l'option, l'attribution s'arrête à lui. Les mêmes données reviennent avec un paiement réussi, ce qui permet de noter les nœuds selon leur lenteur.

La fonctionnalité est entrée dans le BOLT-04 en novembre 2025 (`option_attribution_data`). En décembre 2026, Eclair et LDK la mettent en œuvre, mais on ne la trouve pas dans le code de LND ni de Core Lightning. Elle a aussi suscité un débat : des durées précises pourraient aider à deviner l'expéditeur ou le destinataire d'un paiement.

*En français, on parle d'« échecs attribuables ».*
