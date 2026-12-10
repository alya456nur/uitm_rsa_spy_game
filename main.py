"""
main.py
UiTM RSA Cyber-Spy Interactive GUI Game

Built with Python's standard tkinter library (zero external dependencies required).
Features:
- Multi-level Spy Campaign (Levels 1 to 4)
- Live Scoring, Rank Progression, Agent Lives (Integrity Shield), and Streak Bonus
- Interactive Block-by-Block RSA Encryption & Decryption Workbench
- Built-in ASCII Reference Table (A=65 to Z=90) and Modular Exponentiation Calculator Sandbox
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict

from rsa_engine import (
    DEFAULT_N,
    DEFAULT_E,
    derive_rsa_keypair,
    sanitize_message,
    split_into_blocks,
    block_to_ascii_int,
    ascii_int_to_block,
    encrypt_block,
    decrypt_block,
    encrypt_message,
    modular_exponentiation,
)
from missions import get_campaign_missions, Mission


# Dark Cyber-Espionage Color Palette
BG_MAIN = "#0B111E"
BG_PANEL = "#131C2E"
BG_CARD = "#1A263E"
BG_INPUT = "#0E1626"
ACCENT_CYAN = "#38BDF8"
ACCENT_GREEN = "#22C55E"
ACCENT_AMBER = "#F59E0B"
ACCENT_RED = "#EF4444"
TEXT_PRIMARY = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
BORDER_COLOR = "#2A3B5C"


class RSASpyGameApp:
    """Main GUI Controller for the UiTM RSA Cryptography Spy Game."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("UiTM RSA Spy Operations | Lab 6: Public Key Cryptography")
        self.root.geometry("1120x760")
        self.root.minsize(980, 680)
        self.root.configure(bg=BG_MAIN)

        # Initialize RSA Key Parameters (n=1964556481, e=456899, derived d)
        self.keys = derive_rsa_keypair(DEFAULT_N, DEFAULT_E)

        # Game State Variables
        self.missions: List[Mission] = get_campaign_missions()
        self.current_level_idx: int = 0
        self.score: int = 0
        self.lives: int = 3
        self.streak: int = 0
        self.hint_used_in_level: bool = False
        self.current_block_records: List[Dict[str, object]] = []

        self._configure_styles()
        self._build_layout()
        self._load_mission(0)

    def _configure_styles(self) -> None:
        """Configures custom ttk styles for a sleek dark intelligence-terminal interface."""
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=BG_PANEL,
            foreground=TEXT_MUTED,
            padding=[16, 8],
            font=("Consolas", 10, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", BG_CARD)],
            foreground=[("selected", ACCENT_CYAN)],
        )

        style.configure(
            "Treeview",
            background=BG_INPUT,
            foreground=TEXT_PRIMARY,
            fieldbackground=BG_INPUT,
            rowheight=28,
            font=("Consolas", 10),
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=BG_CARD,
            foreground=ACCENT_CYAN,
            font=("Consolas", 10, "bold"),
            borderwidth=1,
        )

    def _build_layout(self) -> None:
        """Constructs the top status HUD, tabbed workspace, and footer."""
        # --- Top Header / Agent Status HUD ---
        hud_frame = tk.Frame(self.root, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        hud_frame.pack(fill=tk.X, padx=14, pady=(12, 8))

        title_box = tk.Frame(hud_frame, bg=BG_PANEL)
        title_box.pack(side=tk.LEFT, padx=14, pady=10)

        tk.Label(
            title_box,
            text="UiTM CYBER INTELLIGENCE // RSA FIELD TERMINAL",
            font=("Consolas", 13, "bold"),
            fg=ACCENT_CYAN,
            bg=BG_PANEL,
        ).pack(anchor="w")

        tk.Label(
            title_box,
            text=f"Public Key: n = {self.keys['n']}  |  e = {self.keys['e']}  |  Block Size = 4 Letters (ASCII)",
            font=("Consolas", 9),
            fg=TEXT_MUTED,
            bg=BG_PANEL,
        ).pack(anchor="w", pady=(2, 0))

        # Right-side Stats (Level, Rank, Lives, Score)
        stats_box = tk.Frame(hud_frame, bg=BG_PANEL)
        stats_box.pack(side=tk.RIGHT, padx=14, pady=10)

        self.lbl_level = tk.Label(stats_box, text="LEVEL 1/4", font=("Consolas", 11, "bold"), fg=TEXT_PRIMARY, bg=BG_PANEL)
        self.lbl_level.grid(row=0, column=0, padx=12)

        self.lbl_rank = tk.Label(stats_box, text="RANK: CADET", font=("Consolas", 11, "bold"), fg=ACCENT_AMBER, bg=BG_PANEL)
        self.lbl_rank.grid(row=0, column=1, padx=12)

        self.lbl_lives = tk.Label(stats_box, text="SHIELD: ♥ ♥ ♥", font=("Consolas", 11, "bold"), fg=ACCENT_RED, bg=BG_PANEL)
        self.lbl_lives.grid(row=0, column=2, padx=12)

        self.lbl_score = tk.Label(stats_box, text="SCORE: 0", font=("Consolas", 12, "bold"), fg=ACCENT_GREEN, bg=BG_PANEL)
        self.lbl_score.grid(row=0, column=3, padx=(12, 12))

        tk.Button(
            stats_box,
            text="RESTART GAME",
            command=self._restart_game,
            font=("Consolas", 9, "bold"),
            bg=BG_CARD,
            fg=ACCENT_RED,
            activebackground=ACCENT_RED,
            activeforeground=TEXT_PRIMARY,
            relief=tk.FLAT,
            padx=10,
            pady=4,
            cursor="hand2",
        ).grid(row=0, column=4, padx=(4, 4))

        # --- Main Tabbed Workspace ---
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 12))

        self.tab_mission = tk.Frame(self.notebook, bg=BG_MAIN)
        self.tab_sandbox = tk.Frame(self.notebook, bg=BG_MAIN)
        self.tab_reference = tk.Frame(self.notebook, bg=BG_MAIN)

        self.notebook.add(self.tab_mission, text="  [1] ACTIVE SPY MISSIONS  ")
        self.notebook.add(self.tab_sandbox, text="  [2] RSA CRYPTO WORKBENCH  ")
        self.notebook.add(self.tab_reference, text="  [3] ASCII & KEY INTEL  ")

        self._build_mission_tab()
        self._build_sandbox_tab()
        self._build_reference_tab()

    def _build_mission_tab(self) -> None:
        """Builds the interactive mission briefing, block breakdown table, and answer verification panel."""
        # Top Briefing Card
        brief_card = tk.Frame(self.tab_mission, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        brief_card.pack(fill=tk.X, pady=(10, 8))

        header_row = tk.Frame(brief_card, bg=BG_PANEL)
        header_row.pack(fill=tk.X, padx=14, pady=(10, 4))

        self.lbl_mission_title = tk.Label(
            header_row,
            text="MISSION 1",
            font=("Consolas", 12, "bold"),
            fg=ACCENT_CYAN,
            bg=BG_PANEL,
        )
        self.lbl_mission_title.pack(side=tk.LEFT)

        self.lbl_mission_badge = tk.Label(
            header_row,
            text="MODE: ENCRYPT",
            font=("Consolas", 10, "bold"),
            fg=BG_MAIN,
            bg=ACCENT_GREEN,
            padx=8,
            pady=2,
        )
        self.lbl_mission_badge.pack(side=tk.RIGHT)

        self.lbl_briefing = tk.Label(
            brief_card,
            text="",
            font=("Segoe UI", 10),
            fg=TEXT_PRIMARY,
            bg=BG_PANEL,
            justify=tk.LEFT,
            wraplength=1040,
        )
        self.lbl_briefing.pack(fill=tk.X, padx=14, pady=(2, 8))

        # Target Payload Banner
        payload_frame = tk.Frame(brief_card, bg=BG_CARD, padx=12, pady=8)
        payload_frame.pack(fill=tk.X, padx=14, pady=(0, 12))

        self.lbl_payload_label = tk.Label(
            payload_frame,
            text="TARGET MESSAGE:",
            font=("Consolas", 10, "bold"),
            fg=ACCENT_AMBER,
            bg=BG_CARD,
        )
        self.lbl_payload_label.pack(side=tk.LEFT)

        self.lbl_payload_value = tk.Label(
            payload_frame,
            text="",
            font=("Consolas", 11, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        )
        self.lbl_payload_value.pack(side=tk.LEFT, padx=(10, 0))

        # Middle Section: Block-by-Block Workspace Table + Helper Controls
        mid_frame = tk.Frame(self.tab_mission, bg=BG_MAIN)
        mid_frame.pack(fill=tk.BOTH, expand=True, pady=4)

        left_table_box = tk.Frame(mid_frame, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        left_table_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        table_header = tk.Frame(left_table_box, bg=BG_PANEL)
        table_header.pack(fill=tk.X, padx=12, pady=(8, 4))

        tk.Label(
            table_header,
            text="4-LETTER BLOCK TRANSMISSION MATRIX",
            font=("Consolas", 10, "bold"),
            fg=ACCENT_CYAN,
            bg=BG_PANEL,
        ).pack(side=tk.LEFT)

        tk.Button(
            table_header,
            text="Auto-Compute Block Helper",
            command=self._auto_fill_workbench_assist,
            font=("Consolas", 9, "bold"),
            bg=BG_CARD,
            fg=ACCENT_CYAN,
            activebackground=ACCENT_CYAN,
            activeforeground=BG_MAIN,
            relief=tk.FLAT,
            padx=10,
            pady=3,
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        columns = ("block_idx", "letters", "ascii_m", "cipher_c", "formula")
        self.tree = ttk.Treeview(left_table_box, columns=columns, show="headings", height=7)
        self.tree.heading("block_idx", text="Block #")
        self.tree.heading("letters", text="4-Letter Block")
        self.tree.heading("ascii_m", text="ASCII Integer (M)")
        self.tree.heading("cipher_c", text="Ciphertext (C)")
        self.tree.heading("formula", text="RSA Modular Operation")

        self.tree.column("block_idx", width=70, anchor="center")
        self.tree.column("letters", width=120, anchor="center")
        self.tree.column("ascii_m", width=140, anchor="center")
        self.tree.column("cipher_c", width=150, anchor="center")
        self.tree.column("formula", width=260, anchor="w")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 10))

        # Right Quick Step-by-Step Block Calculator inside Mission Tab
        calc_box = tk.Frame(mid_frame, bg=BG_PANEL, width=300, highlightbackground=BORDER_COLOR, highlightthickness=1)
        calc_box.pack(side=tk.RIGHT, fill=tk.Y)
        calc_box.pack_propagate(False)

        tk.Label(
            calc_box,
            text="QUICK BLOCK CALCULATOR",
            font=("Consolas", 10, "bold"),
            fg=ACCENT_AMBER,
            bg=BG_PANEL,
        ).pack(anchor="w", padx=12, pady=(10, 4))

        tk.Label(
            calc_box,
            text="Test a single 4-letter block or ciphertext integer:",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_PANEL,
            wraplength=270,
            justify=tk.LEFT,
        ).pack(anchor="w", padx=12, pady=(0, 8))

        self.quick_input_var = tk.StringVar()
        quick_entry = tk.Entry(
            calc_box,
            textvariable=self.quick_input_var,
            font=("Consolas", 11, "bold"),
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            insertbackground=ACCENT_CYAN,
            relief=tk.FLAT,
        )
        quick_entry.pack(fill=tk.X, padx=12, pady=(0, 8), ipady=5)

        btn_row = tk.Frame(calc_box, bg=BG_PANEL)
        btn_row.pack(fill=tk.X, padx=12, pady=(0, 8))

        tk.Button(
            btn_row,
            text="Encrypt 4-Char",
            command=self._quick_encrypt,
            font=("Consolas", 9, "bold"),
            bg=ACCENT_CYAN,
            fg=BG_MAIN,
            relief=tk.FLAT,
            padx=8,
            pady=4,
            cursor="hand2",
        ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))

        tk.Button(
            btn_row,
            text="Decrypt C",
            command=self._quick_decrypt,
            font=("Consolas", 9, "bold"),
            bg=ACCENT_AMBER,
            fg=BG_MAIN,
            relief=tk.FLAT,
            padx=8,
            pady=4,
            cursor="hand2",
        ).pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(4, 0))

        self.quick_result_text = tk.Text(
            calc_box,
            height=7,
            font=("Consolas", 9),
            bg=BG_INPUT,
            fg=ACCENT_GREEN,
            relief=tk.FLAT,
            wrap=tk.WORD,
            padx=8,
            pady=6,
        )
        self.quick_result_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))
        self.quick_result_text.insert("1.0", "Enter 4 letters (e.g. IAMA) or a ciphertext number C above.")
        self.quick_result_text.config(state=tk.DISABLED)

        # Bottom Submission & Feedback Card
        submit_card = tk.Frame(self.tab_mission, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        submit_card.pack(fill=tk.X, pady=(6, 0))

        self.lbl_input_prompt = tk.Label(
            submit_card,
            text="ENTER FINAL SUBMISSION:",
            font=("Consolas", 10, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_PANEL,
        )
        self.lbl_input_prompt.pack(anchor="w", padx=14, pady=(10, 4))

        entry_row = tk.Frame(submit_card, bg=BG_PANEL)
        entry_row.pack(fill=tk.X, padx=14, pady=(0, 8))

        self.answer_var = tk.StringVar()
        self.answer_entry = tk.Entry(
            entry_row,
            textvariable=self.answer_var,
            font=("Consolas", 11),
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            insertbackground=ACCENT_CYAN,
            relief=tk.FLAT,
        )
        self.answer_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6, padx=(0, 10))
        self.answer_entry.bind("<Return>", lambda _event: self._verify_submission())

        tk.Button(
            entry_row,
            text="REQUEST HINT (-40 PTS)",
            command=self._show_hint,
            font=("Consolas", 9, "bold"),
            bg=BG_CARD,
            fg=ACCENT_AMBER,
            relief=tk.FLAT,
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.btn_submit = tk.Button(
            entry_row,
            text="TRANSMIT & VERIFY",
            command=self._verify_submission,
            font=("Consolas", 10, "bold"),
            bg=ACCENT_GREEN,
            fg=BG_MAIN,
            relief=tk.FLAT,
            padx=16,
            pady=6,
            cursor="hand2",
        )
        self.btn_submit.pack(side=tk.RIGHT)

        self.lbl_feedback = tk.Label(
            submit_card,
            text="Status: Awaiting encrypted/decrypted transmission...",
            font=("Consolas", 10),
            fg=TEXT_MUTED,
            bg=BG_PANEL,
            wraplength=1040,
            justify=tk.LEFT,
        )
        self.lbl_feedback.pack(anchor="w", padx=14, pady=(0, 10))

    def _build_sandbox_tab(self) -> None:
        """Builds a free-play RSA Encryption/Decryption Workbench for custom messages."""
        container = tk.Frame(self.tab_sandbox, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        container.pack(fill=tk.BOTH, expand=True, pady=10)

        tk.Label(
            container,
            text="FREE-PLAY RSA CRYPTOGRAPHY WORKBENCH (4-LETTER BLOCKS)",
            font=("Consolas", 12, "bold"),
            fg=ACCENT_CYAN,
            bg=BG_PANEL,
        ).pack(anchor="w", padx=16, pady=(14, 4))

        tk.Label(
            container,
            text=(
                "Test any custom spy message or ciphertext blocks using the Lab 6 RSA system "
                f"(n = {self.keys['n']}, e = {self.keys['e']}, d = {self.keys['d']}). "
                "Spaces are stripped automatically and incomplete final blocks are padded with 'X'."
            ),
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_PANEL,
            wraplength=1040,
            justify=tk.LEFT,
        ).pack(anchor="w", padx=16, pady=(0, 12))

        io_frame = tk.Frame(container, bg=BG_PANEL)
        io_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 14))

        # Left: Plaintext Input
        left_pane = tk.Frame(io_frame, bg=BG_PANEL)
        left_pane.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        tk.Label(left_pane, text="PLAINTEXT MESSAGE (A-Z):", font=("Consolas", 10, "bold"), fg=TEXT_PRIMARY, bg=BG_PANEL).pack(anchor="w")
        self.sandbox_plain = tk.Text(left_pane, height=8, font=("Consolas", 11), bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=ACCENT_CYAN, relief=tk.FLAT, padx=10, pady=8)
        self.sandbox_plain.pack(fill=tk.BOTH, expand=True, pady=(4, 8))
        self.sandbox_plain.insert("1.0", "I AM AN UNDERCOVER SPY AT UITM")

        tk.Button(
            left_pane,
            text="ENCRYPT MESSAGE -> CIPHERTEXT BLOCKS",
            command=self._sandbox_encrypt,
            font=("Consolas", 10, "bold"),
            bg=ACCENT_CYAN,
            fg=BG_MAIN,
            relief=tk.FLAT,
            pady=7,
            cursor="hand2",
        ).pack(fill=tk.X)

        # Right: Ciphertext Blocks Input/Output
        right_pane = tk.Frame(io_frame, bg=BG_PANEL)
        right_pane.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))

        tk.Label(right_pane, text="CIPHERTEXT BLOCKS (SPACE OR COMMA SEPARATED):", font=("Consolas", 10, "bold"), fg=TEXT_PRIMARY, bg=BG_PANEL).pack(anchor="w")
        self.sandbox_cipher = tk.Text(right_pane, height=8, font=("Consolas", 11), bg=BG_INPUT, fg=ACCENT_GREEN, insertbackground=ACCENT_CYAN, relief=tk.FLAT, padx=10, pady=8)
        self.sandbox_cipher.pack(fill=tk.BOTH, expand=True, pady=(4, 8))

        tk.Button(
            right_pane,
            text="<- DECRYPT CIPHERTEXT BLOCKS TO MESSAGE",
            command=self._sandbox_decrypt,
            font=("Consolas", 10, "bold"),
            bg=ACCENT_AMBER,
            fg=BG_MAIN,
            relief=tk.FLAT,
            pady=7,
            cursor="hand2",
        ).pack(fill=tk.X)

        # Detailed Log Output
        tk.Label(container, text="STEP-BY-STEP MODULAR EXPONENTIATION LOG:", font=("Consolas", 10, "bold"), fg=ACCENT_CYAN, bg=BG_PANEL).pack(anchor="w", padx=16)
        self.sandbox_log = tk.Text(container, height=10, font=("Consolas", 9), bg=BG_INPUT, fg=TEXT_PRIMARY, relief=tk.FLAT, padx=10, pady=8)
        self.sandbox_log.pack(fill=tk.BOTH, expand=True, padx=16, pady=(4, 14))

    def _build_reference_tab(self) -> None:
        """Displays the RSA mathematical breakdown (p, q, phi, d) and A-Z ASCII lookup chart."""
        container = tk.Frame(self.tab_reference, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        container.pack(fill=tk.BOTH, expand=True, pady=10)

        tk.Label(
            container,
            text="RSA MATHEMATICAL KEY PARAMETERS & ASCII CODEBOOK",
            font=("Consolas", 12, "bold"),
            fg=ACCENT_CYAN,
            bg=BG_PANEL,
        ).pack(anchor="w", padx=16, pady=(14, 8))

        math_info = (
            f"1. Given Public Modulus (n)      : {self.keys['n']}\n"
            f"2. Prime Factorization (n = p*q) : p = {self.keys['p']}, q = {self.keys['q']}\n"
            f"3. Euler's Totient phi(n)        : (p - 1)(q - 1) = {self.keys['phi']}\n"
            f"4. Given Public Exponent (e)     : {self.keys['e']}\n"
            f"5. Derived Private Exponent (d)  : {self.keys['d']}   [Check: (e * d) mod phi(n) = {(self.keys['e'] * self.keys['d']) % self.keys['phi']}]\n"
            f"6. Encryption Formula            : C = M^e mod n\n"
            f"7. Decryption Formula            : M = C^d mod n"
        )
        tk.Label(
            container,
            text=math_info,
            font=("Consolas", 10),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
            justify=tk.LEFT,
            padx=14,
            pady=10,
        ).pack(fill=tk.X, padx=16, pady=(0, 14))

        tk.Label(
            container,
            text="STANDARD ASCII ALPHABET NUMERICAL ASSIGNMENT (A = 65 TO Z = 90):",
            font=("Consolas", 10, "bold"),
            fg=ACCENT_AMBER,
            bg=BG_PANEL,
        ).pack(anchor="w", padx=16, pady=(0, 6))

        ascii_grid = tk.Frame(container, bg=BG_CARD, padx=12, pady=12)
        ascii_grid.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 16))

        for idx in range(26):
            ch = chr(65 + idx)
            row = idx // 7
            col = idx % 7
            cell = tk.Label(
                ascii_grid,
                text=f" {ch} = {65 + idx} ",
                font=("Consolas", 11, "bold"),
                fg=ACCENT_GREEN if ch in "UITM" else TEXT_PRIMARY,
                bg=BG_INPUT,
                padx=10,
                pady=6,
            )
            cell.grid(row=row, column=col, padx=6, pady=6, sticky="ew")

    # -------------------------------------------------------------------------
    # Mission & Game Logic Methods
    # -------------------------------------------------------------------------
    def _load_mission(self, idx: int) -> None:
        """Loads mission `idx` into the active HUD and resets the block table."""
        self.current_level_idx = idx
        self.hint_used_in_level = False
        mission = self.missions[idx]

        self.lbl_level.config(text=f"LEVEL {mission.level}/{len(self.missions)}")
        self.lbl_mission_title.config(text=f"LEVEL {mission.level}: {mission.code_name}")
        self.lbl_briefing.config(text=mission.briefing)

        # Compute reference block records for this mission
        self.current_block_records = encrypt_message(mission.plaintext, self.keys["e"], self.keys["n"])

        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)

        if mission.mission_type == "ENCRYPT":
            self.lbl_mission_badge.config(text="MODE: ENCRYPT (PUBLIC KEY e)", bg=ACCENT_GREEN)
            self.lbl_payload_label.config(text="PLAINTEXT MESSAGE TO ENCRYPT:")
            self.lbl_payload_value.config(text=f'"{mission.plaintext}"')
            self.lbl_input_prompt.config(
                text="ENTER CIPHERTEXT INTEGER(S) C (separate multiple blocks with spaces or commas):"
            )

            cleaned = sanitize_message(mission.plaintext)
            blocks = split_into_blocks(cleaned, 4)
            for i, blk in enumerate(blocks, start=1):
                self.tree.insert("", tk.END, values=(f"Block {i}", blk, "?", "?", f"C_{i} = M_{i}^{self.keys['e']} mod n"))
        else:
            self.lbl_mission_badge.config(text="MODE: DECRYPT (PRIVATE KEY d)", bg=ACCENT_AMBER)
            cipher_str = " ".join(str(rec["c"]) for rec in self.current_block_records)
            self.lbl_payload_label.config(text="INTERCEPTED CIPHERTEXT C:")
            self.lbl_payload_value.config(text=cipher_str)
            self.lbl_input_prompt.config(
                text="ENTER DECODED SECRET LETTERS (spaces optional, e.g. FSKM or SAFEATGATE):"
            )

            for i, rec in enumerate(self.current_block_records, start=1):
                self.tree.insert(
                    "",
                    tk.END,
                    values=(f"Block {i}", "????", "?", str(rec["c"]), f"M_{i} = {rec['c']}^d mod n"),
                )

        self.answer_var.set("")
        self.lbl_feedback.config(
            text=f"Mission {mission.level} loaded. Use the Quick Block Calculator or Table Helper to compute values.",
            fg=TEXT_MUTED,
        )

    def _auto_fill_workbench_assist(self) -> None:
        """
        Populates the block matrix with intermediate ASCII integer M values (and C values
        for educational inspection) so students can verify each step of the RSA math.
        """
        mission = self.missions[self.current_level_idx]
        for item in self.tree.get_children():
            self.tree.delete(item)

        for i, rec in enumerate(self.current_block_records, start=1):
            if mission.mission_type == "ENCRYPT":
                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        f"Block {i}",
                        rec["block"],
                        rec["m"],
                        rec["c"],
                        f"{rec['m']}^{self.keys['e']} mod n = {rec['c']}",
                    ),
                )
            else:
                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        f"Block {i}",
                        rec["block"],
                        rec["m"],
                        rec["c"],
                        f"{rec['c']}^d mod n = {rec['m']} -> {rec['block']}",
                    ),
                )

        self.lbl_feedback.config(
            text="Block Matrix updated with full 4-letter ASCII encoding and modular exponentiation values!",
            fg=ACCENT_CYAN,
        )

    def _quick_encrypt(self) -> None:
        """Encrypts a 4-letter block entered in the Quick Block Calculator."""
        raw = self.quick_input_var.get().strip().upper()
        try:
            if len(raw) != 4 or not all("A" <= ch <= "Z" for ch in raw):
                raise ValueError("Enter exactly 4 letters (A-Z), e.g., IAMA.")
            m_val, c_val = encrypt_block(raw, self.keys["e"], self.keys["n"])
            ascii_breakdown = " ".join(f"{ch}:{ord(ch)}" for ch in raw)
            output = (
                f"Block : {raw}\n"
                f"ASCII : {ascii_breakdown}\n"
                f"M     = {m_val}\n"
                f"C     = M^e mod n\n"
                f"C     = {c_val}"
            )
            self._set_quick_result(output, ACCENT_GREEN)
        except Exception as exc:
            self._set_quick_result(f"Error: {exc}", ACCENT_RED)

    def _quick_decrypt(self) -> None:
        """Decrypts a ciphertext integer C entered in the Quick Block Calculator."""
        raw = self.quick_input_var.get().strip()
        try:
            c_val = int(raw)
            m_val, blk = decrypt_block(c_val, self.keys["d"], self.keys["n"])
            output = (
                f"Cipher C : {c_val}\n"
                f"M = C^d mod n\n"
                f"M        = {m_val}\n"
                f"Decoded  = '{blk}'"
            )
            self._set_quick_result(output, ACCENT_CYAN)
        except Exception as exc:
            self._set_quick_result(f"Error: {exc}", ACCENT_RED)

    def _set_quick_result(self, text: str, color: str) -> None:
        self.quick_result_text.config(state=tk.NORMAL, fg=color)
        self.quick_result_text.delete("1.0", tk.END)
        self.quick_result_text.insert("1.0", text)
        self.quick_result_text.config(state=tk.DISABLED)

    def _show_hint(self) -> None:
        """Displays the mission hint and deducts a small point penalty once per level."""
        mission = self.missions[self.current_level_idx]
        if not self.hint_used_in_level:
            self.score = max(0, self.score - 40)
            self.hint_used_in_level = True
            self._update_hud()
        self.lbl_feedback.config(text=f"INTEL HINT: {mission.hint}", fg=ACCENT_AMBER)

    def _verify_submission(self) -> None:
        """Validates the player's submitted ciphertext integers or decrypted plaintext."""
        mission = self.missions[self.current_level_idx]
        user_raw = self.answer_var.get().strip()
        if not user_raw:
            self.lbl_feedback.config(text="Warning: Transmission field cannot be empty.", fg=ACCENT_AMBER)
            return

        is_correct = False
        if mission.mission_type == "ENCRYPT":
            # Parse space- or comma-separated ciphertext integers
            tokens = [tok.strip() for tok in user_raw.replace(",", " ").split() if tok.strip()]
            expected_c = [str(rec["c"]) for rec in self.current_block_records]
            is_correct = tokens == expected_c
        else:
            # Normalize uppercase letters without spaces
            cleaned_user = "".join(ch for ch in user_raw.upper() if "A" <= ch <= "Z")
            cleaned_expected = sanitize_message(mission.plaintext)
            is_correct = cleaned_user == cleaned_expected

        if is_correct:
            self.streak += 1
            bonus = (self.streak - 1) * 50
            earned = mission.base_points + bonus
            self.score += earned
            self._update_hud()
            self._auto_fill_workbench_assist()

            if self.current_level_idx + 1 < len(self.missions):
                messagebox.showinfo(
                    "Mission Accomplished!",
                    f"Transmission Verified!\n\n+{earned} Points (Streak Bonus: +{bonus})\n"
                    f"Proceeding to Level {self.current_level_idx + 2}...",
                )
                self._load_mission(self.current_level_idx + 1)
            else:
                messagebox.showinfo(
                    "ALL MISSIONS COMPLETE!",
                    f"Congratulations, Chief Cyber Agent!\n\n"
                    f"You successfully protected UiTM communications using RSA Public Key Cryptography.\n"
                    f"Final Score: {self.score} pts",
                )
                self.lbl_feedback.config(
                    text=f"CAMPAIGN COMPLETE! Final Score: {self.score}. Replay or test custom messages in Tab [2].",
                    fg=ACCENT_GREEN,
                )
        else:
            self.streak = 0
            self.lives -= 1
            self._update_hud()

            if self.lives <= 0:
                messagebox.showerror(
                    "Compromised!",
                    "Enemy spies intercepted your faulty transmissions! Integrity Shield depleted.\n"
                    "Restarting campaign from Level 1...",
                )
                self.score = 0
                self.lives = 3
                self._update_hud()
                self._load_mission(0)
            else:
                self.lbl_feedback.config(
                    text=(
                        f"TRANSMISSION REJECTED! Incorrect RSA output. "
                        f"Integrity Shield reduced ({self.lives} remaining). Check block order and ASCII values."
                    ),
                    fg=ACCENT_RED,
                )

    def _update_hud(self) -> None:
        """Refreshes score, lives, and agent rank on the top HUD."""
        hearts = " ".join(["♥"] * self.lives + ["♡"] * (3 - self.lives))
        self.lbl_lives.config(text=f"SHIELD: {hearts}")
        self.lbl_score.config(text=f"SCORE: {self.score}")

        if self.score >= 900:
            rank = "MASTER CRYPTANALYST"
        elif self.score >= 500:
            rank = "SENIOR FIELD AGENT"
        elif self.score >= 150:
            rank = "OPERATIVE"
        else:
            rank = "CADET"
        self.lbl_rank.config(text=f"RANK: {rank}")

    def _restart_game(self) -> None:
        """Resets score, lives, streak, and returns the player to Level 1 after confirmation."""
        confirm = messagebox.askyesno(
            "Restart Campaign",
            "Are you sure you want to restart the game from Level 1?\nYour current score and streak will be reset to 0.",
        )
        if not confirm:
            return

        self.score = 0
        self.lives = 3
        self.streak = 0
        self.hint_used_in_level = False
        self.quick_input_var.set("")
        self._set_quick_result("Enter 4 letters (e.g. IAMA) or a ciphertext number C above.", ACCENT_GREEN)
        self._update_hud()
        self._load_mission(0)
        self.notebook.select(self.tab_mission)
        self.lbl_feedback.config(text="Game restarted! Back at Level 1 with full Integrity Shield.", fg=ACCENT_CYAN)

    # -------------------------------------------------------------------------
    # Free-Play Sandbox Tab Handlers
    # -------------------------------------------------------------------------
    def _sandbox_encrypt(self) -> None:
        raw_text = self.sandbox_plain.get("1.0", tk.END).strip()
        try:
            records = encrypt_message(raw_text, self.keys["e"], self.keys["n"])
            cipher_str = " ".join(str(r["c"]) for r in records)
            self.sandbox_cipher.delete("1.0", tk.END)
            self.sandbox_cipher.insert("1.0", cipher_str)

            lines = [f"Sanitized Text (4-char blocks): {''.join(str(r['block']) for r in records)}\n"]
            for idx, r in enumerate(records, start=1):
                lines.append(
                    f"Block {idx} ['{r['block']}'] -> ASCII M = {r['m']} -> "
                    f"C = {r['m']}^{self.keys['e']} mod {self.keys['n']} = {r['c']}"
                )
            self._write_sandbox_log("\n".join(lines))
        except Exception as exc:
            messagebox.showerror("Encryption Error", str(exc))

    def _sandbox_decrypt(self) -> None:
        raw_cipher = self.sandbox_cipher.get("1.0", tk.END).strip()
        try:
            tokens = [tok.strip() for tok in raw_cipher.replace(",", " ").split() if tok.strip()]
            if not tokens:
                raise ValueError("Please enter at least one ciphertext integer.")
            cipher_ints = [int(t) for t in tokens]

            lines = []
            blocks = []
            for idx, c_val in enumerate(cipher_ints, start=1):
                m_val, blk = decrypt_block(c_val, self.keys["d"], self.keys["n"])
                blocks.append(blk)
                lines.append(
                    f"Block {idx} [C = {c_val}] -> M = {c_val}^{self.keys['d']} mod {self.keys['n']} = {m_val} -> '{blk}'"
                )

            full_msg = "".join(blocks)
            self.sandbox_plain.delete("1.0", tk.END)
            self.sandbox_plain.insert("1.0", full_msg)
            lines.append(f"\nReconstructed Plaintext: {full_msg}")
            self._write_sandbox_log("\n".join(lines))
        except Exception as exc:
            messagebox.showerror("Decryption Error", str(exc))

    def _write_sandbox_log(self, text: str) -> None:
        self.sandbox_log.delete("1.0", tk.END)
        self.sandbox_log.insert("1.0", text)


def main() -> None:
    root = tk.Tk()
    app = RSASpyGameApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()