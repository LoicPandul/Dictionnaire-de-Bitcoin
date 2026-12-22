Enchère permanente par laquelle les utilisateurs de Bitcoin se disputent la place limitée des blocs. Chacun propose des frais, et les mineurs retiennent d'abord les transactions qui paient le plus par unité de taille.

L'offre de place ne suit pas la demande. Le consensus plafonne le poids d'un bloc à 4 000 000 d'unités, et la difficulté s'ajuste pour qu'un bloc arrive toutes les 10 minutes en moyenne. Quand les transactions affluent, elles patientent dans les mempools et le prix de la place monte.

Imaginons qu'Alice et Bob diffusent chacun une transaction de 200 vB. Alice propose 2 sat/vB, soit 400 sats, et Bob 20 sat/vB, soit 4 000 sats. Si la place manque, un mineur retient celle de Bob. Alice peut attendre une accalmie ou relever ses frais avec RBF ou CPFP. Chaque transaction retenue paie ce que son émetteur a proposé, même si d'autres sont entrées dans le bloc pour moins cher.

Quand les blocs ne se remplissent pas, le taux peut descendre jusqu'au minimum de relais, un seuil de politique et non de consensus, fixé par défaut à 0,1 sat/vB depuis Bitcoin Core 29.1. À l'inverse, le bloc 840 000, le 20 avril 2024, jour du halving et du lancement du protocole Runes, rapporte environ 37,6 BTC de frais pour 3,125 BTC de subvention.

Selon le livre blanc, une fois l'émission terminée, les mineurs pourront être rémunérés par les seuls frais. La taille des blocs, qui règle la quantité de place à vendre, a aussi été l'objet de la blocksize war.
