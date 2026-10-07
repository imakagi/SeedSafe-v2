<div align="center">

  <img src="assets/logo_banner.png" alt="SeedSafe Banner" width="100%" />

  <br />

  # SeedSafe
  **Clean, Air-Gapped BIP-39 Cryptographic Seed Phrase Vault**

  <p align="center">
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.9+-3776AB?style=flat&logo=python&logoColor=white" alt="Python 3.9+" /></a>
    <a href="https://flask.palletsprojects.com"><img src="https://img.shields.io/badge/UI-MetaMask_Clean_Web-0376C9?style=flat&logo=flask&logoColor=white" alt="MetaMask UI" /></a>
    <a href="https://en.bitcoin.it/wiki/BIP_0039"><img src="https://img.shields.io/badge/Standard-BIP--39_English-10B981?style=flat&logo=bitcoin&logoColor=white" alt="BIP-39" /></a>
    <a href="#"><img src="https://img.shields.io/badge/Encryption-AES--256--GCM-4F46E5?style=flat" alt="AES-256-GCM" /></a>
    <a href="#"><img src="https://img.shields.io/badge/KDF-Argon2id-0284C7?style=flat" alt="Argon2id" /></a>
    <a href="#"><img src="https://img.shields.io/badge/Network-100%25_Air--Gapped-16A34A?style=flat" alt="Air-Gapped" /></a>
  </p>

  <p align="center">
    A sovereign, offline desktop application engineered to safely store, validate, encrypt, and decrypt 12 and 24-word cryptocurrency recovery seed phrases in an authenticated <code>.xxxx</code> binary vault format.
  </p>
</div>

---

## 🦊 Clean MetaMask UI/UX Design

SeedSafe is built with an authentic, clean **MetaMask wallet design system** — deliberately eliminating neon sci-fi gradients, rainbow badges, and AI-generated visual clutter:

- **Minimalist & Trustworthy**: Soft off-white and charcoal neutrals with standard MetaMask Blue (`#0376C9`) accents.
- **Light & Dark Mode**: One-click theme toggle (☀️ / 🌙) that seamlessly switches between MetaMask Light and MetaMask Dark.
- **MetaMask Numbered Seed Grid**: Crisp numbered tiles (`1. abandon`, `2. ability`...) with smooth focus states and clean inline validation.
- **Clean Action Toolbar**: Minimalist `📋 Copy to clipboard`, `📋 Paste`, `👁️ Hide / Reveal`, and `🗑️ Clear` buttons.
- **Zero Distractions**: No glowing sci-fi borders, no neon badges — just standard, professional software.

---

## 🌟 Key Features

- **🛡️ 100% Offline & Air-Gapped**: Zero telemetry, zero external network connections, zero analytics. Binds exclusively to loopback (`127.0.0.1`) in memory.
- **⚡ Smart Paste & Copy Detection**:
  - Automatically analyzes clipboard text across arbitrary formats (space-separated, comma-separated, newline-separated, or numbered lists like `1. word 2. word`).
  - Automatically detects whether the clipboard contains a **12-word** or **24-word** mnemonic.
  - Automatically switches the grid length and populates every word tile with one click or via `Ctrl+V`.
- **📖 Official BIP-39 English Wordlist & Auto-Completion**:
  - Embedded standard 2,048-word English dictionary.
  - Floating autocomplete dropdown appears as you type.
  - Instant auto-completion via `Tab`, `Space`, `Enter`, or clickable suggestion items.
  - Automatic focus advancement to the next word tile upon completion.
- **📋 One-Click Copy Buttons**:
  - Dedicated `📋 Copy to clipboard` button to copy the space-separated seed phrase.
  - Dedicated copy button for decrypted notes and metadata.
- **👁️ Privacy Shield & Shoulder-Surfing Protection**:
  - Toggle masking (`••••••••`) on seed words to protect against shoulder-surfing and accidental screen sharing.
  - Master password show/hide visibility toggle.
- **🔐 Defense-in-Depth Cryptography**:
  - **Argon2id Key Derivation**: High memory and computational hardness ($128\text{ MB}$, $t=4$, $p=2$) over `Password + Magic Number (Pepper) + 32-byte Salt`.
  - **AES-256-GCM Authenticated Encryption**: Cryptographically guarantees both confidentiality and ciphertext integrity.
  - **Unified Error Channel**: Wrong passwords, incorrect magic numbers, and file tampering all return an identical authentication error to thwart side-channel analysis.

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

## 🚀 Installation & Launch

### Prerequisites

- **Python**: 3.9 or higher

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

3. **Launch SeedSafe**:
   ```bash
   python3 main.py
   ```

### Execution Modes

| Command | Interface | Description |
|---|---|---|
| `python3 main.py` | **Desktop Window** (Default) | Native desktop application window via PyWebView + Flask loopback |
| `python3 main.py --web` | **Web Browser** | Local loopback server (`http://127.0.0.1:5000`) opened in default browser |
| `python3 main.py --tk` | **CustomTkinter** | Native desktop Tkinter interface with clean MetaMask theme |

---

## 📖 Usage Guide

### 1. Encrypting a Seed Phrase
1. Open the **Encrypt Vault** tab.
2. Select your seed length (**12 Words** or **24 Words**) or simply click **📋 Paste** if your seed is copied to your clipboard.
3. If typing manually:
   - Type each word. SeedSafe will suggest matching BIP-39 words.
   - Press `Tab`, `Space`, or `Enter` to auto-complete and jump to the next box.
4. Enter a strong **Master Password**.
5. Enter a **Magic Number** (any secret integer, e.g. `98241`). This acts as an auxiliary pepper factor.
6. (Optional) Enter encrypted notes or wallet metadata.
7. Click **Encrypt & Download Vault (.xxxx)** to save your encrypted `.xxxx` file.

### 2. Decrypting a Seed Phrase
1. Open the **Decrypt Vault** tab.
2. Click or drag & drop your `.xxxx` file onto the upload area.
3. Enter your **Master Password** and **Magic Number**.
4. Click **Decrypt Vault**.
5. Upon successful authentication:
   - The recovered seed phrase appears in the MetaMask numbered grid.
   - Click **📋 Copy to clipboard** to copy the phrase.
   - Click **👁️ Hide** to mask the words when needed.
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
  --add-data "seedvault/templates:seedvault/templates" \
  --add-data "seedvault/static:seedvault/static" \
  --add-data "assets:assets" \
  --add-data "english.txt:." \
  --collect-all webview \
  --collect-all flask \
  --collect-all argon2 \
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
- **Clipboard Hygiene**: Remember to clear your clipboard after pasting your seed phrase into your hardware wallet or signer.

---

## 📄 License

This project is open-source and released under the [MIT License](LICENSE).
