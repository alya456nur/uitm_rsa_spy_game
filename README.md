# UiTM RSA Spy Operations — Lab 6: Public Key Cryptography

An interactive Python GUI espionage game built for **Universiti Teknologi MARA (UiTM) — Cryptography Algorithm (Lab 6: Public Key)**.

Players act as an undercover UiTM secret agent encrypting and decrypting classified messages in **4-letter blocks** using **2-digit ASCII numerical encoding** (`A = 65` to `Z = 90`) and **RSA modular exponentiation**.

---

## Project Files

| File | Description |
| :--- | :--- |
| `main.py` | Interactive `tkinter` GUI featuring a 4-level spy campaign, live scoring, shield integrity, streak bonuses, quick block calculator, and free-play RSA workbench. |
| `rsa_engine.py` | Core RSA cryptographic functions: fast Square-and-Multiply `modular_exponentiation()`, Extended Euclidean `mod_inverse()`, modulus factorization, 4-letter ASCII encoding/decoding, and block encryption/decryption. |
| `missions.py` | Campaign level definitions, including **Level 3 (Core Mission)** for `"I AM AN UNDERCOVER SPY AT UITM"`. |
| `README.md` | Setup instructions, cryptographic parameter breakdown, and gameplay guide. |

---

## Cryptographic Specifications (Lab 6)

* **Public Modulus ($n$):** `1964556481`
* **Prime Factors ($p 	imes q$):** $p = 34583$, $q = 56807$
* **Euler's Totient ($\phi(n)$):** $(34583 - 1)(56807 - 1) = 1964465092$
* **Public Exponent ($e$):** `456899`
* **Private Exponent ($d$):** `1250832567` (satisfies $e \cdot d \equiv 1 \pmod{\phi(n)}$)
* **Block Encoding Rule:**
  1. Remove all spaces (e.g., `"I AM AN UNDERCOVER SPY AT UITM"` $ightarrow$ `"IAMANUNDERCOVERSPYATUITM"`).
  2. Split into blocks of **4 uppercase letters** (24 characters = 6 blocks).
  3. Convert each letter to its 2-digit ASCII decimal value (`A=65` ... `Z=90`) to form an 8-digit integer $M < n$.
  4. Encrypt via $C = M^e mod n$ and decrypt via $M = C^d mod n$.

### Core Mission Reference Table (`"I AM AN UNDERCOVER SPY AT UITM"`)

| Block # | 4-Letter Block | ASCII Breakdown | Plaintext Integer ($M$) | Ciphertext ($C = M^e mod n$) |
| :---: | :---: | :---: | :---: | :---: |
| 1 | `IAMA` | `73 65 77 65` | `73657765` | `1316567424` |
| 2 | `NUND` | `78 85 78 68` | `78857868` | `311983899` |
| 3 | `ERCO` | `69 82 67 79` | `69826779` | `802144503` |
| 4 | `VERS` | `86 69 82 83` | `86698283` | `1017766943` |
| 5 | `PYAT` | `80 89 65 84` | `80896584` | `1337930427` |
| 6 | `UITM` | `85 73 84 77` | `85738477` | `939566765` |

---

## How to Run the Game

### Prerequisites
* **Python 3.8 or higher** (uses only Python's built-in standard libraries: `tkinter`, `math`, `dataclasses`, `typing` — **no `pip install` required**).

### Steps
1. Extract all files (`main.py`, `rsa_engine.py`, `missions.py`, `README.md`) into the same folder.
2. Open a terminal or command prompt inside that folder:
   ```bash
   cd uitm_rsa_spy_game
   ```
3. Run the application:
   * **Windows:**
     ```bash
     python main.py
     ```
   * **macOS / Linux:**
     ```bash
     python3 main.py
     ```

---

## How to Play

1. **Active Spy Missions (Tab 1):**
   * Complete **4 progressive levels** alternating between encrypting outgoing dispatches (using public key $e, n$) and decrypting enemy/HQ intercepts (using private key $d, n$).
   * Use the **Quick Block Calculator** on the right to test individual 4-letter blocks or ciphertext integers, or click **Auto-Compute Block Helper** to inspect the full modular arithmetic table.
   * Enter your final space-separated ciphertext blocks (for encryption missions) or decoded letters (for decryption missions) and click **TRANSMIT & VERIFY**.
2. **RSA Crypto Workbench (Tab 2):**
   * Encrypt or decrypt any custom message in 4-letter blocks with a full step-by-step modular exponentiation log.
3. **ASCII & Key Intel (Tab 3):**
   * View the complete mathematical derivation of $p, q, \phi(n), d$ and the `A–Z` ASCII reference chart.
