Sigle de *Graphics Processing Unit*. Processeur conçu pour les calculs graphiques, doté d'un grand nombre d'unités arithmétiques qui travaillent en parallèle, et qui a servi au minage de bitcoins avant l'arrivée des circuits spécialisés.

Miner consiste à hacher l'en-tête d'un bloc avec des valeurs différentes jusqu'à obtenir une empreinte assez basse. Chaque essai est indépendant des autres et ne diffère du précédent que par quelques données. Un GPU peut donc en calculer un grand nombre en même temps, bien plus qu'un processeur central (CPU), fait pour enchaîner des tâches variées.

Cette avance est vite perçue. En décembre 2009, sur le forum du projet, Satoshi Nakamoto propose un engagement d'honneur (*gentleman's agreement*) pour retarder le plus longtemps possible la course aux GPU, afin qu'un nouveau venu puisse miner avec son seul processeur. En mai 2010, Laszlo Hanyecz présente un prototype en OpenCL. Début septembre, un membre du forum, puddinpop, rapporte qu'un mineur nommé ArtForz utilise une douzaine de cartes 5770 avec son propre logiciel et affirme dépasser 1 GH/s, quand le réseau entier se situe autour de 5 à 6 GH/s. Le 18 septembre 2010, puddinpop publie le code de son mineur CUDA, puis m0mchil annonce poclbm, un mineur OpenCL, le 1er octobre.

Le GPU est vite dépassé. Les FPGA apparaissent en 2011, et les premiers ASIC livrés à des clients arrivent en janvier 2013. Ces circuits, dédiés à `SHA256`, rendent ensuite le minage de bitcoins sur carte graphique non rentable.

*En français, on parle de processeur graphique. L'expression courante « carte graphique » désigne la carte qui porte le GPU.*
