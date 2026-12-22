Ensemble d'émissions d'un même actif du protocole Taproot Assets, réunies sous une clé publique commune, la *group key*. Il permet à un émetteur de créer de nouvelles unités après la première émission.

Chaque émission reçoit son propre identifiant d'actif (*asset ID*), un hachage qui dépend notamment de la première entrée de la transaction qui la crée. Deux émissions portent donc des identifiants différents, même sous le même nom. Sans *group key*, un actif est émis une seule fois et son offre ne peut plus augmenter. Avec elle, la première émission sert d'ancre : la clé du groupe est construite comme une clé Taproot, à partir d'une clé de l'émetteur, et liée à l'*asset ID* de cette ancre. Toute émission suivante doit présenter un témoin valable pour cette clé, par exemple une signature.

Supposons qu'Alice émette 1 000 unités d'un jeton, puis 500 de plus un an après, sous la même *group key*. La spécification demande de considérer ces 1 500 unités comme un même actif, fongible d'une tranche à l'autre. Le même mécanisme rassemble des *unique assets* en une collection, chaque objet restant distinct.

L'acquéreur d'un actif groupé doit donc compter avec le détenteur de la clé, qui peut augmenter l'offre. Les émissions passées restent vérifiables grâce aux preuves qu'un *universe* distribue.

*En français, on parle de « groupe d'actifs ».*
