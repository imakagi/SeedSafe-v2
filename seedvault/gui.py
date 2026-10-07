"""
SeedSafe GUI
--------------
Modern, security-hardened CustomTkinter interface.
Features:
- Offline BIP-39 English wordlist auto-completion
- Smart copy/paste detection for 12 & 24 word seed phrases
- Dedicated 1-click Copy and Paste buttons
- Privacy masking (Show/Hide seed words and passwords)
- Branded SeedSafe header with custom vector logo
- Argon2id + AES-256-GCM authenticated vault orchestration
"""

import datetime
import os
import threading
import tkinter as tk
from tkinter import filedialog
from typing import List, Optional

import customtkinter as ctk
from PIL import Image

from . import crypto_engine
from . import file_format
from . import vault
from . import wordlist

# ---------------------------------------------------------------------------
# Design System & Palette (Modern Cyber Vault Dark Theme)
# ---------------------------------------------------------------------------
BG_DARK = "#0B0F19"          # Deep obsidian background
BG_PANEL = "#111827"         # Card background (slate-900)
BG_CARD = "#162032"          # Elevated inner card
BG_FIELD = "#1F2937"         # Input background (gray-800)
BG_FIELD_FOCUS = "#26354A"   # Focused input background
BORDER_MUTED = "#374151"     # Border subtle (gray-700)
BORDER_FOCUS = "#10B981"     # Emerald focus glow
BORDER_WARN = "#F59E0B"      # Amber warning border

ACCENT = "#10B981"           # Vibrant Emerald Green
ACCENT_HOVER = "#059669"
ACCENT_CYAN = "#06B6D4"      # Neon Cyan
ACCENT_CYAN_HOVER = "#0891B2"
ACCENT_MUTED = "#132E27"

TEXT_PRIMARY = "#F9FAFB"     # White / crisp text
TEXT_SECONDARY = "#9CA3AF"   # Muted slate
TEXT_SUBTLE = "#6B7280"      # Dimmed helper text
SUCCESS = "#10B981"
WARNING = "#F59E0B"
DANGER = "#EF4444"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

FONT_FAMILY = "Segoe UI" if os.name == "nt" else "Ubuntu Sans" if "Ubuntu" in os.uname().version else "Helvetica"
ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")


class SeedBox(ctk.CTkFrame):
    """
    A single word input box in the seed grid.
    Features:
    - Index pill (e.g. '01', '12')
    - Real-time BIP-39 validation indicator (✓ / ⚠️)
    - Auto-complete triggers on type, space, tab, return
    - Multi-word clipboard paste interception
    """

    def __init__(self, master, index: int, on_change=None, on_advance=None,
                 on_backspace_empty=None, on_paste_seed=None, on_focus=None, **kwargs):
        super().__init__(
            master, fg_color=BG_FIELD, corner_radius=8,
            border_width=1, border_color=BORDER_MUTED, **kwargs
        )
        self.index = index
        self.on_change = on_change
        self.on_advance = on_advance
        self.on_backspace_empty = on_backspace_empty
        self.on_paste_seed = on_paste_seed
        self.on_focus = on_focus

        self.grid_columnconfigure(1, weight=1)

        # Index label
        padded_idx = f"{index:02d}" if index < 10 else f"{index}"
        self.label = ctk.CTkLabel(
            self, text=padded_idx, width=28, text_color=TEXT_SUBTLE,
            font=(FONT_FAMILY, 11, "bold")
        )
        self.label.grid(row=0, column=0, padx=(8, 2), pady=6)

        # Word entry
        self.entry = ctk.CTkEntry(
            self, placeholder_text="word", fg_color="transparent",
            border_width=0, font=(FONT_FAMILY, 13), text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_SUBTLE
        )
        self.entry.grid(row=0, column=1, sticky="ew", padx=(0, 4), pady=6)

        # Status badge
        self.status_icon = ctk.CTkLabel(
            self, text="", width=18, font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_SUBTLE
        )
        self.status_icon.grid(row=0, column=2, padx=(0, 8), pady=6)

        # Event bindings
        self.entry.bind("<KeyRelease>", self._on_key_release)
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        self.entry.bind("<Tab>", self._on_tab_key)
        self.entry.bind("<space>", self._on_space_key)
        self.entry.bind("<Return>", self._on_return_key)
        self.entry.bind("<BackSpace>", self._on_backspace_key)

        # Intercept paste events
        self.entry.bind("<<Paste>>", self._on_paste_event)
        self.entry.bind("<Control-v>", self._on_paste_event)
        self.entry.bind("<Control-V>", self._on_paste_event)

    def get(self) -> str:
        return self.entry.get().strip().lower()

    def set(self, value: str):
        self.entry.delete(0, "end")
        if value:
            self.entry.insert(0, value.strip().lower())
        self.update_validation()

    def focus(self):
        self.entry.focus_set()

    def _on_focus_in(self, event):
        self.configure(border_color=BORDER_FOCUS, fg_color=BG_FIELD_FOCUS)
        if self.on_focus:
            self.on_focus(self.index, self.get())

    def _on_focus_out(self, event):
        self.configure(fg_color=BG_FIELD)
        self.update_validation()

    def _on_key_release(self, event):
        # Ignore navigation keys
        if event.keysym in ("Tab", "Return", "ISO_Left_Tab", "Shift_L", "Shift_R", "Control_L", "Control_R"):
            return
        self.update_validation()
        if self.on_change:
            self.on_change(self.index, self.get())

    def _on_tab_key(self, event):
        if self.on_advance:
            self.on_advance(self.index)
            return "break"
        return None

    def _on_space_key(self, event):
        # If space is pressed, accept suggestion and advance to next box
        if self.on_advance:
            self.on_advance(self.index)
            return "break"
        return None

    def _on_return_key(self, event):
        if self.on_advance:
            self.on_advance(self.index)
            return "break"
        return None

    def _on_backspace_key(self, event):
        if not self.get() and self.on_backspace_empty:
            self.on_backspace_empty(self.index)
            return "break"
        return None

    def _on_paste_event(self, event):
        if self.on_paste_seed:
            handled = self.on_paste_seed(self.index)
            if handled:
                return "break"
        return None

    def update_validation(self):
        val = self.get()
        if not val:
            self.configure(border_color=BORDER_MUTED)
            self.status_icon.configure(text="", text_color=TEXT_SUBTLE)
        elif wordlist.is_valid_bip39_word(val):
            self.configure(border_color=SUCCESS)
            self.status_icon.configure(text="✓", text_color=SUCCESS)
        else:
            if len(val) >= 4:
                self.configure(border_color=BORDER_WARN)
                self.status_icon.configure(text="•", text_color=BORDER_WARN)
            else:
                self.configure(border_color=BORDER_MUTED)
                self.status_icon.configure(text="", text_color=TEXT_SUBTLE)


