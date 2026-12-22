Règle d'activation d'un soft fork par laquelle les nœuds qui l'appliquent rejettent, pendant une période donnée, les blocs qui ne signalent pas leur soutien dans le champ `nVersion`. Dans le signaling ordinaire, un tel bloc reste valide et compte seulement comme une voix qui manque.

Le but est de garantir que le seuil de verrouillage sera atteint. Un mineur doit alors positionner le bit demandé, faute de quoi son bloc et ceux construits dessus sont refusés par ces nœuds. Si la majorité de la puissance de calcul ne suit pas, la blockchain peut se scinder. Quand cette règle force l'activation quel que soit le choix des mineurs, le déploiement est un UASF. BIP-0008 la prévoit en option avec `lockinontimeout`, lors de la dernière période avant l'échéance, et tolère les blocs muets tant que le seuil reste atteignable.

En 2017, BIP-0148 devait imposer le signal de SegWit (bit 1) à partir du 1er août, si le soft fork n'était pas verrouillé avant cette date. BIP-0091, verrouillé par un vote des mineurs sur le bit 4, a imposé ce même signal dès le 23 juillet, au bloc 477 120. SegWit a été activé le 24 août.

BIP-0110 prévoyait un signalement obligatoire du bit 4 à partir du bloc 961 632, avec un seuil de 55 %. Le 8 août 2026, les nœuds qui l'appliquaient ont rejeté un premier bloc sans ce bit, alors que 2,53 % des blocs de la période précédente avaient signalé. Leur chaîne a calé presque aussitôt, et le BIP est passé au statut *Closed* dans les jours suivants.

*En anglais, on parle de « mandatory signaling ».*
