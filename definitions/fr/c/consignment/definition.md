Dans le cadre du protocole RGB, regroupe les données échangées entre les parties, soumises à la *client-side validation*. Il existe deux grandes catégories de *consignments* :
* `contract consignment` : fourni par l'*issuer* (émetteur du contrat), il comprend les informations d'initialisation telles que le *schema* et la *Genesis* (ainsi que, jusqu'en 2025, l'*Interface* et son implémentation).
* `transfer consignment` : fourni par la partie qui paie (*payer*). Il contient tout l'historique des transitions d'état, de la *Genesis* jusqu'à l'état final reçu par le bénéficiaire.

Ces *consignments* ne sont pas enregistrés publiquement dans la blockchain ; ils sont échangés directement entre les parties concernées sur le canal de communication de leur choix.