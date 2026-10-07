"""
Unit tests for SeedSafe Flask web interface and REST endpoints.
"""
import io
import json
import pytest
from seedvault.web_app import app
from seedvault import wordlist


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Secret Recovery Phrase" in res.data
    assert b"SeedSafe" in res.data


def test_bip39_endpoint(client):
    res = client.get("/api/bip39")
    assert res.status_code == 200
    data = json.loads(res.data)
    assert data["total"] == 2048
    assert len(data["words"]) == 2048
    assert data["words"][0] == "abandon"
    assert data["words"][-1] == "zoo"


def test_parse_seed_endpoint(client):
    sample = """
    1. abandon  2. ability  3. able  4. about
    5. above    6. absent   7. absorb 8. abstract
    9. absurd   10. abuse   11. access 12. accident
    """
    res = client.post("/api/parse", json={"text": sample})
    assert res.status_code == 200
    data = json.loads(res.data)
    assert data["count"] == 12
    assert data["is_valid"] is True
    assert data["words"][0] == "abandon"


def test_encrypt_and_decrypt_flow(client):
    words = list(wordlist.BIP39_WORDS[:12])
    pwd = "MetaMaskSafePassword999"
    magic = "54321"
    notes = "Cold Storage Test"

    # Encrypt
    enc_res = client.post("/api/encrypt", json={
        "seed_type": 12,
        "words": words,
        "password": pwd,
        "magic_number": magic,
        "notes": notes
    })
    assert enc_res.status_code == 200
    assert enc_res.headers["Content-Disposition"].startswith("attachment")
    vault_bytes = enc_res.data
    assert len(vault_bytes) > 54

    # Decrypt
    dec_res = client.post("/api/decrypt", data={
        "file": (io.BytesIO(vault_bytes), "vault.xxxx"),
        "password": pwd,
        "magic_number": magic
    }, content_type="multipart/form-data")
    assert dec_res.status_code == 200
    dec_data = json.loads(dec_res.data)
    assert dec_data["success"] is True
    assert dec_data["seed_type"] == 12
    assert dec_data["words"] == words
    assert dec_data["notes"] == notes


def test_decrypt_wrong_password_fails(client):
    words = list(wordlist.BIP39_WORDS[:12])
    enc_res = client.post("/api/encrypt", json={
        "seed_type": 12,
        "words": words,
        "password": "CorrectPassword",
        "magic_number": "100",
        "notes": ""
    })
    vault_bytes = enc_res.data

    dec_res = client.post("/api/decrypt", data={
        "file": (io.BytesIO(vault_bytes), "vault.xxxx"),
        "password": "WrongPassword",
        "magic_number": "100"
    }, content_type="multipart/form-data")
    assert dec_res.status_code == 400
    assert "error" in json.loads(dec_res.data)


def test_save_vault_and_direct_decrypt(client, tmp_path, monkeypatch):
    words = list(wordlist.BIP39_WORDS[:12])
    pwd = "DirectSavePassword"
    magic = "999"
    target_path = str(tmp_path / "custom_wallet.xxxx")

    # Mock ask_save_path to return target_path
    monkeypatch.setattr("seedvault.file_dialogs.ask_save_path", lambda default_name: target_path)

    res = client.post("/api/save-vault", json={
        "seed_type": 12,
        "words": words,
        "password": pwd,
        "magic_number": magic,
        "notes": "Direct saved note"
    })
    assert res.status_code == 200
    data = json.loads(res.data)
    assert data["success"] is True
    assert data["saved_path"] == target_path
    assert data["filename"] == "custom_wallet.xxxx"

    # Verify file was written to disk
    import os
    assert os.path.exists(target_path)
    assert os.path.getsize(target_path) > 54

    # Test select_vault_file endpoint
    monkeypatch.setattr("seedvault.file_dialogs.ask_open_path", lambda: target_path)
    sel_res = client.post("/api/select-vault-file")
    assert sel_res.status_code == 200
    sel_data = json.loads(sel_res.data)
    assert sel_data["success"] is True
    assert sel_data["file_path"] == target_path
    assert sel_data["filename"] == "custom_wallet.xxxx"

    # Test decrypt with file_path JSON
    dec_res = client.post("/api/decrypt", json={
        "file_path": target_path,
        "password": pwd,
        "magic_number": magic
    })
    assert dec_res.status_code == 200
    dec_data = json.loads(dec_res.data)
    assert dec_data["success"] is True
    assert dec_data["words"] == words
    assert dec_data["notes"] == "Direct saved note"

    # Test reveal_folder endpoint
    rev_res = client.post("/api/reveal-folder", json={"path": target_path})
    assert rev_res.status_code == 200
    assert json.loads(rev_res.data)["success"] is True


def test_save_vault_cancelled(client, monkeypatch):
    monkeypatch.setattr("seedvault.file_dialogs.ask_save_path", lambda default_name: None)
    res = client.post("/api/save-vault", json={
        "seed_type": 12,
        "words": list(wordlist.BIP39_WORDS[:12]),
        "password": "Password123",
        "magic_number": "123",
        "notes": ""
    })
    assert res.status_code == 200
    data = json.loads(res.data)
    assert data.get("cancelled") is True

