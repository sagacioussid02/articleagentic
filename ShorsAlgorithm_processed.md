```markdown
# Shor's Algorithm

## How RSA Works: A Quick Overview

### Step 1: 
- Pick two large prime numbers.
  - For example, let's take 5 and 11:
    - p = 5, q = 11
    - Product of p and q: N = p * q = 55
    
### Step 2: Calculate Totient
- Calculate φ(N):
  - φ(N) = (p - 1)(q - 1) = (5 - 1)(11 - 1) = 40

### Step 3: 
- Alice chooses 2 additional numbers:
  - d = gcd(e, φ(N))
  - e is public, e must be coprime to φ(N):
    - Randomly chosen e = 7
    - Check gcd(7, 40).

### Step 4: Send Public Key to Bob
- Public Key: (N, e) = (55, 7)

### Step 5: Encryption
- Bob wants to send message m to Alice:
  - m = 3
  - c = m^e mod N = (3^7 mod 55)

### Step 6: Decryption
- Alice computes:
  - m = c^d mod N
  - where d = [calculated]

## How Shor's Algorithm Actually Works

1. **Setting the Stage**
   - Alice sends 15 to Bob as public key.
   - Eve (a potential hacker) picks P = 2.
     - (print P)
   - 2^15 mod 5:
     - 15 mod 4 = 3
   - Sequence: {1, 2, 8, 3, 1, 3} 

### Possibility of Alice Secrets
- Shor's algorithm finds the periods:
  
## Quantum Fourier Transform

### QFT Matrix
- Consider 8th roots of unity:

```
|   1   1   1   1   1   1   1   1   |
| 1 ω   ω^2 ω^3 ω^4 ω^5 ω^6 ω^7   |
| 1 ω^2 ω^4 ω^6 ω^8 ω^10 ω^12 ω^14 |
| ... (further rows)               |
```

### Key Points:
- As we step into QFT, we note:
  - If cyclic groups exist that output all terms after a round trip, we obtain the periodic output.
  
- The bridge is the case of shuffling:
  - Each QFT transforms the period of a sequence into the roots.
- From periodicity, Alice's hidden prime can be extracted.
```