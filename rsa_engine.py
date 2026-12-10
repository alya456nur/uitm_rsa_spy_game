"""
rsa_engine.py
Core RSA Cryptography Module for Lab 6: Public Key Cryptography (UiTM)

This module implements:
1. Key parameter validation and private key derivation via modular inverse.
2. Text preprocessing (uppercase conversion, space removal, 4-letter block chunking,
   and 'X' padding if needed).
3. 4-letter block encoding and decoding using 2-digit ASCII numerical assignment
   (e.g., 'A' -> 65, 'Z' -> 90; 'IAMA' -> 73657765).
4. Fast modular exponentiation (Square-and-Multiply algorithm) for RSA encryption
   and decryption, alongside Python's built-in pow(base, exp, mod).
"""

import math
from typing import List, Tuple, Dict


# Lab 6 Given Public Key Parameters
DEFAULT_N = 1964556481
DEFAULT_E = 456899


def modular_exponentiation(base: int, exponent: int, modulus: int) -> int:
    """
    Computes (base ** exponent) % modulus using the Square-and-Multiply algorithm.

    This avoids computing astronomically large intermediate powers before taking
    the modulus, ensuring O(log exponent) time complexity.

    Args:
        base (int): The plaintext integer M or ciphertext integer C.
        exponent (int): The public exponent e (for encryption) or private exponent d (for decryption).
        modulus (int): The RSA modulus n = p * q.

    Returns:
        int: The result of (base ** exponent) mod modulus.
    """
    if modulus == 1:
        return 0

    result = 1
    base = base % modulus

    while exponent > 0:
        # If the current least significant bit of exponent is 1, multiply result by base
        if exponent % 2 == 1:
            result = (result * base) % modulus
        # Square the base and shift exponent right by 1 bit
        exponent = exponent >> 1
        base = (base * base) % modulus

    return result


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """
    Extended Euclidean Algorithm.
    Finds integers (g, x, y) such that a*x + b*y = g = gcd(a, b).
    """
    if a == 0:
        return b, 0, 1
    gcd_val, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd_val, x, y


def mod_inverse(e: int, phi: int) -> int:
    """
    Computes the modular multiplicative inverse d of e modulo phi(n),
    such that (e * d) % phi == 1.

    Args:
        e (int): Public exponent.
        phi (int): Euler's totient value (p - 1) * (q - 1).

    Returns:
        int: The private exponent d.

    Raises:
        ValueError: If e and phi are not coprime (gcd != 1).
    """
    gcd_val, x, _ = extended_gcd(e, phi)
    if gcd_val != 1:
        raise ValueError(f"Modular inverse does not exist because gcd({e}, {phi}) = {gcd_val} != 1.")
    return x % phi


def factor_modulus(n: int) -> Tuple[int, int]:
    """
    Factors a semi-prime RSA modulus n into its two prime factors (p, q)
    using trial division up to sqrt(n).

    Used by the partner/headquarters agent to derive the private key d
    from the lab's given modulus n = 1964556481.
    """
    limit = math.isqrt(n)
    for factor in range(2, limit + 1):
        if n % factor == 0:
            return factor, n // factor
    raise ValueError(f"Could not factor n={n} into two primes.")


def derive_rsa_keypair(n: int = DEFAULT_N, e: int = DEFAULT_E) -> Dict[str, int]:
    """
    Derives the complete RSA key components (p, q, phi, d) given n and e.

    For Lab 6:
        n = 1964556481 -> p = 34583, q = 56807
        phi(n) = (34583 - 1) * (56807 - 1) = 1964465092
        e = 456899 -> d = 1250832567

    Returns:
        dict: Dictionary containing n, e, p, q, phi, and d.
    """
    p, q = factor_modulus(n)
    phi = (p - 1) * (q - 1)
    d = mod_inverse(e, phi)
    return {
        "n": n,
        "e": e,
        "p": p,
        "q": q,
        "phi": phi,
        "d": d,
    }


def sanitize_message(raw_text: str, pad_char: str = "X") -> str:
    """
    Prepares an alphabetic spy message for 4-letter RSA block processing:
    1. Converts all letters to uppercase.
    2. Removes all spaces and non-alphabetic characters (per Lab 6 instructions:
       'remove the spaces before decode/encode the message').
    3. Pads the end with 'X' if the message length is not a multiple of 4.

    Example:
        "I AM AN UNDERCOVER SPY AT UITM" -> "IAMANUNDERCOVERSPYATUITM" (24 chars, 6 blocks)
    """
    cleaned = "".join(ch for ch in raw_text.upper() if "A" <= ch <= "Z")
    if not cleaned:
        raise ValueError("Message must contain at least one alphabetic character (A-Z).")

    remainder = len(cleaned) % 4
    if remainder != 0:
        cleaned += pad_char * (4 - remainder)
    return cleaned


