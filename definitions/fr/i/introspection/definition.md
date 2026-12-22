Capacité d'un script à examiner des éléments de la transaction qui dépense les fonds qu'il protège, comme ses sorties ou ses montants, afin de poser des conditions sur eux. La plupart des propositions de covenants reposent sur elle.

Script dispose déjà d'un accès très limité à la transaction. `OP_CHECKSIG` vérifie une signature qui porte sur des données de la transaction, désignées par le *sighash flag*, mais le script n'en reçoit que le résultat : valide ou non. `OP_CHECKLOCKTIMEVERIFY` compare une valeur au champ `nLockTime`, et `OP_CHECKSEQUENCEVERIFY` au champ `nSequence` de l'entrée. Aucun de ces opcodes ne permet d'exiger qu'une sortie paie telle adresse.

Les propositions diffèrent par ce qu'elles donneraient à voir. `OP_CHECKTEMPLATEVERIFY` compare un haché de la transaction à une valeur fixée d'avance, `OP_TEMPLATEHASH` pousse un tel haché sur la pile et `OP_TXHASH` laisse le script choisir les champs hachés. `OP_CHECKCONTRACTVERIFY` contrôle le script, les données et le montant d'une sortie. `OP_CHECKSIGFROMSTACK` ne lit rien à lui seul, mais, combiné avec `OP_CHECKSIG` et `OP_CAT`, il permettrait de reconstituer sur la pile les données signées, puis d'en contraindre le contenu.

Prenons un coffre : Alice veut que ses fonds ne puissent partir que vers une sortie imposant un délai. Sans introspection, elle peut par exemple signer d'avance la transaction voulue puis détruire la clé. Avec elle, le script vérifie lui-même la destination.

Plus l'accès est libre, plus les contrats possibles sont variés, et plus leurs effets sont difficiles à évaluer. En décembre 2026, aucune de ces propositions n'est activée sur Bitcoin.

*En anglais, on parle de « transaction introspection ».*
