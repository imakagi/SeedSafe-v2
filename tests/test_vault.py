"""
Unit tests for SeedSafe cryptographic vault and BIP-39 utilities.
"""
import pytest
from seedvault import crypto_engine, file_format, vault, wordlist


def test_bip39_wordlist_size():
    assert len(wordlist.BIP39_WORDS) == 2048
    assert wordlist.is_valid_bip39_word("abandon")
    assert wordlist.is_valid_bip39_word("zoo")
    assert not wordlist.is_valid_bip39_word("invalidwordxyz")


def test_bip39_suggestions():
    suggs = wordlist.get_suggestions("aba")
    assert "abandon" in suggs
    assert len(suggs) <= 5

    suggs_z = wordlist.get_suggestions("z")
    assert len(suggs_z) > 0
    assert all(w.startswith("z") for w in suggs_z)


def test_parse_seed_phrase_formats():
    # Numbered format
    text_numbered = """
    1. abandon  2. ability  3. able  4. about
    5. above    6. absent   7. absorb 8. abstract
    9. absurd   10. abuse   11. access 12. accident
    """
    count, words, msg = wordlist.parse_seed_phrase(text_numbered)
    assert count == 12
    assert words[0] == "abandon"
    assert words[11] == "accident"

    # Comma-separated with quotes
    text_csv = '"abandon", "ability", "able", "about", "above", "absent", "absorb", "abstract", "absurd", "abuse", "access", "accident"'
    c2, w2, _ = wordlist.parse_seed_phrase(text_csv)
    assert c2 == 12
    assert w2 == words

    # 24 words plain space-separated
    words_24 = list(wordlist.BIP39_WORDS[:24])
    c24, w24, _ = wordlist.parse_seed_phrase(" ".join(words_24))
    assert c24 == 24
    assert w24 == words_24


def test_encrypt_decrypt_12_words():
    words = list(wordlist.BIP39_WORDS[:12])
    pwd = "UltraSecurePassword#2026"
    magic = "99824"
    notes = "Test hardware wallet backup"

    file_bytes = vault.encrypt_seed(12, words, pwd, magic, notes)
    assert len(file_bytes) > file_format.HEADER_SIZE

    payload = vault.decrypt_seed(file_bytes, pwd, magic)
    assert payload["seed_type"] == 12
    assert payload["words"] == words
    assert payload["notes"] == notes


def test_encrypt_decrypt_24_words():
    words = list(wordlist.BIP39_WORDS[:24])
    pwd = "AnotherStrongPassword"
    magic = "123456"
    notes = "24-word Cold Storage Vault"

    file_bytes = vault.encrypt_seed(24, words, pwd, magic, notes)
    payload = vault.decrypt_seed(file_bytes, pwd, magic)
    assert payload["seed_type"] == 24
    assert payload["words"] == words
    assert payload["notes"] == notes


def test_authentication_failure_bad_password():
    words = list(wordlist.BIP39_WORDS[:12])
    pwd = "CorrectPassword"
    magic = "42"

    file_bytes = vault.encrypt_seed(12, words, pwd, magic, "")
    with pytest.raises(crypto_engine.CryptoError):
        vault.decrypt_seed(file_bytes, "WrongPassword", magic)


def test_authentication_failure_bad_magic():
    words = list(wordlist.BIP39_WORDS[:12])
    pwd = "CorrectPassword"
    magic = "42"

    file_bytes = vault.encrypt_seed(12, words, pwd, magic, "")
    with pytest.raises(crypto_engine.CryptoError):
        vault.decrypt_seed(file_bytes, pwd, "999999")


def test_authentication_failure_tampered_file():
    words = list(wordlist.BIP39_WORDS[:12])
    pwd = "CorrectPassword"
    magic = "42"

    file_bytes = bytearray(vault.encrypt_seed(12, words, pwd, magic, ""))
    # Tamper with the last byte (part of authentication tag)
    file_bytes[-1] ^= 0xFF

    with pytest.raises(crypto_engine.CryptoError):
        vault.decrypt_seed(bytes(file_bytes), pwd, magic)


def test_invalid_magic_number_non_integer():
    words = list(wordlist.BIP39_WORDS[:12])
    with pytest.raises(vault.ValidationError):
        vault.encrypt_seed(12, words, "password", "not_a_number", "")
