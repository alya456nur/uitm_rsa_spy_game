"""
missions.py
Structured Spy Campaign Levels & Game Logic for UiTM RSA Operation

Defines 4 progressive levels (Levels 1 to 4), including:
- Level 1: Field Training (Single 4-letter block encryption)
- Level 2: Intercepted Transmission (Decrypting an incoming block using Private Key d)
- Level 3: Core Operation UiTM
- Level 4: Counter-Intelligence Extraction (Decrypting a multi-block emergency dispatch)
"""

from dataclasses import dataclass
from typing import List


@dataclass
class Mission:
    level: int
    code_name: str
    mission_type: str  # "ENCRYPT" or "DECRYPT"
    briefing: str
    plaintext: str
    hint: str
    base_points: int


def get_campaign_missions() -> List[Mission]:
    """
    Returns the ordered list of spy missions for the game.
    Level 3 implements the exact core mission specified in Lab 6 Task 1.
    """
    return [
        Mission(
            level=1,
            code_name="OPERATION SILENT CAMPUS",
            mission_type="ENCRYPT",
            briefing=(
                "Agent, welcome to UiTM FSKM Intelligence Division. Before transmitting "
                "classified intelligence, prove you can encode and encrypt a single 4-letter "
                "callsign using your partner's public key (n = 1964556481, e = 456899)."
            ),
            plaintext="UITM",
            hint="Convert each letter to 2-digit ASCII: U=85, I=73, T=84, M=77 -> M = 85738477. Then compute C = M^e mod n.",
            base_points=150,
        ),
        Mission(
            level=2,
            code_name="OPERATION MIDNIGHT INTERCEPT",
            mission_type="DECRYPT",
            briefing=(
                "Your partner intercepted an enemy courier near Dewan Agung Tuanku Canselor (DATC) "
                "and forwarded an encrypted 4-letter coordinate block. Use the private key d to decrypt "
                "C back into an 8-digit ASCII number and decode the 4-letter location code."
            ),
            plaintext="FSKM",
            hint="Compute M = C^d mod n using private exponent d = 1250832567, then split the 8 digits into four 2-digit ASCII codes.",
            base_points=200,
        ),
        Mission(
            level=3,
            code_name="CORE MISSION: UNDERCOVER PROTOCOL",
            mission_type="ENCRYPT",
            briefing=(
                "CRITICAL DISPATCH (Lab 6 Core Mission): Enemy surveillance is sweeping the network! "
                "Remove all spaces from the secret message below, split it into 4-letter blocks, "
                "convert each block using ASCII codes, and encrypt every block with RSA."
            ),
            plaintext="I AM AN UNDERCOVER SPY AT UITM",
            hint="Removing spaces yields 'IAMANUNDERCOVERSPYATUITM' (24 letters = 6 blocks: IAMA, NUND, ERCO, VERS, PYAT, UITM).",
            base_points=400,
        ),
        Mission(
            level=4,
            code_name="OPERATION EXTRACTION POINT",
            mission_type="DECRYPT",
            briefing=(
                "FINAL LEVEL: Headquarters has transmitted your 3-block extraction order encrypted "
                "with your public key. Decrypt all three ciphertext blocks using private key d, "
                "decode the ASCII pairs, and enter the combined 12-letter extraction phrase."
            ),
            plaintext="SAFE AT GATE",
            hint="Decrypt each block C_i -> M_i = C_i^d mod n -> 4 letters, then join all 3 blocks without spaces (SAFEATGATE).",
            base_points=350,
        ),
    ]