class AutocompleteBar(ctk.CTkFrame):
    """
    Shows live BIP-39 autocomplete suggestions for the currently active SeedBox.
    Clicking a chip fills that word and advances focus to the next word.
    """

    def __init__(self, master, on_suggestion_clicked, **kwargs):
        super().__init__(master, fg_color="transparent", height=34, **kwargs)
        self.on_suggestion_clicked = on_suggestion_clicked
        self.chips: List[ctk.CTkButton] = []

        self.label = ctk.CTkLabel(
            self, text="Suggestions:", font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_SECONDARY
        )
        self.label.pack(side="left", padx=(4, 8))

        self.hint = ctk.CTkLabel(
            self, text="(Press Tab or Space to auto-complete)", font=(FONT_FAMILY, 10), text_color=TEXT_SUBTLE
        )
        self.hint.pack(side="right", padx=(8, 4))

        self.chips_container = ctk.CTkFrame(self, fg_color="transparent")
        self.chips_container.pack(side="left", fill="x", expand=True)

    def set_suggestions(self, suggestions: List[str]):
        for chip in self.chips:
            chip.destroy()
        self.chips = []

        if not suggestions:
            self.label.configure(text="Type to search BIP-39 words...")
            self.hint.pack_forget()
            return

        self.label.configure(text="Suggestions:")
        if not self.hint.winfo_ismapped():
            self.hint.pack(side="right", padx=(8, 4))

        for word in suggestions[:5]:
            btn = ctk.CTkButton(
                self.chips_container, text=word, height=24, width=64,
                fg_color=BG_FIELD, hover_color=ACCENT_HOVER,
                font=(FONT_FAMILY, 11), text_color=TEXT_PRIMARY,
                corner_radius=6, border_width=1, border_color=BORDER_MUTED,
                command=lambda w=word: self.on_suggestion_clicked(w)
            )
            btn.pack(side="left", padx=3)
            self.chips.append(btn)


