Attack that recovers a secret by observing the physical effects of its processing, such as the duration of a computation, power consumption, or electromagnetic radiation, without breaking the algorithm itself.

If a program performs one more operation when a bit of the key is 1, an attacker who measures its execution finely enough can reconstruct the key. Paul Kocher showed this in 1996 by timing private key operations, notably RSA and Diffie-Hellman. With Joshua Jaffe and Benjamin Jun, he then extended the method to power analysis.

Hardware wallets are exposed, since the attacker may have the device in hand. In 2015, Jochen Hoenicke placed a resistor on the USB cable of a Trezor and measured the current with a 62-euro oscilloscope while a public key was being computed. He thereby recovered 128 bits of a private key, as a demonstration. Firmware 1.3.3, released in April 2015, asks for the PIN before this computation and reduces information leakage during computations.

Against timing measurements, the main defense is constant-time code, which executes the same instructions and the same memory accesses whatever the secret value. The libsecp256k1 library, used by Bitcoin Core, applies it to signing and to public key computation. It also allows blinding: randomness supplied by the calling program (Bitcoin Core does supply it) scrambles the intermediate values of the multiplication by the generator point. Vigilance remains necessary, because a compiler can reintroduce a leak: libsecp256k1 version 0.3.1 fixed one, in April 2023, that had appeared with Clang 14.

*A covert channel is something else: a compromised device deliberately uses it to get a secret out, for example by choosing its nonces, which anti-exfil signing counters.*
