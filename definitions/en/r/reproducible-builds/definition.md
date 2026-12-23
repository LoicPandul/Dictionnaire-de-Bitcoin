Builds that, from the same source code, the same environment, and the same instructions, give anyone bit-for-bit identical files. They make it possible to verify that a distributed binary does correspond to the published code, without having to trust the machine that produced it.

Without this verification, a modified compiler or a compromised developer could slip into an executable code that is absent from the sources. For two builds to match, everything that varies from one machine to another must be pinned down, such as tool versions or the dates written into files.

Bitcoin Core integrated build instructions for the Gitian tool as early as 2011, then for Guix in 2019. The official binaries have been produced with Guix since version 22.0, in September 2021. Guix also makes it possible to audit and rebuild the build toolchain itself.

For each release, several people build the software on their own, compute the hashes of the resulting files, sign them with their PGP key, and publish them in the guix.sigs repository. Take an example. Alice and Bob obtain the same hash without having coordinated. If the file that Charlie downloads has a different one, Charlie knows not to run it.

Hardware wallet manufacturers, such as Coldcard and Passport, also document how to rebuild their firmware, the result of which must match the published file, apart from the signature. A match says nothing, however, about the quality of the code: a flaw present in the sources ends up in the binary.

*They are also called deterministic builds.*