class SeedGrid(ctk.CTkFrame):
    """
    Grid of SeedBox widgets with BIP-39 auto-complete, keyboard navigation,
    and bulk word loading.
    """

    def __init__(self, master, on_paste_phrase=None, on_words_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.boxes: List[SeedBox] = []
        self.seed_type = 12
        self.active_index = 1
        self.on_paste_phrase = on_paste_phrase
        self.on_words_changed = on_words_changed
        self.read_only = False
        self.is_masked = False
        self._stored_words: List[str] = []

        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="x", expand=True)

        self.autocomplete_bar = AutocompleteBar(self, self._on_suggestion_chip_clicked)
        self.autocomplete_bar.pack(fill="x", pady=(8, 0))

        self.build(12)

    def build(self, seed_type: int, read_only: bool = False):
        for b in self.boxes:
            b.destroy()
        self.boxes = []
        self.seed_type = seed_type
        self.read_only = read_only

        columns = 3 if seed_type == 12 else 4
        for i in range(seed_type):
            box = SeedBox(
                self.grid_frame,
                index=i + 1,
                on_change=self._on_box_change,
                on_advance=self._on_box_advance,
                on_backspace_empty=self._on_box_backspace,
                on_paste_seed=self._on_box_paste,
                on_focus=self._on_box_focus,
            )
            if read_only:
                box.entry.configure(state="readonly")
            row, col = divmod(i, columns)
            box.grid(row=row, column=col, padx=4, pady=4, sticky="ew")
            self.boxes.append(box)

        for c in range(columns):
            self.grid_frame.grid_columnconfigure(c, weight=1)

        if read_only:
            self.autocomplete_bar.pack_forget()
        else:
            if not self.autocomplete_bar.winfo_ismapped():
                self.autocomplete_bar.pack(fill="x", pady=(8, 0))

    def _on_box_focus(self, index: int, value: str):
        self.active_index = index
        self._update_autocomplete(value)

    def _on_box_change(self, index: int, value: str):
        self.active_index = index
        self._update_autocomplete(value)
        if self.on_words_changed:
            self.on_words_changed()

    def _on_box_advance(self, index: int):
        current_box = self.boxes[index - 1]
        val = current_box.get()
        suggs = wordlist.get_suggestions(val) if val else []

        # If typed prefix has suggestions, auto-complete to the top suggestion
        if suggs and not wordlist.is_valid_bip39_word(val):
            current_box.set(suggs[0])

        # Move to next box
        if index < len(self.boxes):
            next_box = self.boxes[index]
            next_box.focus()
        else:
            # Reached last box, trigger words changed
            if self.on_words_changed:
                self.on_words_changed()

    def _on_box_backspace(self, index: int):
        if index > 1:
            prev_box = self.boxes[index - 2]
            prev_box.focus()

    def _on_box_paste(self, index: int) -> bool:
        if self.on_paste_phrase:
            return self.on_paste_phrase(index)
        return False

    def _on_suggestion_chip_clicked(self, word: str):
        if 1 <= self.active_index <= len(self.boxes):
            active_box = self.boxes[self.active_index - 1]
            active_box.set(word)
            self._on_box_advance(self.active_index)

    def _update_autocomplete(self, prefix: str):
        if self.read_only:
            return
        if not prefix:
            self.autocomplete_bar.set_suggestions([])
            return
        suggs = wordlist.get_suggestions(prefix, max_count=5)
        self.autocomplete_bar.set_suggestions(suggs)

    def get_words(self) -> List[str]:
        if self.is_masked and self._stored_words:
            return list(self._stored_words)
        return [b.get() for b in self.boxes]

    def set_words(self, words: List[str]):
        self._stored_words = list(words)
        for b, w in zip(self.boxes, words):
            if self.read_only:
                b.entry.configure(state="normal")
            b.set(w)
            if self.read_only:
                b.entry.configure(state="readonly")
        if self.on_words_changed:
            self.on_words_changed()

    def clear(self):
        self._stored_words = []
        for b in self.boxes:
            if self.read_only:
                b.entry.configure(state="normal")
            b.set("")
            if self.read_only:
                b.entry.configure(state="readonly")
        self.autocomplete_bar.set_suggestions([])
        if self.on_words_changed:
            self.on_words_changed()

    def toggle_mask(self) -> bool:
        """Toggles privacy masking on read-only seed grid."""
        self.is_masked = not self.is_masked
        for b, w in zip(self.boxes, self._stored_words):
            b.entry.configure(state="normal")
            if self.is_masked:
                b.entry.delete(0, "end")
                b.entry.insert(0, "••••••••")
            else:
                b.set(w)
            b.entry.configure(state="readonly")
        return self.is_masked


