<div align="center">

  <img src="assets/logo_banner.png" alt="SeedSafe Banner" width="100%" />

  <br />

  # SeedSafe
  **Air-Gapped BIP-39 Cryptographic Seed Phrase Vault**

  <p align="center">
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.9+" /></a>
    <a href="https://github.com/TomSchimansky/CustomTkinter"><img src="https://img.shields.io/badge/GUI-CustomTkinter_v6-2563EB?style=for-the-badge" alt="CustomTkinter" /></a>
    <a href="https://en.bitcoin.it/wiki/BIP_0039"><img src="https://img.shields.io/badge/Standard-BIP--39_English-10B981?style=for-the-badge&logo=bitcoin&logoColor=white" alt="BIP-39" /></a>
    <a href="#"><img src="https://img.shields.io/badge/Encryption-AES--256--GCM-6366F1?style=for-the-badge" alt="AES-256-GCM" /></a>
    <a href="#"><img src="https://img.shields.io/badge/KDF-Argon2id-0284C7?style=for-the-badge" alt="Argon2id" /></a>
    <a href="#"><img src="https://img.shields.io/badge/Network-100%25_Air--Gapped-059669?style=for-the-badge" alt="Air-Gapped" /></a>
  </p>

  <p align="center">
    A sovereign, offline desktop application engineered to safely store, validate, encrypt, and decrypt 12 and 24-word cryptocurrency recovery seed phrases in an authenticated <code>.xxxx</code> binary vault format.
  </p>
</div>

---

## 🌟 Key Features

- **🛡️ 100% Offline & Air-Gapped**: Zero telemetry, zero external network connections, zero analytics. Everything is processed purely in memory and persisted exclusively to local encrypted files.
- **⚡ Smart Paste & Copy Detection**:
  - Automatically analyzes clipboard text across arbitrary formats (space-separated, comma-separated, newline-separated, or numbered lists like `1. word 2. word`).
  - Automatically detects whether the clipboard contains a **12-word** or **24-word** mnemonic.
  - Automatically toggles the grid length and populates all word fields with one click or via `Ctrl+V`.
- **📖 Official BIP-39 English Wordlist & Auto-Completion**:
  - Embedded standard 2,048-word English dictionary.
  - Live prefix suggestions as you type.
  - Instant auto-completion via `Tab`, `Space`, `Enter`, or clickable suggestion chips.
  - Real-time word validation indicator (emerald `✓` for valid words, warning dot for unrecognized tokens).
- **📋 One-Click Copy Buttons**:
  - Dedicated copy button to instantly copy the full space-separated seed phrase to the system clipboard with visual confirmation.
  - Dedicated copy button for decrypted notes and metadata.
- **👁️ Privacy Shield & Shoulder-Surfing Protection**:
  - Toggle masking (`••••••••`) on decrypted seed words to protect against shoulder-surfing and accidental screen sharing.
  - Master password show/hide visibility toggle.
- **🔐 Defense-in-Depth Cryptography**:
  - **Argon2id Key Derivation**: High memory and computational hardness ($128\text{ MB}$, $t=4$, $p=2$) over `Password + Magic Number (Pepper) + 32-byte Salt`.
  - **AES-256-GCM Authenticated Encryption**: Cryptographically guarantees both confidentiality and ciphertext integrity.
  - **Unified Error Channel**: Wrong passwords, incorrect magic numbers, and file tampering all return an identical authentication error to thwart side-channel analysis.

---

## 🎨 UI/UX Design System

SeedSafe features a clean, responsive cyber-security dark theme:
- **Obsidian / Slate Palette**: Deep contrast (`#0B0F19` background with `#111827` elevated cards and `#10B981` emerald accents).
- **Adaptive Layout**: Smooth scrollable container with dynamic 3-column (12 words) and 4-column (24 words) grid layouts.
- **Interactive Autocomplete Bar**: Accessible suggestion chips with intuitive keyboard navigation (`Tab` / `Space` / `Enter` to advance, `Backspace` to return).
- **Visual Feedback**: Comprehensive status notifications with clear badges.

---

## 🔒 Cryptographic Architecture

```
                                  [ Password ]
                                       │
                                       ▼
  [ 32-byte Salt ] ──▶ [ Argon2id KDF (128 MB, t=4, p=2) ] ◀── [ Magic Number (Pepper) ]
                                       │
                                       ▼
                              [ 256-bit AES Key ]
                                       │
                                       ▼
[ Raw Seed Phrase JSON ] ──▶ [ AES-256-GCM Encryptor ] ◀── [ 12-byte Nonce ]
                                       │
                                       ▼
                         [ .xxxx Binary Vault File ]
```

### Binary `.xxxx` File Format Specification

The generated `.xxxx` file uses an exact binary layout:

