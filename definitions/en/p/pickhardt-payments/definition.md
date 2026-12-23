Pathfinding method on Lightning that chooses how to split a payment and through which channels to send it in order to maximize its chances of success. It comes from a paper published in July 2021 by René Pickhardt and Stefan Richter.

The payer knows the capacity of a public channel, but not how it is divided between the two peers. The method starts from the idea that all distributions are equally likely. In a channel of 1,000,000 sats, a payment of 100,000 sats then goes through with about a 90% chance, and a payment of 900,000 sats with about 10%. Along a route, the probabilities of the successive channels multiply: two channels at 90% give 81%.

For a multi-path payment (MPP), the authors show that the most probable split can be computed as a minimum-cost flow, a classic network optimization problem, where loading a channel further costs more and more. Alice sends her shards, observes which ones fail, narrows her estimates of the balances, then recomputes the distribution of the rest.

Adding fees to the objective complicates the problem: with the base fee, finding the cheapest payment is NP-hard, and the authors propose removing that fee.

Core Lightning applied the method in its `renepay` plugin in 2023, then in `askrene`, on which the `xpay` payment command relies; `renepay` has been deprecated since version 26.06. LDK draws on the method to score channels, although by default it assumes that liquidity is more often found toward one of the two ends, and it searches for routes with Dijkstra's algorithm, without flow computation.
