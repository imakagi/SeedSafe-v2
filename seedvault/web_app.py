"""
SeedSafe Web Application (Flask)
----------------------------------
Serves the Minecraft UI/UX with Cyber Sound effects and provides local REST endpoints
for offline seed phrase validation, encryption, and decryption.
"""

import io
import os
import time
from flask import Flask, jsonify, render_template, request, send_file

from . import crypto_engine
from . import file_format
from . import vault
from . import wordlist

import sys

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    TEMPLATE_DIR = os.path.join(sys._MEIPASS, "seedvault", "templates")
    STATIC_DIR = os.path.join(sys._MEIPASS, "seedvault", "static")
else:
    TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
    STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR
)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/bip39", methods=["GET"])
def get_bip39_wordlist():
    """Returns the full 2,048 BIP-39 English wordlist for client-side instant auto-complete."""
    return jsonify({
        "total": len(wordlist.BIP39_WORDS),
        "words": wordlist.BIP39_WORDS
    })


@app.route("/api/parse", methods=["POST"])
def parse_seed():
    """Parses raw text (space, comma, numbered list) and detects phrase length."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    count, words, desc = wordlist.parse_seed_phrase(text)
    is_valid, invalid_idxs, vmsg = wordlist.validate_phrase(words) if words else (False, [], "Empty")
    return jsonify({
        "count": count,
        "words": words,
        "description": desc,
        "is_valid": is_valid,
        "invalid_indices": invalid_idxs,
        "validation_message": vmsg
    })


@app.route("/api/encrypt", methods=["POST"])
def encrypt_vault():
    """Encrypts seed words and returns a downloadable .xxxx binary vault."""
    try:
        data = request.get_json(silent=True) or {}
        seed_type = int(data.get("seed_type", 12))
        words = data.get("words", [])
        password = data.get("password", "")
        magic_number = str(data.get("magic_number", "")).strip()
        notes = data.get("notes", "")

        file_bytes = vault.encrypt_seed(
            seed_type=seed_type,
            words=words,
            password=password,
            magic_number=magic_number,
            notes=notes,
            check_bip39=True
        )

        filename = f"seedsafe_vault_{int(time.time())}.xxxx"
        return send_file(
            io.BytesIO(file_bytes),
            mimetype="application/octet-stream",
            as_attachment=True,
            download_name=filename
        )
    except (vault.ValidationError, crypto_engine.CryptoError) as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Encryption failed: {str(e)}"}), 500


from . import file_dialogs


@app.route("/api/save-vault", methods=["POST"])
def save_vault():
    """
    Prompts the user with native OS Save As dialog to choose exact location,
    encrypts the vault, and writes directly to disk.
    """
    try:
        data = request.get_json(silent=True) or {}
        seed_type = int(data.get("seed_type", 12))
        words = data.get("words", [])
        password = data.get("password", "")
        magic_number = str(data.get("magic_number", "")).strip()
        notes = data.get("notes", "")

        if not password:
            return jsonify({"error": "Master password cannot be empty."}), 400
        if not magic_number or not magic_number.isdigit():
            return jsonify({"error": "Magic number must be an integer."}), 400

        # Validate & encrypt payload
        file_bytes = vault.encrypt_seed(
            seed_type=seed_type,
            words=words,
            password=password,
            magic_number=magic_number,
            notes=notes,
            check_bip39=True
        )

        # Open native OS Save Dialog
        default_filename = f"seedsafe_vault_{int(time.time())}.xxxx"
        save_path = file_dialogs.ask_save_path(default_filename)

        if not save_path:
            return jsonify({"cancelled": True, "message": "Save cancelled by user."})

        # Write directly to user's chosen path
        with open(save_path, "wb") as f:
            f.write(file_bytes)

        return jsonify({
            "success": True,
            "saved_path": save_path,
            "filename": os.path.basename(save_path),
            "size_bytes": len(file_bytes)
        })
    except (vault.ValidationError, crypto_engine.CryptoError) as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to save vault: {str(e)}"}), 500


@app.route("/api/select-vault-file", methods=["POST"])
def select_vault_file():
    """Opens native OS file chooser to select a .xxxx vault file."""
    path = file_dialogs.ask_open_path()
    if not path:
        return jsonify({"cancelled": True})

    try:
        size = os.path.getsize(path)
        return jsonify({
            "success": True,
            "file_path": path,
            "filename": os.path.basename(path),
            "size_bytes": size
        })
    except Exception as e:
        return jsonify({"error": f"Could not read file: {e}"}), 400


@app.route("/api/reveal-folder", methods=["POST"])
def reveal_folder():
    """Opens the operating system file manager at the given path."""
    data = request.get_json(silent=True) or {}
    path = data.get("path", "")
    if path:
        file_dialogs.reveal_in_file_manager(path)
    return jsonify({"success": True})


@app.route("/api/decrypt", methods=["POST"])
def decrypt_vault():
    """Decrypts a vault from direct disk path or uploaded multipart file."""
    try:
        file_bytes = None

        # Check direct disk path first (from native file chooser)
        if request.is_json:
            data = request.get_json(silent=True) or {}
            file_path = data.get("file_path", "")
            password = data.get("password", "")
            magic_number = str(data.get("magic_number", "")).strip()
            if file_path and os.path.exists(file_path):
                with open(file_path, "rb") as f:
                    file_bytes = f.read()
        else:
            password = request.form.get("password", "")
            magic_number = request.form.get("magic_number", "").strip()
            file_path = request.form.get("file_path", "")
            if file_path and os.path.exists(file_path):
                with open(file_path, "rb") as f:
                    file_bytes = f.read()
            elif "file" in request.files:
                uploaded_file = request.files["file"]
                if uploaded_file.filename != "":
                    file_bytes = uploaded_file.read()

        if not file_bytes:
            return jsonify({"error": "No .xxxx vault file provided."}), 400

        payload = vault.decrypt_seed(file_bytes, password, magic_number)
        return jsonify({
            "success": True,
            "seed_type": payload.get("seed_type", 12),
            "words": payload.get("words", []),
            "notes": payload.get("notes", ""),
            "timestamp": payload.get("timestamp")
        })
    except (vault.ValidationError, crypto_engine.CryptoError, file_format.FileFormatError) as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Decryption failed: {str(e)}"}), 500


def run_web_app(host: str = "127.0.0.1", port: int = 5000, debug: bool = False):
    """Starts the Flask server on loopback interface."""
    app.run(host=host, port=port, debug=debug)