| Offset | Field | Size | Type / Description |
|---|---|---|---|
| `0x00` | Magic Bytes | 4 bytes | `b"SDVT"` |
| `0x04` | Version | 1 byte | Protocol version (`0x01`) |
| `0x05` | Seed Type | 1 byte | Number of words (`12` or `24`) |
| `0x06` | Salt | 32 bytes | Cryptographically secure random salt (`os.urandom`) |
| `0x26` | Nonce / IV | 12 bytes | AES-GCM nonce (`os.urandom`) |
| `0x32` | Ciphertext Length | 4 bytes | Big-endian unsigned 32-bit integer |
| `0x36` | Ciphertext + Tag | Variable | AES-256-GCM ciphertext + 16-byte authentication tag |

---

## 🚀 Installation & Requirements

### Prerequisites

- **Python**: 3.9 or higher
- **Tkinter**: System Tkinter library
  - *Ubuntu/Debian*: `sudo apt install python3-tk`
  - *Fedora*: `sudo dnf install python3-tkinter`
  - *macOS/Windows*: Bundled with official Python installers

### Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/imakagi/SeedSafe.git
   cd SeedSafe
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the application**:
   ```bash
   python3 main.py
   ```

---

## 📖 Usage Guide

### 1. Encrypting a Seed Phrase
1. Open the **🔒 Encrypt Vault** tab.
2. Select your seed length (**12 Words** or **24 Words**) or simply click **📋 Paste Seed** / press `Ctrl+V` if your seed is copied on your clipboard.
3. If typing manually:
   - Type each word. SeedSafe will offer instant BIP-39 suggestions.
   - Press `Tab` or `Space` to auto-complete and jump to the next box.
4. Enter a strong **Master Password**.
5. Enter a **Magic Number** (any secret integer, e.g. `98241`). This serves as an auxiliary pepper factor.
6. (Optional) Enter encrypted notes or wallet metadata.
7. Click **🔒 Encrypt & Save Vault** and select where to store your `.xxxx` file.

### 2. Decrypting a Seed Phrase
1. Open the **🔓 Decrypt Vault** tab.
2. Click **Browse .xxxx** and select your encrypted vault file.
3. Enter your **Master Password** and the **Magic Number**.
4. Click **🔓 Decrypt Vault**.
5. Upon successful authentication:
   - The recovered seed phrase appears in the grid.
   - Click **📋 Copy Seed** to copy the phrase to your clipboard.
   - Click **👁️ Mask** to obfuscate the words when needed.
   - View or copy any attached notes.

---

## 📦 Standalone Binary Compilation

Compile SeedSafe into a single, standalone executable using PyInstaller:

```bash
pip install pyinstaller
```

```bash
pyinstaller --noconfirm --onefile --windowed \
  --name SeedSafe \
  --icon assets/icon.png \
  --add-data "assets:assets" \
  --add-data "english.txt:." \
  --collect-all customtkinter \
  --collect-all darkdetect \
  --collect-all argon2 \
  --collect-all PIL \
  main.py
```

The resulting standalone executable will be located in the `dist/` directory.

---

## 🛡️ Security Best Practices

> [!IMPORTANT]
> **No Backdoors or Recovery Mechanisms**:
> SeedSafe uses zero-knowledge authenticated encryption. If you lose your **Master Password**, your **Magic Number**, or the **`.xxxx` file**, the data is mathematically unrecoverable.

- **Air-Gapped Operation**: For high-value crypto holdings, run SeedSafe on an air-gapped machine or booted Live Linux environment (e.g. Tails / Ubuntu Live USB).
- **Double Secret Factor**: The Magic Number acts as a distinct secret factor. Even an attacker with memory dumps or dictionary rainbow tables cannot decrypt the vault without both the password and the magic number.
- **Clipboard Hygiene**: SeedSafe allows rapid copying for convenience; remember to clear your clipboard after pasting your seed phrase into your hardware wallet or signer.

---

## 📂 Project Structure

```
SeedSafe/
├── assets/                     # Vector and high-res brand logos and icons
│   ├── logo.svg
│   ├── logo.png
│   ├── logo_64.png
│   ├── logo_banner.svg
│   ├── logo_banner.png
│   └── icon.png
├── scripts/                    # Brand asset rendering & build utilities
│   └── generate_assets.py
├── seedvault/                  # Core application package
│   ├── __init__.py
│   ├── crypto_engine.py        # Argon2id KDF + AES-256-GCM AEAD
│   ├── file_format.py          # Binary .xxxx parser and serializer
│   ├── wordlist.py             # BIP-39 English dictionary & auto-complete
│   ├── vault.py                # Validation and vault orchestration
│   └── gui.py                  # Modern CustomTkinter user interface
├── english.txt                 # BIP-39 standard 2,048 English wordlist
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore rules
└── README.md                   # Documentation & security specs
```

---

## 📄 License

This project is open-source and released under the [MIT License](LICENSE).
