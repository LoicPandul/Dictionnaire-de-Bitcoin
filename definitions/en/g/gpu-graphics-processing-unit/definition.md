Acronym for *Graphics Processing Unit*. Processor designed for graphics computations, equipped with a large number of arithmetic units working in parallel, which was used for bitcoin mining before the arrival of specialized circuits.

Mining consists in hashing a block header with different values until a low enough hash is obtained. Each attempt is independent of the others and differs from the previous one by only a few pieces of data. A GPU can therefore compute a large number of them at the same time, far more than a central processing unit (CPU), which is made to carry out a sequence of varied tasks.

This advantage was quickly noticed. In December 2009, on the project's forum, Satoshi Nakamoto proposed a gentleman's agreement to postpone the GPU race for as long as possible, so that a newcomer could mine with just their processor. In May 2010, Laszlo Hanyecz presented an OpenCL prototype. In early September, a forum member, puddinpop, reported that a miner named ArtForz was using a dozen 5770 cards with their own software and claimed to exceed 1 GH/s, when the whole network was around 5 to 6 GH/s. On September 18, 2010, puddinpop published the code of their CUDA miner, then m0mchil announced poclbm, an OpenCL miner, on October 1.

The GPU was soon overtaken. FPGAs appeared in 2011, and the first ASICs delivered to customers arrived in January 2013. These circuits, dedicated to `SHA256`, then made mining bitcoin on graphics cards unprofitable.

*The common expression "graphics card" refers to the card that carries the GPU.*