class EncryptTab(ctk.CTkFrame):
    """
    Encrypt Seed Phrase Tab.
    Includes smart paste detection (12/24 words), 1-click copy, BIP-39 validation,
    password reveal toggle, and background Argon2id encryption.
    """

    def __init__(self, master, status_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.status_callback = status_callback
        self.seed_type_var = tk.StringVar(value="12")
        self.show_password = False

        # Top Control Card: Type selector + Copy / Paste Actions
        top_card = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=12, border_width=1, border_color=BORDER_MUTED)
        top_card.pack(fill="x", padx=4, pady=(0, 12))

        # Title + Seed count radios
        type_row = ctk.CTkFrame(top_card, fg_color="transparent")
        type_row.pack(fill="x", padx=14, pady=10)

        type_label = ctk.CTkLabel(
            type_row, text="Seed Phrase Length:", font=(FONT_FAMILY, 13, "bold"), text_color=TEXT_PRIMARY
        )
        type_label.pack(side="left", padx=(0, 14))

        self.radio_12 = ctk.CTkRadioButton(
            type_row, text="12 Words", variable=self.seed_type_var, value="12",
            command=self.on_type_change, fg_color=ACCENT, hover_color=ACCENT_HOVER,
            font=(FONT_FAMILY, 12, "bold")
        )
        self.radio_12.pack(side="left", padx=(0, 14))

        self.radio_24 = ctk.CTkRadioButton(
            type_row, text="24 Words", variable=self.seed_type_var, value="24",
            command=self.on_type_change, fg_color=ACCENT, hover_color=ACCENT_HOVER,
            font=(FONT_FAMILY, 12, "bold")
        )
        self.radio_24.pack(side="left", padx=(0, 14))

        # Action Buttons: Smart Paste, Copy, Clear
        self.clear_btn = ctk.CTkButton(
            type_row, text="🗑️ Clear", width=74, height=28,
            fg_color=BG_FIELD, hover_color=DANGER, text_color=TEXT_SECONDARY,
            font=(FONT_FAMILY, 11, "bold"), corner_radius=6, command=self.on_clear_clicked
        )
        self.clear_btn.pack(side="right", padx=(4, 0))

        self.copy_btn = ctk.CTkButton(
            type_row, text="📋 Copy", width=74, height=28,
            fg_color=BG_FIELD, hover_color=ACCENT_HOVER, text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY, 11, "bold"), corner_radius=6, command=self.on_copy_seed_clicked
        )
        self.copy_btn.pack(side="right", padx=(4, 0))

        self.paste_btn = ctk.CTkButton(
            type_row, text="📋 Paste Seed", width=105, height=28,
            fg_color=ACCENT_MUTED, hover_color=ACCENT_HOVER, text_color=SUCCESS,
            border_width=1, border_color=ACCENT,
            font=(FONT_FAMILY, 11, "bold"), corner_radius=6, command=self.on_paste_seed_clicked
        )
        self.paste_btn.pack(side="right", padx=(4, 0))

        # Seed Grid Container Card
        self.grid_container = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=12, border_width=1, border_color=BORDER_MUTED)
        self.grid_container.pack(fill="x", padx=4, pady=(0, 12))

        # Word count & validation indicator header inside grid card
        grid_header = ctk.CTkFrame(self.grid_container, fg_color="transparent")
        grid_header.pack(fill="x", padx=12, pady=(10, 4))

        self.grid_info_label = ctk.CTkLabel(
            grid_header, text="Enter your BIP-39 mnemonic seed words:",
            font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_SECONDARY
        )
        self.grid_info_label.pack(side="left")

        self.validation_badge = ctk.CTkLabel(
            grid_header, text="0/12 valid words", font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_SUBTLE
        )
        self.validation_badge.pack(side="right")

        self.seed_grid = SeedGrid(
            self.grid_container,
            on_paste_phrase=self._handle_box_paste,
            on_words_changed=self._update_word_counter
        )
        self.seed_grid.pack(fill="x", padx=10, pady=(0, 10))

        # Credentials Card (Password & Magic Number)
        cred_card = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=12, border_width=1, border_color=BORDER_MUTED)
        cred_card.pack(fill="x", padx=4, pady=(0, 12))

        cred_inner = ctk.CTkFrame(cred_card, fg_color="transparent")
        cred_inner.pack(fill="x", padx=12, pady=12)

        # Password Row
        pwd_label_row = ctk.CTkFrame(cred_inner, fg_color="transparent")
        pwd_label_row.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(
            pwd_label_row, text="Vault Master Password:", font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="left")

        pwd_input_frame = ctk.CTkFrame(cred_inner, fg_color="transparent")
        pwd_input_frame.pack(fill="x", pady=(0, 10))

        self.password_entry = ctk.CTkEntry(
            pwd_input_frame, placeholder_text="Enter strong vault password...", show="•",
            fg_color=BG_FIELD, border_width=1, border_color=BORDER_MUTED, height=38,
            font=(FONT_FAMILY, 13), text_color=TEXT_PRIMARY
        )
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.pwd_toggle_btn = ctk.CTkButton(
            pwd_input_frame, text="👁️", width=42, height=38,
            fg_color=BG_FIELD, hover_color=BG_FIELD_FOCUS, text_color=TEXT_SECONDARY,
            border_width=1, border_color=BORDER_MUTED, command=self.toggle_password_visibility
        )
        self.pwd_toggle_btn.pack(side="right")

        # Magic Number Row (2nd factor / pepper)
        magic_label_row = ctk.CTkFrame(cred_inner, fg_color="transparent")
        magic_label_row.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(
            magic_label_row, text="Magic Number (Pepper Secret Factor):",
            font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="left")
        ctk.CTkLabel(
            magic_label_row, text="(Required integer e.g. 7492)",
            font=(FONT_FAMILY, 11), text_color=TEXT_SUBTLE
        ).pack(side="left", padx=(6, 0))

        self.magic_entry = ctk.CTkEntry(
            cred_inner, placeholder_text="e.g. 83921 (any integer secret)",
            fg_color=BG_FIELD, border_width=1, border_color=BORDER_MUTED, height=38,
            font=(FONT_FAMILY, 13), text_color=TEXT_PRIMARY
        )
        self.magic_entry.pack(fill="x", pady=(0, 10))

        # Notes Row
        ctk.CTkLabel(
            cred_inner, text="Vault Notes / Metadata (Encrypted):",
            font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 4))

        self.notes_entry = ctk.CTkTextbox(
            cred_inner, fg_color=BG_FIELD, border_width=1, border_color=BORDER_MUTED,
            height=64, font=(FONT_FAMILY, 12), text_color=TEXT_PRIMARY
        )
        self.notes_entry.pack(fill="x")

        # Encrypt & Save Action Button
        self.encrypt_btn = ctk.CTkButton(
            self, text="🔒  Encrypt & Save Vault (.xxxx)", height=46,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            font=(FONT_FAMILY, 14, "bold"), text_color="#050B14",
            corner_radius=10, command=self.on_encrypt_clicked
        )
        self.encrypt_btn.pack(fill="x", padx=4, pady=(2, 6))

        self._update_word_counter()

    def toggle_password_visibility(self):
        self.show_password = not self.show_password
        if self.show_password:
            self.password_entry.configure(show="")
            self.pwd_toggle_btn.configure(text="🔒")
        else:
            self.password_entry.configure(show="•")
            self.pwd_toggle_btn.configure(text="👁️")

    def on_type_change(self):
        seed_type = int(self.seed_type_var.get())
        self.seed_grid.build(seed_type)
        self._update_word_counter()

    def _update_word_counter(self):
        words = self.seed_grid.get_words()
        total = int(self.seed_type_var.get())
        valid_count = sum(1 for w in words if wordlist.is_valid_bip39_word(w))
        if valid_count == total:
            self.validation_badge.configure(
                text=f"✓ All {total}/{total} BIP-39 words valid", text_color=SUCCESS
            )
        elif valid_count > 0:
            self.validation_badge.configure(
                text=f"{valid_count}/{total} valid words", text_color=TEXT_SECONDARY
            )
        else:
            self.validation_badge.configure(
                text=f"0/{total} words entered", text_color=TEXT_SUBTLE
            )

    def on_clear_clicked(self):
        self.seed_grid.clear()
        self.status_callback("Seed grid cleared.", "muted")
        self._update_word_counter()

    def on_copy_seed_clicked(self):
        words = [w for w in self.seed_grid.get_words() if w]
        if not words:
            self.status_callback("No seed words to copy.", "error")
            return
        phrase = " ".join(words)
        self.clipboard_clear()
        self.clipboard_append(phrase)
        self.update()
        count = len(words)
        self.status_callback(f"✓ Copied {count}-word seed phrase to clipboard!", "success")

    def on_paste_seed_clicked(self):
        """Reads system clipboard, detects 12 or 24 words, auto-fills grid."""
        try:
            clipboard_text = self.clipboard_get()
        except Exception:
            self.status_callback("Clipboard is empty or inaccessible.", "error")
            return

        handled = self._apply_pasted_text(clipboard_text)
        if not handled:
            count, tokens, _ = wordlist.parse_seed_phrase(clipboard_text)
            self.status_callback(
                f"Clipboard contains {count} words. Standard BIP-39 phrases must be 12 or 24 words.", "error"
            )

    def _handle_box_paste(self, box_index: int) -> bool:
        """Called when user presses Ctrl+V inside any SeedBox."""
        try:
            clipboard_text = self.clipboard_get()
        except Exception:
            return False

        return self._apply_pasted_text(clipboard_text, fallback_index=box_index)

    def _apply_pasted_text(self, text: str, fallback_index: Optional[int] = None) -> bool:
        count, tokens, desc = wordlist.parse_seed_phrase(text)

        # Exact 12 or 24 words: full seed phrase auto-detection!
        if count in (12, 24):
            self.seed_type_var.set(str(count))
            self.seed_grid.build(count)
            self.seed_grid.set_words(tokens)
            self._update_word_counter()

            valid, invalid_idxs, msg = wordlist.validate_phrase(tokens)
            if valid:
                self.status_callback(f"✓ Detected {count}-word seed phrase from clipboard! Auto-filled successfully.", "success")
            else:
                self.status_callback(f"Detected {count} words, but: {msg}", "warn")
            return True

        # Multi-word partial paste (e.g. 3-10 words)
        elif count > 1 and fallback_index is not None:
            current_words = self.seed_grid.get_words()
            start = fallback_index - 1
            for offset, word in enumerate(tokens):
                target_idx = start + offset
                if target_idx < len(current_words):
                    current_words[target_idx] = word
            self.seed_grid.set_words(current_words)
            self._update_word_counter()
            self.status_callback(f"Pasted {len(tokens)} words starting at box {fallback_index}.", "muted")
            return True

        return False

    def on_encrypt_clicked(self):
        self.encrypt_btn.configure(state="disabled", text="🔒 Deriving Keys & Encrypting...")
        self.status_callback("Deriving 256-bit key with Argon2id...", "muted")
        threading.Thread(target=self._encrypt_worker, daemon=True).start()

    def _encrypt_worker(self):
        try:
            seed_type = int(self.seed_type_var.get())
            words = self.seed_grid.get_words()
            password = self.password_entry.get()
            magic_number = self.magic_entry.get().strip()
            notes = self.notes_entry.get("1.0", "end").strip()

            file_bytes = vault.encrypt_seed(
                seed_type, words, password, magic_number, notes, check_bip39=True
            )

            self.after(0, self._prompt_save, file_bytes)
        except (vault.ValidationError, crypto_engine.CryptoError) as e:
            self.after(0, self._on_error, str(e))
        except Exception as e:
            self.after(0, self._on_error, f"Encryption error: {e}")

    def _prompt_save(self, file_bytes: bytes):
        self.encrypt_btn.configure(state="normal", text="🔒  Encrypt & Save Vault (.xxxx)")
        path = filedialog.asksaveasfilename(
            defaultextension=".xxxx",
            filetypes=[("SeedSafe Vault (*.xxxx)", "*.xxxx"), ("All Files", "*.*")],
            title="Save Encrypted SeedSafe Vault"
        )
        if not path:
            self.status_callback("Save cancelled.", "muted")
            return
        if not path.endswith(".xxxx"):
            path += ".xxxx"
        try:
            with open(path, "wb") as f:
                f.write(file_bytes)
            self.status_callback(f"✓ Vault successfully saved: {os.path.basename(path)}", "success")
        except OSError as e:
            self._on_error(f"Failed to write file: {e}")

    def _on_error(self, message: str):
        self.encrypt_btn.configure(state="normal", text="🔒  Encrypt & Save Vault (.xxxx)")
        self.status_callback(message, "error")


