```markdown
# Shor's Algorithm

## How RSA works in a nutshell?

### Step 1
1. Pick two large prime numbers.
   - For example, let’s take 5 and 11:
     - Product of p and q: \( p \times q = 55 \)
     - Next, calculate \(\phi(n) = (p-1)(q-1)\):
       - \( \phi(55) = (5-1)(11-1) = 40 \)

### Step 2
Calculate the totient:
- \( \phi(n) = (p - 1)(q - 1) \)

### Step 3
1. Alice picks 2 additional numbers:
   - Integers e and d such that:
     - \( e \) is relatively prime to \( \phi(n) \)
     - \( d \cdot e \equiv 1 \mod \phi(n) \)

Example:
- \( p = 5, q = 11 \)
- \( \phi(55) = 40 \)
- Public key:
  - \( e = 7 \)
  - Private key:
  - \( d = 23 \)

### Step 4
Alice sends her public key to Bob:
- Public Key: \( (e, n) = (7, 55) \)

### Step 5
Bob:
- Sends \( m = 3 \) to Alice:
  - \( c = m^e \mod n \)

### Step 6: Decryption
- \( m = c^d \mod n \)
- Example:
  - \( c = 3^7 \mod 55 \)

### How Shor's algorithm actually works?
- Let org A be the Bob's public key.
- Eve's public key asks \( P = 2 \):
  
#### Series
1. \( 12, 49, 8, 7, 16, 3 \)
2. Modify input sequence:
   - \( 2(p - 1) \)
  
#### Mathematica Possibilities
- Imagine Eve is capturing Bob while encrypting:
  - \( 3, 8, 15, 16, 27 \)

- The time taken for \( B \) to send the messages can be calculated:
  - \( 1, 2, 3, 4, 5 \)

## Quantum Fourier Transform
### QFT Matrix
- Consider 8th roots of unity:
```
\[
\frac{1}{\sqrt{8}} 
\begin{bmatrix}
1 & 1 & 1 & 1 & 1 & 1 & 1 & 1 \\
1 & w & w^2 & w^3 & w^4 & w^5 & w^6 & w^7 \\
1 & w^2 & w^4 & w^6 & w^8 & w^{10} & w^{12} & w^{14} \\
1 & w^3 & w^6 & w^9 & w^{12} & w^{15} & w^{18} & w^{21} \\
\end{bmatrix}
\]
```

### Key Points:
- As we step up QFT, show how vectors can be traced out and some of them average output to mere zero quantum.

- The index as the cost of Shor's algorithm shows:
  - Exponential scaling at this side is important.
  - If classical limits Evar are restrictive, ensure they can be distinguished.

### Finding a sequence period
1. Power sequence:
   - \( 1, 7, 16, 24 \)

2. Total numbers:
   - Period = Total numbers mod numbers held
```
```