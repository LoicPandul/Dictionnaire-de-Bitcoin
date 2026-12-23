Set of issuances of the same asset of the Taproot Assets protocol, gathered under a common public key, the group key. It allows an issuer to create new units after the first issuance.

Each issuance receives its own asset ID, a hash that depends notably on the first input of the transaction that creates it. Two issuances therefore carry different identifiers, even under the same name. Without a group key, an asset is issued only once and its supply can no longer increase. With it, the first issuance serves as an anchor: the group key is built like a Taproot key, from a key of the issuer, and bound to the asset ID of that anchor. Every subsequent issuance must present a valid witness for this key, for example a signature.

Suppose Alice issues 1,000 units of a token, then 500 more a year later, under the same group key. The specification requires these 1,500 units to be treated as one and the same asset, fungible from one tranche to another. The same mechanism gathers unique assets into a collection, each item remaining distinct.

Whoever acquires a grouped asset must therefore reckon with the holder of the key, who can increase the supply. Past issuances remain verifiable thanks to the proofs that a universe distributes.