class DecryptTab(ctk.CTkFrame):
    """
    Decrypt Seed Phrase Tab.
    Includes file selection, password reveal toggle, privacy masking,
    and 1-click Copy Seed / Copy Notes buttons.
    """

    def __init__(self, master, status_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.status_callback = status_callback
        self.loaded_path = None
        self.loaded_bytes = None
        self.show_password = False
        self.decrypted_words = []
        self.decrypted_notes = ""

        # File Loader Card
        load_card = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=12, border_width=1, border_color=BORDER_MUTED)
        load_card.pack(fill="x", padx=4, pady=(0, 12))

        load_inner = ctk.CTkFrame(load_card, fg_color="transparent")
        load_inner.pack(fill="x", padx=14, pady=12)

        file_icon_label = ctk.CTkLabel(
            load_inner, text="📁", font=(FONT_FAMILY, 20)
        )
        file_icon_label.pack(side="left", padx=(0, 8))

        file_info_frame = ctk.CTkFrame(load_inner, fg_color="transparent")
        file_info_frame.pack(side="left", fill="x", expand=True)

        self.file_title = ctk.CTkLabel(
            file_info_frame, text="Select Encrypted Vault", font=(FONT_FAMILY, 13, "bold"),
            text_color=TEXT_PRIMARY, anchor="w"
        )
        self.file_title.pack(fill="x")

        self.file_subtitle = ctk.CTkLabel(
            file_info_frame, text="Supports .xxxx binary format", font=(FONT_FAMILY, 11),
            text_color=TEXT_SUBTLE, anchor="w"
        )
        self.file_subtitle.pack(fill="x")

        self.load_btn = ctk.CTkButton(
            load_inner, text="Browse .xxxx", width=120, height=34,
            fg_color=BG_FIELD, hover_color=ACCENT_HOVER, text_color=TEXT_PRIMARY,
            border_width=1, border_color=BORDER_MUTED, font=(FONT_FAMILY, 12, "bold"),
            command=self.on_load_clicked
        )
        self.load_btn.pack(side="right")

        # Credentials Card
        cred_card = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=12, border_width=1, border_color=BORDER_MUTED)
        cred_card.pack(fill="x", padx=4, pady=(0, 12))

        cred_inner = ctk.CTkFrame(cred_card, fg_color="transparent")
        cred_inner.pack(fill="x", padx=12, pady=12)

        # Password
        ctk.CTkLabel(
            cred_inner, text="Vault Master Password:", font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 4))

        pwd_row = ctk.CTkFrame(cred_inner, fg_color="transparent")
        pwd_row.pack(fill="x", pady=(0, 10))

        self.password_entry = ctk.CTkEntry(
            pwd_row, placeholder_text="Enter vault password...", show="•",
            fg_color=BG_FIELD, border_width=1, border_color=BORDER_MUTED, height=38,
            font=(FONT_FAMILY, 13), text_color=TEXT_PRIMARY
        )
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.pwd_toggle_btn = ctk.CTkButton(
            pwd_row, text="👁️", width=42, height=38,
            fg_color=BG_FIELD, hover_color=BG_FIELD_FOCUS, text_color=TEXT_SECONDARY,
            border_width=1, border_color=BORDER_MUTED, command=self.toggle_password_visibility
        )
        self.pwd_toggle_btn.pack(side="right")

        # Magic Number
        magic_label_row = ctk.CTkFrame(cred_inner, fg_color="transparent")
        magic_label_row.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(
            magic_label_row, text="Magic Number (Pepper Factor):",
            font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="left")

        self.magic_entry = ctk.CTkEntry(
            cred_inner, placeholder_text="Enter integer pepper used during encryption",
            fg_color=BG_FIELD, border_width=1, border_color=BORDER_MUTED, height=38,
            font=(FONT_FAMILY, 13), text_color=TEXT_PRIMARY
        )
        self.magic_entry.pack(fill="x", pady=(0, 4))

        # Decrypt Action Button
        self.decrypt_btn = ctk.CTkButton(
            self, text="🔓  Decrypt Vault", height=46,
            fg_color=ACCENT_CYAN, hover_color=ACCENT_CYAN_HOVER,
            font=(FONT_FAMILY, 14, "bold"), text_color="#050B14",
            corner_radius=10, command=self.on_decrypt_clicked
        )
        self.decrypt_btn.pack(fill="x", padx=4, pady=(0, 14))

        # Decrypted Result Card (Revealed after success)
        self.result_container = ctk.CTkFrame(
            self, fg_color=BG_PANEL, corner_radius=12, border_width=1, border_color=SUCCESS
        )

        res_header = ctk.CTkFrame(self.result_container, fg_color="transparent")
        res_header.pack(fill="x", padx=14, pady=(12, 6))

        self.res_title = ctk.CTkLabel(
            res_header, text="✓ Decrypted Seed Words", font=(FONT_FAMILY, 14, "bold"), text_color=SUCCESS
        )
        self.res_title.pack(side="left")

        # Action buttons on result: Copy Seed, Mask/Unmask
        self.mask_btn = ctk.CTkButton(
            res_header, text="👁️ Mask", width=74, height=28,
            fg_color=BG_FIELD, hover_color=ACCENT_HOVER, text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY, 11, "bold"), corner_radius=6, command=self.on_toggle_mask_clicked
        )
        self.mask_btn.pack(side="right", padx=(4, 0))

        self.copy_result_btn = ctk.CTkButton(
            res_header, text="📋 Copy Seed", width=95, height=28,
            fg_color=ACCENT_MUTED, hover_color=ACCENT_HOVER, text_color=SUCCESS,
            border_width=1, border_color=ACCENT,
            font=(FONT_FAMILY, 11, "bold"), corner_radius=6, command=self.on_copy_result_clicked
        )
        self.copy_result_btn.pack(side="right", padx=(4, 0))

        # Decrypted Grid
        self.seed_grid = SeedGrid(self.result_container)
        self.seed_grid.pack(fill="x", padx=10, pady=(0, 10))

        # Notes Card Area
        self.notes_frame = ctk.CTkFrame(self.result_container, fg_color="transparent")
        self.notes_frame.pack(fill="x", padx=14, pady=(4, 12))

        notes_header = ctk.CTkFrame(self.notes_frame, fg_color="transparent")
        notes_header.pack(fill="x", pady=(0, 4))

        ctk.CTkLabel(
            notes_header, text="Decrypted Notes:", font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_SECONDARY
        ).pack(side="left")

        self.copy_notes_btn = ctk.CTkButton(
            notes_header, text="📋 Copy Notes", width=85, height=24,
            fg_color=BG_FIELD, hover_color=ACCENT_HOVER, text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY, 10, "bold"), corner_radius=6, command=self.on_copy_notes_clicked
        )
        self.copy_notes_btn.pack(side="right")

        self.notes_display = ctk.CTkTextbox(
            self.notes_frame, fg_color=BG_FIELD, border_width=1, border_color=BORDER_MUTED,
            height=60, font=(FONT_FAMILY, 12), text_color=TEXT_PRIMARY
        )
        self.notes_display.pack(fill="x")

        # Metadata footer (timestamp, seed type)
        self.meta_label = ctk.CTkLabel(
            self.result_container, text="", font=(FONT_FAMILY, 10), text_color=TEXT_SUBTLE
        )
        self.meta_label.pack(anchor="w", padx=14, pady=(0, 10))

    def toggle_password_visibility(self):
        self.show_password = not self.show_password
        if self.show_password:
            self.password_entry.configure(show="")
            self.pwd_toggle_btn.configure(text="🔒")
        else:
            self.password_entry.configure(show="•")
            self.pwd_toggle_btn.configure(text="👁️")

    def on_load_clicked(self):
        path = filedialog.askopenfilename(
            filetypes=[("SeedSafe Vault (*.xxxx)", "*.xxxx"), ("All Files", "*.*")],
            title="Load Encrypted SeedSafe Vault"
        )
        if not path:
            return
        try:
            with open(path, "rb") as f:
                self.loaded_bytes = f.read()
            self.loaded_path = path
            self.file_title.configure(text=os.path.basename(path), text_color=SUCCESS)
            size_kb = len(self.loaded_bytes) / 1024
            self.file_subtitle.configure(text=f"Loaded successfully ({size_kb:.1f} KB)")
            self.status_callback("Vault loaded. Enter password & magic number.", "muted")
        except OSError as e:
            self.status_callback(f"Failed to read file: {e}", "error")

    def on_decrypt_clicked(self):
        if not self.loaded_bytes:
            self.status_callback("Please select a .xxxx file first.", "error")
            return
        self.decrypt_btn.configure(state="disabled", text="🔓 Authenticating & Decrypting...")
        self.status_callback("Deriving key and verifying AES-GCM tag...", "muted")
        threading.Thread(target=self._decrypt_worker, daemon=True).start()

    def _decrypt_worker(self):
        try:
            password = self.password_entry.get()
            magic_number = self.magic_entry.get().strip()
            payload = vault.decrypt_seed(self.loaded_bytes, password, magic_number)
            self.after(0, self._display_result, payload)
        except (vault.ValidationError, crypto_engine.CryptoError, file_format.FileFormatError) as e:
            self.after(0, self._on_error, str(e))
        except Exception as e:
            self.after(0, self._on_error, f"Decryption failure: {e}")

    def _display_result(self, payload: dict):
        self.decrypt_btn.configure(state="normal", text="🔓  Decrypt Vault")
        seed_type = payload.get("seed_type", 12)
        self.decrypted_words = payload.get("words", [])
        self.decrypted_notes = payload.get("notes", "")
        ts = payload.get("timestamp")

        self.seed_grid.build(seed_type, read_only=True)
        self.seed_grid.set_words(self.decrypted_words)

        self.notes_display.configure(state="normal")
        self.notes_display.delete("1.0", "end")
        self.notes_display.insert("1.0", self.decrypted_notes or "No notes stored.")
        self.notes_display.configure(state="disabled")

        if ts:
            dt = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
            self.meta_label.configure(text=f"Vault Format v{file_format.CURRENT_VERSION} • Encrypted on: {dt} • {seed_type} Words")
        else:
            self.meta_label.configure(text=f"Vault Format v{file_format.CURRENT_VERSION} • {seed_type} Words")

        self.result_container.pack(fill="x", padx=4, pady=(0, 16))
        self.status_callback("✓ Vault authenticated and decrypted successfully!", "success")

    def on_copy_result_clicked(self):
        if not self.decrypted_words:
            return
        phrase = " ".join(self.decrypted_words)
        self.clipboard_clear()
        self.clipboard_append(phrase)
        self.update()
        self.status_callback(f"✓ Copied {len(self.decrypted_words)}-word decrypted seed phrase to clipboard!", "success")

    def on_copy_notes_clicked(self):
        if not self.decrypted_notes:
            self.status_callback("No notes to copy.", "muted")
            return
        self.clipboard_clear()
        self.clipboard_append(self.decrypted_notes)
        self.update()
        self.status_callback("✓ Copied vault notes to clipboard!", "success")

    def on_toggle_mask_clicked(self):
        is_masked = self.seed_grid.toggle_mask()
        if is_masked:
            self.mask_btn.configure(text="👁️ Reveal")
            self.status_callback("Seed words hidden for privacy.", "muted")
        else:
            self.mask_btn.configure(text="👁️ Mask")
            self.status_callback("Seed words visible.", "muted")

    def _on_error(self, message: str):
        self.decrypt_btn.configure(state="normal", text="🔓  Decrypt Vault")
        self.result_container.pack_forget()
        self.status_callback(message, "error")


