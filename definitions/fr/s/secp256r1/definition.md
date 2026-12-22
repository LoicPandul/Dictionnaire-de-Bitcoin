Nom donné à une courbe elliptique définie par le standard NIST pour la cryptographie à clé publique. Elle utilise un corps premier de 256 bits et une équation de courbe elliptique $y^2 = x^3 + ax + b$ avec les constantes :

```text
a=-3
```

et 

```text
b=41058363725152142129326129780047268409114441015993725554835256314039467401291
```

La courbe `secp256r1` est largement utilisée dans de nombreux protocoles, mais elle n'est pas utilisée dans Bitcoin. En effet, Satoshi Nakamoto a opté pour la courbe `secp256k1`, qui était alors peu connue en 2009. Interrogé en janvier 2011, il a répondu n'avoir trouvé aucune recommandation sur le type de courbe et en avoir simplement pris une. Les paramètres de la courbe $k1$ sont nettement plus simples que ceux de la courbe $r1$, en particulier la constante $b$, ce qui laisse moins de place à une éventuelle *backdoor*.

*Cette courbe est parfois également nommée « P-256 ».*