def split_into_blocks(cleaned_text: str, block_size: int = 4) -> List[str]:
    """
    Splits a sanitized uppercase string into fixed-length blocks of 4 letters.
    """
    return [cleaned_text[i:i + block_size] for i in range(0, len(cleaned_text), block_size)]


def block_to_ascii_int(block: str) -> int:
    """
    Converts a 4-letter uppercase block into an 8-digit integer using standard
    2-digit ASCII codes ('A' = 65 through 'Z' = 90).

    Example:
        "IAMA" -> 'I'(73), 'A'(65), 'M'(77), 'A'(65) -> 73657765
    Since max 4-letter value is "ZZZZ" = 90909090 < n (1964556481),
    every 4-letter block satisfies 0 <= M < n without overflow.
    """
    if len(block) != 4 or not all("A" <= ch <= "Z" for ch in block):
        raise ValueError(f"Invalid 4-letter uppercase block: '{block}'")
    ascii_digits = "".join(f"{ord(ch):02d}" for ch in block)
    return int(ascii_digits)


def ascii_int_to_block(number: int) -> str:
    """
    Converts an 8-digit decrypted ASCII integer back into its 4-letter string.

    Example:
        73657765 -> "73", "65", "77", "65" -> "IAMA"
    """
    num_str = f"{number:08d}"
    if len(num_str) != 8:
        raise ValueError(f"Decrypted integer {number} does not form a valid 8-digit ASCII block.")

    chars = []
    for i in range(0, 8, 2):
        code = int(num_str[i:i + 2])
        if not (65 <= code <= 90):
            raise ValueError(f"ASCII code {code} is outside uppercase A-Z (65-90).")
        chars.append(chr(code))
    return "".join(chars)


def encrypt_block(block: str, e: int = DEFAULT_E, n: int = DEFAULT_N) -> Tuple[int, int]:
    """
    Encrypts a single 4-letter block using RSA public key (e, n):
        M = block_to_ascii_int(block)
        C = (M ** e) mod n

    Returns:
        Tuple[int, int]: (plaintext_integer_M, ciphertext_integer_C)
    """
    m_val = block_to_ascii_int(block)
    if m_val >= n:
        raise ValueError(f"Plaintext block integer {m_val} must be strictly less than n={n}.")
    c_val = modular_exponentiation(m_val, e, n)
    return m_val, c_val


def decrypt_block(cipher_int: int, d: int, n: int = DEFAULT_N) -> Tuple[int, str]:
    """
    Decrypts a single RSA ciphertext integer using private key (d, n):
        M = (C ** d) mod n
        block = ascii_int_to_block(M)

    Returns:
        Tuple[int, str]: (decrypted_integer_M, 4_letter_plaintext_block)
    """
    m_val = modular_exponentiation(cipher_int, d, n)
    block = ascii_int_to_block(m_val)
    return m_val, block


def encrypt_message(raw_text: str, e: int = DEFAULT_E, n: int = DEFAULT_N) -> List[Dict[str, object]]:
    """
    Full encryption pipeline for a multi-block spy message.

    Returns a list of step-by-step dictionaries for each 4-letter block:
        [{"block": "IAMA", "m": 73657765, "c": 1316567424}, ...]
    """
    cleaned = sanitize_message(raw_text)
    blocks = split_into_blocks(cleaned, 4)
    results = []
    for blk in blocks:
        m_val, c_val = encrypt_block(blk, e, n)
        results.append({
            "block": blk,
            "m": m_val,
            "c": c_val,
        })
    return results


def decrypt_ciphertext_blocks(cipher_list: List[int], d: int, n: int = DEFAULT_N) -> Tuple[str, List[Dict[str, object]]]:
    """
    Full decryption pipeline for a sequence of RSA ciphertext integers.

    Returns:
        Tuple[str, List[Dict]]: (reconstructed_message, step_by_step_block_records)
    """
    records = []
    decrypted_blocks = []
    for c_val in cipher_list:
        m_val, blk = decrypt_block(c_val, d, n)
        decrypted_blocks.append(blk)
        records.append({
            "c": c_val,
            "m": m_val,
            "block": blk,
        })
    return "".join(decrypted_blocks), records