class SeedSafeApp(ctk.CTk):
    """
    Main Application Window for SeedSafe.
    """

    def __init__(self):
        super().__init__()
        self.title("SeedSafe — BIP-39 Cryptographic Vault")
        self.geometry("640x880")
        self.minsize(560, 720)
        self.configure(fg_color=BG_DARK)

        # Set Window Icon
        self._set_app_icon()

        # Main Header with Brand Logo
        self._build_header()

        # Scrollable Body Container (Guarantees responsive UI on any display resolution)
        self.scroll_body = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0
        )
        self.scroll_body.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        # Tab Navigation
        self.tabview = ctk.CTkTabview(
            self.scroll_body,
            fg_color=BG_PANEL,
            segmented_button_fg_color=BG_CARD,
            segmented_button_selected_color=ACCENT,
            segmented_button_selected_hover_color=ACCENT_HOVER,
            corner_radius=12
        )
        self.tabview.pack(fill="both", expand=True)

        self.tabview.add("  🔒  Encrypt Vault  ")
        self.tabview.add("  🔓  Decrypt Vault  ")

        self.encrypt_tab = EncryptTab(self.tabview.tab("  🔒  Encrypt Vault  "), self.set_status)
        self.encrypt_tab.pack(fill="both", expand=True, padx=6, pady=6)

        self.decrypt_tab = DecryptTab(self.tabview.tab("  🔓  Decrypt Vault  "), self.set_status)
        self.decrypt_tab.pack(fill="both", expand=True, padx=6, pady=6)

        # Bottom Status Notification Card
        self.status_container = ctk.CTkFrame(
            self, fg_color=BG_PANEL, corner_radius=10, height=40,
            border_width=1, border_color=BORDER_MUTED
        )
        self.status_container.pack(fill="x", padx=16, pady=(0, 14))

        self.status_icon = ctk.CTkLabel(
            self.status_container, text="🔒", font=(FONT_FAMILY, 13)
        )
        self.status_icon.pack(side="left", padx=(12, 6))

        self.status_label = ctk.CTkLabel(
            self.status_container, text="Ready. All operations remain strictly local & offline.",
            font=(FONT_FAMILY, 12), text_color=TEXT_SECONDARY, anchor="w"
        )
        self.status_label.pack(side="left", fill="x", expand=True, padx=(0, 12))

    def _set_app_icon(self):
        icon_path = os.path.join(ASSETS_DIR, "icon.png")
        if os.path.exists(icon_path):
            try:
                photo = tk.PhotoImage(file=icon_path)
                self.iconphoto(False, photo)
            except Exception:
                pass

    def _build_header(self):
        header_card = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=12, border_width=1, border_color=BORDER_MUTED)
        header_card.pack(fill="x", padx=16, pady=(16, 12))

        inner = ctk.CTkFrame(header_card, fg_color="transparent")
        inner.pack(fill="x", padx=16, pady=12)

        # Brand Logo Image
        logo_img_path = os.path.join(ASSETS_DIR, "logo_64.png")
        if os.path.exists(logo_img_path):
            try:
                pil_img = Image.open(logo_img_path)
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(42, 42))
                logo_label = ctk.CTkLabel(inner, image=ctk_img, text="")
                logo_label.pack(side="left", padx=(0, 12))
            except Exception:
                pass

        # Title & Subtitle
        title_box = ctk.CTkFrame(inner, fg_color="transparent")
        title_box.pack(side="left")

        title_row = ctk.CTkFrame(title_box, fg_color="transparent")
        title_row.pack(anchor="w")

        title_seed = ctk.CTkLabel(
            title_row, text="Seed", font=(FONT_FAMILY, 22, "bold"), text_color=TEXT_PRIMARY
        )
        title_seed.pack(side="left")

        title_safe = ctk.CTkLabel(
            title_row, text="Safe", font=(FONT_FAMILY, 22, "bold"), text_color=ACCENT
        )
        title_safe.pack(side="left")

        subtitle = ctk.CTkLabel(
            title_box, text=".xxxx Air-Gapped BIP-39 Cryptographic Vault",
            font=(FONT_FAMILY, 11), text_color=TEXT_SECONDARY
        )
        subtitle.pack(anchor="w")

        # Security Badges Right
        badge_box = ctk.CTkFrame(inner, fg_color="transparent")
        badge_box.pack(side="right")

        offline_badge = ctk.CTkFrame(badge_box, fg_color=ACCENT_MUTED, corner_radius=12, border_width=1, border_color=ACCENT)
        offline_badge.pack(side="right", padx=(6, 0))
        ctk.CTkLabel(
            offline_badge, text="100% OFFLINE", font=(FONT_FAMILY, 10, "bold"), text_color=SUCCESS
        ).pack(padx=8, pady=3)

        crypto_badge = ctk.CTkFrame(badge_box, fg_color="#172554", corner_radius=12, border_width=1, border_color="#1D4ED8")
        crypto_badge.pack(side="right")
        ctk.CTkLabel(
            crypto_badge, text="AES-GCM + ARGON2ID", font=(FONT_FAMILY, 10, "bold"), text_color="#60A5FA"
        ).pack(padx=8, pady=3)

    def set_status(self, message: str, kind: Optional[str] = None):
        color = TEXT_SECONDARY
        icon = "ℹ️"
        border = BORDER_MUTED

        if kind == "success":
            color = SUCCESS
            icon = "✓"
            border = SUCCESS
        elif kind == "error":
            color = DANGER
            icon = "⚠️"
            border = DANGER
        elif kind == "warn":
            color = WARNING
            icon = "⚠️"
            border = WARNING
        elif kind == "muted":
            color = TEXT_SUBTLE
            icon = "•"

        self.status_icon.configure(text=icon)
        self.status_label.configure(text=message, text_color=color)
        self.status_container.configure(border_color=border)


def run():
    app = SeedSafeApp()
    app.mainloop()


if __name__ == "__main__":
    run()
