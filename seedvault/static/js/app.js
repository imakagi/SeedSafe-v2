/**
 * SeedSafe — Clean MetaMask UI Controller
 * Standard, robust, offline wallet interactions.
 */

(function () {
  'use strict';

  // State
  let bip39Words = [];
  let bip39Set = new Set();
  let currentSeedType = 12;
  let isEncryptMasked = false;
  let isDecryptMasked = false;
  let decryptedWordsCache = [];
  let decryptedNotesCache = '';
  let selectedFile = null;
  let selectedFilePath = null;
  let lastSavedPath = null;

  // DOM Elements
  const tabEncryptBtn = document.getElementById('tab-encrypt-btn');
  const tabDecryptBtn = document.getElementById('tab-decrypt-btn');
  const tabEncryptContent = document.getElementById('tab-encrypt-content');
  const tabDecryptContent = document.getElementById('tab-decrypt-content');

  const btn12 = document.getElementById('btn-12');
  const btn24 = document.getElementById('btn-24');
  const encryptGrid = document.getElementById('encrypt-grid');
  const phraseStatus = document.getElementById('phrase-status');
  const dropdown = document.getElementById('autocomplete-dropdown');

  const btnCopyPhrase = document.getElementById('btn-copy-phrase');
  const btnPastePhrase = document.getElementById('btn-paste-phrase');
  const btnClearPhrase = document.getElementById('btn-clear-phrase');
  const btnMaskPhrase = document.getElementById('btn-mask-phrase');

  const pwdEncrypt = document.getElementById('pwd-encrypt');
  const pwdEncryptToggle = document.getElementById('pwd-encrypt-toggle');
  const magicEncrypt = document.getElementById('magic-encrypt');
  const notesEncrypt = document.getElementById('notes-encrypt');
  const btnSubmitEncrypt = document.getElementById('btn-submit-encrypt');
  const saveSuccessBox = document.getElementById('save-success-box');
  const saveSuccessPath = document.getElementById('save-success-path');
  const btnOpenFolder = document.getElementById('btn-open-folder');

  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('file-input');
  const dropzoneText = document.getElementById('dropzone-text');
  const pwdDecrypt = document.getElementById('pwd-decrypt');
  const pwdDecryptToggle = document.getElementById('pwd-decrypt-toggle');
  const magicDecrypt = document.getElementById('magic-decrypt');
  const btnSubmitDecrypt = document.getElementById('btn-submit-decrypt');

  const resultCard = document.getElementById('result-card');
  const decryptGrid = document.getElementById('decrypt-grid');
  const btnCopyResult = document.getElementById('btn-copy-result');
  const btnMaskResult = document.getElementById('btn-mask-result');
  const btnCopyNotes = document.getElementById('btn-copy-notes');
  const notesDisplay = document.getElementById('notes-display');

  const themeToggle = document.getElementById('theme-toggle');
  const toast = document.getElementById('toast');

  // -------------------------------------------------------------------------
  // Initialize
  // -------------------------------------------------------------------------
  function init() {
    try {
      setupGrid(currentSeedType);
    } catch (e) {
      console.error('setupGrid error:', e);
    }
    try {
      setupTabs();
      setupEvents();
    } catch (e) {
      console.error('setupEvents error:', e);
    }
    try {
      initTheme();
    } catch (e) {
      console.warn('initTheme error:', e);
    }
    loadBip39Wordlist().catch((e) => console.warn(e));
  }

  // -------------------------------------------------------------------------
  // Wordlist Loader
  // -------------------------------------------------------------------------
  async function loadBip39Wordlist() {
    try {
      const res = await fetch('/api/bip39');
      const data = await res.json();
      if (data && data.words) {
        bip39Words = data.words;
        bip39Set = new Set(data.words);
      }
    } catch (e) {
      console.warn('Could not fetch BIP-39 wordlist from server:', e);
    }
  }

  // -------------------------------------------------------------------------
  // Theme Management
  // -------------------------------------------------------------------------
  function initTheme() {
    let saved = 'dark';
    try {
      saved = localStorage.getItem('seedsafe-theme') || 'dark';
    } catch (e) {}
    document.documentElement.setAttribute('data-theme', saved);
    updateThemeIcon(saved);

    if (themeToggle) {
      themeToggle.addEventListener('click', () => {
        const curr = document.documentElement.getAttribute('data-theme') || 'dark';
        const next = curr === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        try {
          localStorage.setItem('seedsafe-theme', next);
        } catch (e) {}
        updateThemeIcon(next);
      });
    }
  }

  function updateThemeIcon(theme) {
    if (themeToggle) {
      themeToggle.textContent = theme === 'dark' ? '☀️' : '🌙';
    }
  }

  // -------------------------------------------------------------------------
  // Tabs Navigation
  // -------------------------------------------------------------------------
  function setupTabs() {
    if (tabEncryptBtn && tabDecryptBtn) {
      tabEncryptBtn.addEventListener('click', () => {
        tabEncryptBtn.classList.add('active');
        tabDecryptBtn.classList.remove('active');
        tabEncryptContent.classList.add('active');
        tabDecryptContent.classList.remove('active');
      });

      tabDecryptBtn.addEventListener('click', () => {
        tabDecryptBtn.classList.add('active');
        tabEncryptBtn.classList.remove('active');
        tabDecryptContent.classList.add('active');
        tabEncryptContent.classList.remove('active');
      });
    }
  }

  // -------------------------------------------------------------------------
  // Grid Construction (12 or 24 Words)
  // -------------------------------------------------------------------------
  function setupGrid(count) {
    currentSeedType = count;
    if (!encryptGrid) return;

    if (count === 24) {
      encryptGrid.classList.add('cols-4');
    } else {
      encryptGrid.classList.remove('cols-4');
    }

    // Check if tiles already match count (e.g. pre-rendered HTML)
    const existingTiles = encryptGrid.querySelectorAll('.word-tile');
    if (existingTiles.length === count) {
      existingTiles.forEach((tile, idx) => {
        const input = tile.querySelector('.tile-input');
        const status = tile.querySelector('.tile-status');
        if (input) attachInputListeners(input, tile, status, idx + 1);
      });
      updatePhraseCounter();
      return;
    }

    encryptGrid.innerHTML = '';
    for (let i = 1; i <= count; i++) {
      const tile = document.createElement('div');
      tile.className = 'word-tile';
      tile.dataset.index = i;

      const num = document.createElement('span');
      num.className = 'tile-number';
      num.textContent = `${i}.`;

      const input = document.createElement('input');
      input.type = 'text';
      input.className = 'tile-input';
      input.autocomplete = 'off';
      input.spellcheck = false;
      input.dataset.index = i;
      input.placeholder = 'word';

      const status = document.createElement('span');
      status.className = 'tile-status';

      tile.appendChild(num);
      tile.appendChild(input);
      tile.appendChild(status);
      encryptGrid.appendChild(tile);

      attachInputListeners(input, tile, status, i);
    }

    updatePhraseCounter();
  }

  // -------------------------------------------------------------------------
  // Input Listeners & Auto-Completion
  // -------------------------------------------------------------------------
  function attachInputListeners(input, tile, status, index) {
    input.addEventListener('focus', () => {
      tile.classList.add('focused');
      showSuggestions(input, tile);
    });

    input.addEventListener('blur', () => {
      tile.classList.remove('focused');
      // Delay hide to allow click on autocomplete item
      setTimeout(() => hideSuggestions(), 150);
      validateTile(input, status);
    });

    input.addEventListener('input', () => {
      input.value = input.value.toLowerCase().replace(/[^a-z]/g, '');
      validateTile(input, status);
      showSuggestions(input, tile);
      updatePhraseCounter();
    });

    input.addEventListener('keydown', (e) => {
      handleKeydown(e, input, index);
    });

    input.addEventListener('paste', (e) => {
      handlePasteEvent(e, index);
    });
  }

  function validateTile(input, status) {
    const val = input.value.trim().toLowerCase();
    if (!val) {
      status.textContent = '';
      status.className = 'tile-status';
    } else if (bip39Set.has(val)) {
      status.textContent = '✓';
      status.className = 'tile-status';
    } else {
      status.textContent = '•';
      status.className = 'tile-status invalid';
    }
  }

  function updatePhraseCounter() {
    const inputs = encryptGrid.querySelectorAll('.tile-input');
    let filled = 0;
    let valid = 0;
    inputs.forEach((inp) => {
      const v = inp.value.trim().toLowerCase();
      if (v) filled++;
      if (bip39Set.has(v)) valid++;
    });

    if (valid === currentSeedType) {
      phraseStatus.textContent = `✓ All ${currentSeedType} words valid`;
      phraseStatus.className = 'phrase-validity valid';
    } else if (filled > 0) {
      phraseStatus.textContent = `${valid}/${currentSeedType} valid BIP-39 words`;
      phraseStatus.className = 'phrase-validity';
    } else {
      phraseStatus.textContent = `0/${currentSeedType} words`;
      phraseStatus.className = 'phrase-validity';
    }
  }

  // -------------------------------------------------------------------------
  // Autocomplete Dropdown
  // -------------------------------------------------------------------------
  function showSuggestions(input, tile) {
    const query = input.value.trim().toLowerCase();
    if (!query) {
      hideSuggestions();
      return;
    }

    const matches = bip39Words.filter((w) => w.startsWith(query)).slice(0, 5);
    if (!matches.length || (matches.length === 1 && matches[0] === query)) {
      hideSuggestions();
      return;
    }

    dropdown.innerHTML = '';
    matches.forEach((word, idx) => {
      const item = document.createElement('div');
      item.className = 'autocomplete-item' + (idx === 0 ? ' selected' : '');
      item.textContent = word;
      item.addEventListener('mousedown', (e) => {
        e.preventDefault();
        applySuggestion(input, word);
      });
      dropdown.appendChild(item);
    });

    // Position dropdown under active tile
    const rect = tile.getBoundingClientRect();
    dropdown.style.left = `${rect.left + window.scrollX}px`;
    dropdown.style.top = `${rect.bottom + window.scrollY + 2}px`;
    dropdown.style.width = `${Math.max(rect.width, 140)}px`;
    dropdown.style.display = 'block';
  }

  function hideSuggestions() {
    dropdown.style.display = 'none';
  }

  function applySuggestion(input, word) {
    input.value = word;
    const tile = input.closest('.word-tile');
    const status = tile ? tile.querySelector('.tile-status') : null;
    if (status) validateTile(input, status);
    hideSuggestions();
    updatePhraseCounter();

    // Advance focus to next tile
    const currIdx = parseInt(input.dataset.index, 10);
    focusTile(currIdx + 1);
  }

  function handleKeydown(e, input, index) {
    const isDropdownVisible = dropdown.style.display === 'block';
    const items = dropdown.querySelectorAll('.autocomplete-item');
    let selIdx = Array.from(items).findIndex((el) => el.classList.contains('selected'));

    if (e.key === 'ArrowDown' && isDropdownVisible) {
      e.preventDefault();
      if (items.length) {
        if (selIdx >= 0) items[selIdx].classList.remove('selected');
        selIdx = (selIdx + 1) % items.length;
        items[selIdx].classList.add('selected');
      }
      return;
    }

    if (e.key === 'ArrowUp' && isDropdownVisible) {
      e.preventDefault();
      if (items.length) {
        if (selIdx >= 0) items[selIdx].classList.remove('selected');
        selIdx = (selIdx - 1 + items.length) % items.length;
        items[selIdx].classList.add('selected');
      }
      return;
    }

    // Auto-complete triggers: Tab, Enter, Space
    if (e.key === 'Tab' || e.key === 'Enter' || e.key === ' ') {
      if (isDropdownVisible && selIdx >= 0 && items[selIdx]) {
        e.preventDefault();
        applySuggestion(input, items[selIdx].textContent);
        return;
      } else {
        const val = input.value.trim().toLowerCase();
        const matches = bip39Words.filter((w) => w.startsWith(val));
        if (matches.length > 0) {
          e.preventDefault();
          applySuggestion(input, matches[0]);
          return;
        } else if (val) {
          e.preventDefault();
          focusTile(index + 1);
          return;
        }
      }
    }

    if (e.key === 'Backspace' && !input.value) {
      e.preventDefault();
      focusTile(index - 1);
    }
  }

  function focusTile(idx) {
    if (idx >= 1 && idx <= currentSeedType) {
      const nextInput = encryptGrid.querySelector(`.tile-input[data-index="${idx}"]`);
      if (nextInput) {
        nextInput.focus();
        nextInput.select();
      }
    }
  }

  // -------------------------------------------------------------------------
  // Smart Paste Detection (12 or 24 Words)
  // -------------------------------------------------------------------------
  function handlePasteEvent(e, targetIndex) {
    const clipboardText = (e.clipboardData || window.clipboardData).getData('text');
    if (!clipboardText) return;

    const words = parsePastedWords(clipboardText);
    if (words.length === 12 || words.length === 24) {
      e.preventDefault();
      applyPastedPhrase(words);
    } else if (words.length > 1) {
      e.preventDefault();
      fillFromIndex(targetIndex, words);
    }
    // Single word pastes naturally
  }

  function parsePastedWords(text) {
    if (!text) return [];
    // Remove quotes, brackets, punctuation, commas
    let cleaned = text.replace(/["',\[\]\{\}\(\);]/g, ' ');
    // Remove numbering formats like '1.', '2)', '#3'
    cleaned = cleaned.replace(/(?:^|\s+)#?\d+[\.:\)-]?\s*/g, ' ');
    return cleaned
      .split(/\s+/)
      .map((w) => w.toLowerCase().trim())
      .filter((w) => /^[a-z]+$/.test(w));
  }

  function applyPastedPhrase(words) {
    const len = words.length;
    if (len === 12 || len === 24) {
      if (len !== currentSeedType) {
        setSeedType(len);
      }
      const inputs = encryptGrid.querySelectorAll('.tile-input');
      inputs.forEach((inp, idx) => {
        inp.value = words[idx] || '';
        const tile = inp.closest('.word-tile');
        const st = tile ? tile.querySelector('.tile-status') : null;
        if (st) validateTile(inp, st);
      });
      updatePhraseCounter();
      showToast(`✓ Detected ${len}-word seed phrase from clipboard!`);
    }
  }

  function fillFromIndex(startIndex, words) {
    const inputs = encryptGrid.querySelectorAll('.tile-input');
    const start = startIndex - 1;
    words.forEach((w, offset) => {
      const target = start + offset;
      if (target < inputs.length) {
        inputs[target].value = w;
        const tile = inputs[target].closest('.word-tile');
        const st = tile ? tile.querySelector('.tile-status') : null;
        if (st) validateTile(inputs[target], st);
      }
    });
    updatePhraseCounter();
    showToast(`Pasted ${words.length} words`);
  }

  // -------------------------------------------------------------------------
  // Action Toolbar (Copy, Paste, Clear, Mask)
  // -------------------------------------------------------------------------
  function setupEvents() {
    // 12 / 24 word switches
    btn12.addEventListener('click', () => setSeedType(12));
    btn24.addEventListener('click', () => setSeedType(24));

    // Copy to clipboard
    btnCopyPhrase.addEventListener('click', () => {
      const words = getEnteredWords();
      if (!words.length) {
        showToast('No words to copy');
        return;
      }
      navigator.clipboard.writeText(words.join(' ')).then(() => {
        showToast('Secret Recovery Phrase copied to clipboard');
      });
    });

    // Paste from clipboard button
    btnPastePhrase.addEventListener('click', async () => {
      try {
        const text = await navigator.clipboard.readText();
        const words = parsePastedWords(text);
        if (words.length === 12 || words.length === 24) {
          applyPastedPhrase(words);
        } else if (words.length > 0) {
          fillFromIndex(1, words);
        } else {
          showToast('Clipboard does not contain valid words');
        }
      } catch (err) {
        showToast('Clipboard access denied or empty');
      }
    });

    // Clear grid
    btnClearPhrase.addEventListener('click', () => {
      const inputs = encryptGrid.querySelectorAll('.tile-input');
      inputs.forEach((inp) => {
        inp.value = '';
        const tile = inp.closest('.word-tile');
        const st = tile ? tile.querySelector('.tile-status') : null;
        if (st) validateTile(inp, st);
      });
      updatePhraseCounter();
      showToast('Seed grid cleared');
    });

    // Hide / Reveal phrase
    btnMaskPhrase.addEventListener('click', () => {
      isEncryptMasked = !isEncryptMasked;
      const inputs = encryptGrid.querySelectorAll('.tile-input');
      inputs.forEach((inp) => {
        inp.type = isEncryptMasked ? 'password' : 'text';
      });
      btnMaskPhrase.innerHTML = isEncryptMasked ? '👁️ Reveal' : '👁️ Hide';
    });

    // Password toggles
    pwdEncryptToggle.addEventListener('click', () => {
      const isPwd = pwdEncrypt.type === 'password';
      pwdEncrypt.type = isPwd ? 'text' : 'password';
      pwdEncryptToggle.textContent = isPwd ? '🔒' : '👁️';
    });

    pwdDecryptToggle.addEventListener('click', () => {
      const isPwd = pwdDecrypt.type === 'password';
      pwdDecrypt.type = isPwd ? 'text' : 'password';
      pwdDecryptToggle.textContent = isPwd ? '🔒' : '👁️';
    });

    // Folder reveal button
    if (btnOpenFolder) {
      btnOpenFolder.addEventListener('click', () => {
        if (lastSavedPath) {
          fetch('/api/reveal-folder', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ path: lastSavedPath })
          });
        }
      });
    }

    // Encrypt Submit
    btnSubmitEncrypt.addEventListener('click', handleEncryptSubmit);

    // Decrypt Dropzone & File picker
    dropzone.addEventListener('click', async () => {
      // First attempt native OS file chooser
      try {
        const res = await fetch('/api/select-vault-file', { method: 'POST' });
        const data = await res.json();
        if (data && data.success && data.file_path) {
          selectedFilePath = data.file_path;
          selectedFile = null;
          dropzoneText.textContent = `${data.filename} (${(data.size_bytes / 1024).toFixed(1)} KB)`;
          showToast(`✓ Loaded: ${data.filename}`);
          return;
        } else if (data && data.cancelled) {
          return;
        }
      } catch (err) {}
      fileInput.click();
    });
    fileInput.addEventListener('change', (e) => {
      if (e.target.files && e.target.files[0]) {
        handleFileSelected(e.target.files[0]);
      }
    });

    dropzone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropzone.classList.add('dragover');
    });
    dropzone.addEventListener('dragleave', () => {
      dropzone.classList.remove('dragover');
    });
    dropzone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropzone.classList.remove('dragover');
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleFileSelected(e.dataTransfer.files[0]);
      }
    });

    // Decrypt Submit
    btnSubmitDecrypt.addEventListener('click', handleDecryptSubmit);

    // Result Copy Buttons
    btnCopyResult.addEventListener('click', () => {
      if (decryptedWordsCache.length) {
        navigator.clipboard.writeText(decryptedWordsCache.join(' ')).then(() => {
          showToast('Copied decrypted seed phrase to clipboard');
        });
      }
    });

    btnCopyNotes.addEventListener('click', () => {
      if (decryptedNotesCache) {
        navigator.clipboard.writeText(decryptedNotesCache).then(() => {
          showToast('Copied notes to clipboard');
        });
      }
    });

    btnMaskResult.addEventListener('click', () => {
      isDecryptMasked = !isDecryptMasked;
      renderDecryptedGrid(decryptedWordsCache, isDecryptMasked);
      btnMaskResult.innerHTML = isDecryptMasked ? '👁️ Reveal' : '👁️ Hide';
    });
  }

  function setSeedType(type) {
    currentSeedType = type;
    if (type === 12) {
      btn12.classList.add('active');
      btn24.classList.remove('active');
    } else {
      btn24.classList.add('active');
      btn12.classList.remove('active');
    }
    setupGrid(type);
  }

  function getEnteredWords() {
    const inputs = encryptGrid.querySelectorAll('.tile-input');
    return Array.from(inputs)
      .map((i) => i.value.trim().toLowerCase())
      .filter((w) => w);
  }

  // -------------------------------------------------------------------------
  // Encrypt Flow
  // -------------------------------------------------------------------------
  async function handleEncryptSubmit() {
    const words = getEnteredWords();
    if (words.length !== currentSeedType) {
      showToast(`Please enter all ${currentSeedType} words`);
      return;
    }

    const invalid = words.find((w) => !bip39Set.has(w));
    if (invalid) {
      showToast(`"${invalid}" is not in the BIP-39 wordlist`);
      return;
    }

    const password = pwdEncrypt.value;
    if (!password) {
      showToast('Master password cannot be empty');
      return;
    }

    const magic = magicEncrypt.value.trim();
    if (!magic || !/^\d+$/.test(magic)) {
      showToast('Magic number must be an integer');
      return;
    }

    btnSubmitEncrypt.disabled = true;
    btnSubmitEncrypt.textContent = 'Choose location & encrypting...';

    try {
      const res = await fetch('/api/save-vault', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          seed_type: currentSeedType,
          words: words,
          password: password,
          magic_number: magic,
          notes: notesEncrypt.value.trim()
        })
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || 'Encryption failed');
      }

      if (data.cancelled) {
        showToast('Save cancelled. No file was saved.');
        return;
      }

      if (data.success && data.saved_path) {
        lastSavedPath = data.saved_path;
        if (saveSuccessBox && saveSuccessPath) {
          saveSuccessPath.textContent = data.saved_path;
          saveSuccessBox.style.display = 'block';
        }
        showToast(`✓ Vault saved to: ${data.filename}`);
      }
    } catch (e) {
      showToast(`Error: ${e.message}`);
    } finally {
      btnSubmitEncrypt.disabled = false;
      btnSubmitEncrypt.textContent = 'Encrypt & Save Vault (.xxxx)';
    }
  }

  // -------------------------------------------------------------------------
  // Decrypt Flow
  // -------------------------------------------------------------------------
  function handleFileSelected(file) {
    selectedFile = file;
    selectedFilePath = null;
    dropzoneText.textContent = file.name;
    showToast(`Loaded ${file.name}`);
  }

  async function handleDecryptSubmit() {
    if (!selectedFile && !selectedFilePath) {
      showToast('Please select a .xxxx vault file');
      return;
    }

    const password = pwdDecrypt.value;
    if (!password) {
      showToast('Please enter the vault password');
      return;
    }

    const magic = magicDecrypt.value.trim();
    if (!magic || !/^\d+$/.test(magic)) {
      showToast('Magic number must be an integer');
      return;
    }

    btnSubmitDecrypt.disabled = true;
    btnSubmitDecrypt.textContent = 'Authenticating & decrypting...';

    try {
      let res;
      if (selectedFilePath) {
        res = await fetch('/api/decrypt', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            file_path: selectedFilePath,
            password: password,
            magic_number: magic
          })
        });
      } else {
        const formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('password', password);
        formData.append('magic_number', magic);
        res = await fetch('/api/decrypt', {
          method: 'POST',
          body: formData
        });
      }

      const data = await res.json();
      if (!res.ok || !data.success) {
        throw new Error(data.error || 'Decryption failed');
      }

      decryptedWordsCache = data.words || [];
      decryptedNotesCache = data.notes || '';

      renderDecryptedGrid(decryptedWordsCache, false);
      notesDisplay.textContent = decryptedNotesCache || 'No notes saved with this vault.';
      resultCard.classList.add('active');
      showToast('✓ Vault decrypted successfully');
    } catch (e) {
      resultCard.classList.remove('active');
      showToast(`Authentication Failed: ${e.message}`);
    } finally {
      btnSubmitDecrypt.disabled = false;
      btnSubmitDecrypt.textContent = 'Decrypt Vault';
    }
  }

  function renderDecryptedGrid(words, masked) {
    decryptGrid.innerHTML = '';
    if (words.length === 24) {
      decryptGrid.classList.add('cols-4');
    } else {
      decryptGrid.classList.remove('cols-4');
    }

    words.forEach((w, idx) => {
      const tile = document.createElement('div');
      tile.className = 'word-tile';

      const num = document.createElement('span');
      num.className = 'tile-number';
      num.textContent = `${idx + 1}.`;

      const input = document.createElement('input');
      input.type = 'text';
      input.className = 'tile-input';
      input.readOnly = true;
      input.value = masked ? '••••••••' : w;

      tile.appendChild(num);
      tile.appendChild(input);
      decryptGrid.appendChild(tile);
    });
  }

  // -------------------------------------------------------------------------
  // Toast Notification
  // -------------------------------------------------------------------------
  let toastTimer = null;
  function showToast(msg) {
    if (toastTimer) clearTimeout(toastTimer);
    toast.textContent = msg;
    toast.classList.add('show');
    toastTimer = setTimeout(() => {
      toast.classList.remove('show');
    }, 2800);
  }

  // Start app immediately or on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();

