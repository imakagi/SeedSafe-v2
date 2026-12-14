/**
 * SeedSafe — Minecraft UI & Cyber Sound Controller
 * Strictly monochrome, authentic Minecraft GUI interactions,
 * real-time Web Audio API cyber sound synthesizer.
 */

(function () {
  'use strict';

  // -------------------------------------------------------------------------
  // Monochrome SVG Icon Templates
  // -------------------------------------------------------------------------
  const ICONS = {
    eye: `<svg class="mono-icon" viewBox="0 0 24 24" width="13" height="13" fill="currentColor"><path d="M12 4.5C7 4.5 2.73 7.61 1 12c1.73 4.39 6 7.5 11 7.5s9.27-3.11 11-7.5c-1.73-4.39-6-7.5-11-7.5zM12 17c-2.76 0-5-2.24-5-5s2.24-5 5-5 5 2.24 5 5-2.24 5-5 5zm0-8c-1.66 0-3 1.34-3 3s1.34 3 3 3 3-1.34 3-3-1.34-3-3-3z"/></svg>`,
    eyeOff: `<svg class="mono-icon" viewBox="0 0 24 24" width="13" height="13" fill="currentColor"><path d="M12 7c2.76 0 5 2.24 5 5 0 .65-.13 1.26-.36 1.83l2.92 2.92c1.51-1.26 2.7-2.89 3.44-4.75-1.73-4.39-6-7.5-11-7.5-1.4 0-2.74.25-3.98.7l2.16 2.16C10.74 7.13 11.35 7 12 7zM2 4.27l2.28 2.28.46.46C3.08 8.3 1.78 10.02 1 12c1.73 4.39 6 7.5 11 7.5 1.55 0 3.03-.3 4.38-.84l.42.42L19.73 22 21 20.73 3.27 3 2 4.27zM7.53 9.8l1.55 1.55c-.05.21-.08.43-.08.65 0 1.66 1.34 3 3 3 .22 0 .44-.03.65-.08l1.55 1.55c-.67.33-1.41.53-2.2.53-2.76 0-5-2.24-5-5 0-.79.2-1.53.53-2.2zm4.31-.78l3.15 3.15.02-.16c0-1.66-1.34-3-3-3l-.17.01z"/></svg>`,
    lock: `<svg class="mono-icon" viewBox="0 0 24 24" width="13" height="13" fill="currentColor"><path d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2z"/></svg>`,
    unlock: `<svg class="mono-icon" viewBox="0 0 24 24" width="13" height="13" fill="currentColor"><path d="M12 17c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zm6-9h-1V6c0-2.76-2.24-5-5-5-2.28 0-4.27 1.54-4.84 3.75l1.94.52C10.45 3.96 11.66 3 13 3c1.66 0 3 1.34 3 3v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm0 12H6V10h12v10z"/></svg>`,
    soundOn: `<svg class="mono-icon" viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/></svg>`,
    soundOff: `<svg class="mono-icon" viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M16.5 12c0-1.77-1.02-3.29-2.5-4.03v2.21l2.45 2.45c.03-.2.05-.41.05-.63zm2.5 0c0 .94-.2 1.82-.54 2.64l1.51 1.51C20.63 14.91 21 13.5 21 12c0-4.28-2.99-7.86-7-8.77v2.06c2.89.86 5 3.54 5 6.71zM4.27 3L3 4.27l4.73 4.73H3v6h4l5 5v-6.73l4.25 4.25c-.67.52-1.42.93-2.25 1.18v2.06c1.38-.31 2.63-.95 3.69-1.81L19.73 21 21 19.73l-9-9L4.27 3zM12 4L9.91 6.09 12 8.18V4z"/></svg>`
  };

  // -------------------------------------------------------------------------
  // Cyber Sound Synthesizer (Web Audio API)
  // -------------------------------------------------------------------------
  const CyberSound = (function () {
    let ctx = null;
    let enabled = true;

    // Load saved sound preference
    try {
      const saved = localStorage.getItem('seedsafe_cyber_sound');
      if (saved !== null) {
        enabled = saved === '1';
      }
    } catch (e) {}

    function getAudioContext() {
      if (!ctx) {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (AudioCtx) {
          ctx = new AudioCtx();
        }
      }
      if (ctx && ctx.state === 'suspended') {
        ctx.resume().catch(() => {});
      }
      return ctx;
    }

    function isEnabled() {
      return enabled;
    }

    function setEnabled(val) {
      enabled = Boolean(val);
      try {
        localStorage.setItem('seedsafe_cyber_sound', enabled ? '1' : '0');
      } catch (e) {}
    }

    // 1. Cyber Tactile Click (Square Frequency Modulation Blip)
    function click() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;
        const osc = ac.createOscillator();
        const gain = ac.createGain();

        osc.type = 'square';
        osc.frequency.setValueAtTime(820, now);
        osc.frequency.exponentialRampToValueAtTime(180, now + 0.04);

        gain.gain.setValueAtTime(0.12, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.04);

        osc.connect(gain);
        gain.connect(ac.destination);
        osc.start(now);
        osc.stop(now + 0.045);
      } catch (e) {}
    }

    // 2. Cyber Typing / Key Tap (Mechanical Terminal Tick)
    function type() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;
        const osc = ac.createOscillator();
        const gain = ac.createGain();

        osc.type = 'triangle';
        const pitch = 550 + Math.random() * 150;
        osc.frequency.setValueAtTime(pitch, now);
        osc.frequency.exponentialRampToValueAtTime(120, now + 0.025);

        gain.gain.setValueAtTime(0.07, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.025);

        osc.connect(gain);
        gain.connect(ac.destination);
        osc.start(now);
        osc.stop(now + 0.03);
      } catch (e) {}
    }

    // 3. Cyber Slot Select (Item Slot Click)
    function slot() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;
        const osc = ac.createOscillator();
        const gain = ac.createGain();

        osc.type = 'square';
        osc.frequency.setValueAtTime(340, now);
        osc.frequency.exponentialRampToValueAtTime(680, now + 0.05);

        gain.gain.setValueAtTime(0.09, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.05);

        osc.connect(gain);
        gain.connect(ac.destination);
        osc.start(now);
        osc.stop(now + 0.055);
      } catch (e) {}
    }

    // 4. Cyber Tab Switch (Futuristic HUD Sweep)
    function tab() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;
        const osc = ac.createOscillator();
        const filter = ac.createBiquadFilter();
        const gain = ac.createGain();

        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(260, now);
        osc.frequency.exponentialRampToValueAtTime(620, now + 0.08);

        filter.type = 'lowpass';
        filter.frequency.setValueAtTime(1200, now);

        gain.gain.setValueAtTime(0.09, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);

        osc.connect(filter);
        filter.connect(gain);
        gain.connect(ac.destination);
        osc.start(now);
        osc.stop(now + 0.09);
      } catch (e) {}
    }

    // 5. Cyber Vault Lock (Heavy Digital Latch Engagement)
    function lock() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;

        // Pulse 1: Charge
        const osc1 = ac.createOscillator();
        const gain1 = ac.createGain();
        osc1.type = 'sawtooth';
        osc1.frequency.setValueAtTime(520, now);
        osc1.frequency.exponentialRampToValueAtTime(130, now + 0.16);
        gain1.gain.setValueAtTime(0.14, now);
        gain1.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
        osc1.connect(gain1);
        gain1.connect(ac.destination);
        osc1.start(now);
        osc1.stop(now + 0.17);

        // Pulse 2: Heavy Mechanical Lock Clank
        const osc2 = ac.createOscillator();
        const gain2 = ac.createGain();
        osc2.type = 'square';
        osc2.frequency.setValueAtTime(200, now + 0.12);
        osc2.frequency.setValueAtTime(75, now + 0.24);
        gain2.gain.setValueAtTime(0.0, now);
        gain2.gain.setValueAtTime(0.18, now + 0.12);
        gain2.gain.exponentialRampToValueAtTime(0.001, now + 0.3);
        osc2.connect(gain2);
        gain2.connect(ac.destination);
        osc2.start(now + 0.12);
        osc2.stop(now + 0.32);
      } catch (e) {}
    }

    // 6. Cyber Unlock (Access Granted Arpeggio)
    function unlock() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;
        const notes = [350, 440, 660, 880, 1320];

        notes.forEach((freq, idx) => {
          const osc = ac.createOscillator();
          const gain = ac.createGain();
          const t = now + idx * 0.06;

          osc.type = 'sine';
          osc.frequency.setValueAtTime(freq, t);

          gain.gain.setValueAtTime(0.13, t);
          gain.gain.exponentialRampToValueAtTime(0.001, t + 0.1);

          osc.connect(gain);
          gain.connect(ac.destination);
          osc.start(t);
          osc.stop(t + 0.105);
        });
      } catch (e) {}
    }

    // 7. Cyber Success (Harmonic Positive Confirmation)
    function success() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;

        [587, 880].forEach((freq, idx) => {
          const osc = ac.createOscillator();
          const gain = ac.createGain();
          const t = now + idx * 0.07;

          osc.type = 'triangle';
          osc.frequency.setValueAtTime(freq, t);

          gain.gain.setValueAtTime(0.12, t);
          gain.gain.exponentialRampToValueAtTime(0.001, t + 0.12);

          osc.connect(gain);
          gain.connect(ac.destination);
          osc.start(t);
          osc.stop(t + 0.13);
        });
      } catch (e) {}
    }

    // 8. Cyber Error (Access Denied Alarm Buzz)
    function error() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;
        const osc = ac.createOscillator();
        const gain = ac.createGain();

        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(130, now);
        osc.frequency.setValueAtTime(90, now + 0.09);

        gain.gain.setValueAtTime(0.2, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);

        osc.connect(gain);
        gain.connect(ac.destination);
        osc.start(now);
        osc.stop(now + 0.26);
      } catch (e) {}
    }

    // 9. Cyber Copy (Data Telemetry Chirp)
    function copy() {
      if (!enabled) return;
      try {
        const ac = getAudioContext();
        if (!ac) return;
        const now = ac.currentTime;

        [987, 1318].forEach((freq, idx) => {
          const osc = ac.createOscillator();
          const gain = ac.createGain();
          const t = now + idx * 0.04;

          osc.type = 'sine';
          osc.frequency.setValueAtTime(freq, t);

          gain.gain.setValueAtTime(0.1, t);
          gain.gain.exponentialRampToValueAtTime(0.001, t + 0.06);

          osc.connect(gain);
          gain.connect(ac.destination);
          osc.start(t);
          osc.stop(t + 0.07);
        });
      } catch (e) {}
    }

    return {
      getAudioContext,
      isEnabled,
      setEnabled,
      click,
      type,
      slot,
      tab,
      lock,
      unlock,
      success,
      error,
      copy
    };
  })();

  // -------------------------------------------------------------------------
  // State
  // -------------------------------------------------------------------------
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

  // -------------------------------------------------------------------------
  // DOM Elements
  // -------------------------------------------------------------------------
  const tabEncryptBtn = document.getElementById('tab-encrypt-btn');
  const tabDecryptBtn = document.getElementById('tab-decrypt-btn');
  const tabEncryptContent = document.getElementById('tab-encrypt-content');
  const tabDecryptContent = document.getElementById('tab-decrypt-content');

  const soundToggle = document.getElementById('sound-toggle');
  const themeToggle = document.getElementById('theme-toggle');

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
      setupSoundToggle();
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
  // Cyber Sound Toggle
  // -------------------------------------------------------------------------
  function setupSoundToggle() {
    if (!soundToggle) return;
    updateSoundToggleUI();

    soundToggle.addEventListener('click', () => {
      const newState = !CyberSound.isEnabled();
      CyberSound.setEnabled(newState);
      updateSoundToggleUI();
      if (newState) {
        CyberSound.click();
        showToast('CYBER FX: ENABLED');
      } else {
        showToast('CYBER FX: MUTED');
      }
    });
  }

  function updateSoundToggleUI() {
    if (!soundToggle) return;
    const isAudioOn = CyberSound.isEnabled();
    const iconOn = soundToggle.querySelector('.sound-icon-on');
    const iconOff = soundToggle.querySelector('.sound-icon-off');
    const label = soundToggle.querySelector('.btn-sound-label');

    if (iconOn) iconOn.style.display = isAudioOn ? 'inline-block' : 'none';
    if (iconOff) iconOff.style.display = isAudioOn ? 'none' : 'inline-block';
    if (label) label.textContent = isAudioOn ? 'CYBER FX' : 'MUTED';

    if (isAudioOn) {
      soundToggle.classList.add('active');
      soundToggle.classList.remove('muted');
    } else {
      soundToggle.classList.remove('active');
      soundToggle.classList.add('muted');
    }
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
  // Theme Toggle (Dark Bedrock / Classic Minecraft Stone)
  // -------------------------------------------------------------------------
  function initTheme() {
    const saved = localStorage.getItem('seedsafe_theme') || 'dark';
    document.documentElement.setAttribute('data-theme', saved);

    if (themeToggle) {
      themeToggle.addEventListener('click', () => {
        CyberSound.click();
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'light' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem('seedsafe_theme', next);
        showToast(next === 'dark' ? 'THEME: NETHERITE' : 'THEME: STONE');
      });
    }
  }

  // -------------------------------------------------------------------------
  // Tab Management
  // -------------------------------------------------------------------------
  function setupTabs() {
    tabEncryptBtn.addEventListener('click', () => {
      CyberSound.tab();
      tabEncryptBtn.classList.add('active');
      tabDecryptBtn.classList.remove('active');
      tabEncryptContent.classList.add('active');
      tabDecryptContent.classList.remove('active');
    });

    tabDecryptBtn.addEventListener('click', () => {
      CyberSound.tab();
      tabDecryptBtn.classList.add('active');
      tabEncryptBtn.classList.remove('active');
      tabDecryptContent.classList.add('active');
      tabEncryptContent.classList.remove('active');
    });
  }

  // -------------------------------------------------------------------------
  // Phrase Grid & Input Setup
  // -------------------------------------------------------------------------
  function setupGrid(count) {
    // Preserve existing inputs if any
    const existingWords = [];
    encryptGrid.querySelectorAll('.tile-input').forEach((inp) => {
      existingWords.push(inp.value);
    });

    encryptGrid.innerHTML = '';

    for (let i = 1; i <= count; i++) {
      const tile = document.createElement('div');
      tile.className = 'word-tile';
      tile.dataset.index = i;

      const num = document.createElement('span');
      num.className = 'tile-number';
      num.textContent = `${String(i).padStart(2, '0')}.`;

      const input = document.createElement('input');
      input.type = isEncryptMasked ? 'password' : 'text';
      input.className = 'tile-input';
      input.autocomplete = 'off';
      input.spellcheck = false;
      input.dataset.index = i;
      input.placeholder = 'word';
      if (existingWords[i - 1]) {
        input.value = existingWords[i - 1];
      }

      const status = document.createElement('span');
      status.className = 'tile-status';

      tile.appendChild(num);
      tile.appendChild(input);
      tile.appendChild(status);
      encryptGrid.appendChild(tile);

      wireInputEvents(input, status, i);

      if (input.value) {
        validateTile(input, status);
      }
    }

    updatePhraseCounter();
  }

  function wireInputEvents(input, status, index) {
    input.addEventListener('focus', () => {
      CyberSound.slot();
      const tile = input.closest('.word-tile');
      if (tile) tile.classList.add('focused');
      showSuggestionsForInput(input);
    });

    input.addEventListener('blur', () => {
      const tile = input.closest('.word-tile');
      if (tile) tile.classList.remove('focused');
      setTimeout(hideSuggestions, 180);
    });

    input.addEventListener('input', () => {
      CyberSound.type();
      validateTile(input, status);
      showSuggestionsForInput(input);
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
    status.className = 'tile-status';
    if (!val) return;

    if (bip39Set.size > 0) {
      if (bip39Set.has(val)) {
        status.classList.add('valid');
      } else {
        status.classList.add('invalid');
      }
    }
  }

  function updatePhraseCounter() {
    const inputs = encryptGrid.querySelectorAll('.tile-input');
    let filled = 0;
    let valid = 0;

    inputs.forEach((inp) => {
      const v = inp.value.trim().toLowerCase();
      if (v) {
        filled++;
        if (bip39Set.has(v)) valid++;
      }
    });

    if (phraseStatus) {
      if (filled === currentSeedType && valid === currentSeedType) {
        phraseStatus.textContent = `${valid}/${currentSeedType} VALID WORDS`;
        phraseStatus.style.color = 'var(--text-primary)';
      } else if (filled === currentSeedType) {
        phraseStatus.textContent = `${valid}/${currentSeedType} WORDS (CHECK SPELLING)`;
        phraseStatus.style.color = 'var(--text-secondary)';
      } else {
        phraseStatus.textContent = `${filled}/${currentSeedType} WORDS`;
        phraseStatus.style.color = 'var(--text-secondary)';
      }
    }
  }

  // -------------------------------------------------------------------------
  // Autocomplete Suggestions
  // -------------------------------------------------------------------------
  function showSuggestionsForInput(input) {
    const val = input.value.trim().toLowerCase();
    if (!val || val.length < 2) {
      hideSuggestions();
      return;
    }

    const matches = bip39Words.filter((w) => w.startsWith(val)).slice(0, 6);
    if (matches.length === 0) {
      hideSuggestions();
      return;
    }

    renderSuggestions(input, matches);
  }

  function renderSuggestions(input, matches) {
    const tile = input.closest('.word-tile');
    if (!tile) return;

    dropdown.innerHTML = '';
    matches.forEach((word) => {
      const item = document.createElement('div');
      item.className = 'autocomplete-item';
      item.textContent = word;
      item.addEventListener('mousedown', (e) => {
        e.preventDefault();
        CyberSound.success();
        applySuggestion(input, word);
      });
      dropdown.appendChild(item);
    });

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

    const currIdx = parseInt(input.dataset.index, 10);
    focusTile(currIdx + 1);
  }

  function handleKeydown(e, input, index) {
    const isDropdownVisible = dropdown.style.display === 'block';
    const items = dropdown.querySelectorAll('.autocomplete-item');
    let selIdx = Array.from(items).findIndex((el) => el.classList.contains('selected'));

    if (e.key === 'ArrowDown' && isDropdownVisible) {
      e.preventDefault();
      CyberSound.click();
      if (items.length) {
        if (selIdx >= 0) items[selIdx].classList.remove('selected');
        selIdx = (selIdx + 1) % items.length;
        items[selIdx].classList.add('selected');
      }
      return;
    }

    if (e.key === 'ArrowUp' && isDropdownVisible) {
      e.preventDefault();
      CyberSound.click();
      if (items.length) {
        if (selIdx >= 0) items[selIdx].classList.remove('selected');
        selIdx = (selIdx - 1 + items.length) % items.length;
        items[selIdx].classList.add('selected');
      }
      return;
    }

    if (e.key === 'Tab' || e.key === 'Enter' || e.key === ' ') {
      if (isDropdownVisible && selIdx >= 0 && items[selIdx]) {
        e.preventDefault();
        CyberSound.success();
        applySuggestion(input, items[selIdx].textContent);
        return;
      } else {
        const val = input.value.trim().toLowerCase();
        const matches = bip39Words.filter((w) => w.startsWith(val));
        if (matches.length > 0) {
          e.preventDefault();
          CyberSound.success();
          applySuggestion(input, matches[0]);
          return;
        } else if (val) {
          e.preventDefault();
          CyberSound.slot();
          focusTile(index + 1);
          return;
        }
      }
    }

    if (e.key === 'Backspace' && !input.value) {
      e.preventDefault();
      CyberSound.type();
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
  // Smart Paste Detection
  // -------------------------------------------------------------------------
  function handlePasteEvent(e, targetIndex) {
    const clipboardText = (e.clipboardData || window.clipboardData).getData('text');
    if (!clipboardText) return;

    const words = parsePastedWords(clipboardText);
    if (words.length === 12 || words.length === 24) {
      e.preventDefault();
      CyberSound.copy();
      applyPastedPhrase(words);
    } else if (words.length > 1) {
      e.preventDefault();
      CyberSound.copy();
      fillFromIndex(targetIndex, words);
    }
  }

  function parsePastedWords(text) {
    if (!text) return [];
    let cleaned = text.replace(/["',\[\]\{\}\(\);]/g, ' ');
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
      showToast(`DETECTED ${len}-WORD SEED PHRASE`);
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
  }

  // -------------------------------------------------------------------------
  // Button Event Listeners
  // -------------------------------------------------------------------------
  function setupEvents() {
    btn12.addEventListener('click', () => {
      CyberSound.slot();
      setSeedType(12);
    });

    btn24.addEventListener('click', () => {
      CyberSound.slot();
      setSeedType(24);
    });

    btnCopyPhrase.addEventListener('click', () => {
      CyberSound.copy();
      const words = getEnteredWords();
      if (words.length === 0) {
        showToast('SEED GRID IS EMPTY');
        return;
      }
      navigator.clipboard.writeText(words.join(' ')).then(() => {
        showToast(`COPIED ${words.length} WORDS TO CLIPBOARD`);
      });
    });

    btnPastePhrase.addEventListener('click', async () => {
      CyberSound.click();
      try {
        const text = await navigator.clipboard.readText();
        const words = parsePastedWords(text);
        if (words.length === 12 || words.length === 24) {
          CyberSound.copy();
          applyPastedPhrase(words);
        } else if (words.length > 0) {
          CyberSound.copy();
          fillFromIndex(1, words);
          showToast(`PASTED ${words.length} WORDS`);
        } else {
          showToast('CLIPBOARD HAS NO VALID WORDS');
        }
      } catch (err) {
        showToast('CANNOT READ CLIPBOARD');
      }
    });

    btnClearPhrase.addEventListener('click', () => {
      CyberSound.click();
      const inputs = encryptGrid.querySelectorAll('.tile-input');
      inputs.forEach((inp) => {
        inp.value = '';
        const tile = inp.closest('.word-tile');
        const st = tile ? tile.querySelector('.tile-status') : null;
        if (st) validateTile(inp, st);
      });
      updatePhraseCounter();
      showToast('SEED GRID CLEARED');
    });

    btnMaskPhrase.addEventListener('click', () => {
      CyberSound.click();
      isEncryptMasked = !isEncryptMasked;
      const inputs = encryptGrid.querySelectorAll('.tile-input');
      inputs.forEach((inp) => {
        inp.type = isEncryptMasked ? 'password' : 'text';
      });
      btnMaskPhrase.innerHTML = isEncryptMasked
        ? `${ICONS.eye} <span class="mask-label">REVEAL</span>`
        : `${ICONS.eyeOff} <span class="mask-label">HIDE</span>`;
    });

    pwdEncryptToggle.addEventListener('click', () => {
      CyberSound.click();
      const isPwd = pwdEncrypt.type === 'password';
      pwdEncrypt.type = isPwd ? 'text' : 'password';
      pwdEncryptToggle.innerHTML = isPwd ? ICONS.lock : ICONS.eye;
    });

    pwdDecryptToggle.addEventListener('click', () => {
      CyberSound.click();
      const isPwd = pwdDecrypt.type === 'password';
      pwdDecrypt.type = isPwd ? 'text' : 'password';
      pwdDecryptToggle.innerHTML = isPwd ? ICONS.lock : ICONS.eye;
    });

    if (btnOpenFolder) {
      btnOpenFolder.addEventListener('click', () => {
        CyberSound.click();
        if (lastSavedPath) {
          fetch('/api/reveal-folder', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ path: lastSavedPath })
          });
        }
      });
    }

    btnSubmitEncrypt.addEventListener('click', handleEncryptSubmit);

    dropzone.addEventListener('click', async () => {
      CyberSound.click();
      try {
        const res = await fetch('/api/select-vault-file', { method: 'POST' });
        const data = await res.json();
        if (data && data.success && data.file_path) {
          CyberSound.success();
          selectedFilePath = data.file_path;
          selectedFile = null;
          dropzoneText.textContent = `${data.filename} (${(data.size_bytes / 1024).toFixed(1)} KB)`;
          showToast(`LOADED: ${data.filename}`);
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

    btnSubmitDecrypt.addEventListener('click', handleDecryptSubmit);

    btnCopyResult.addEventListener('click', () => {
      CyberSound.copy();
      if (decryptedWordsCache.length) {
        navigator.clipboard.writeText(decryptedWordsCache.join(' ')).then(() => {
          showToast('COPIED DECRYPTED SEED PHRASE');
        });
      }
    });

    btnCopyNotes.addEventListener('click', () => {
      CyberSound.copy();
      if (decryptedNotesCache) {
        navigator.clipboard.writeText(decryptedNotesCache).then(() => {
          showToast('COPIED NOTES TO CLIPBOARD');
        });
      }
    });

    btnMaskResult.addEventListener('click', () => {
      CyberSound.click();
      isDecryptMasked = !isDecryptMasked;
      renderDecryptedGrid(decryptedWordsCache, isDecryptMasked);
      btnMaskResult.innerHTML = isDecryptMasked
        ? `${ICONS.eye} <span class="mask-label">REVEAL</span>`
        : `${ICONS.eyeOff} <span class="mask-label">HIDE</span>`;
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
    CyberSound.click();
    const words = getEnteredWords();
    if (words.length !== currentSeedType) {
      CyberSound.error();
      showToast(`ENTER ALL ${currentSeedType} WORDS`);
      return;
    }

    const invalid = words.find((w) => !bip39Set.has(w));
    if (invalid) {
      CyberSound.error();
      showToast(`"${invalid.toUpperCase()}" NOT IN BIP-39 LIST`);
      return;
    }

    const password = pwdEncrypt.value;
    if (!password) {
      CyberSound.error();
      showToast('MASTER PASSWORD CANNOT BE EMPTY');
      return;
    }

    const magic = magicEncrypt.value.trim();
    if (!magic || !/^\d+$/.test(magic)) {
      CyberSound.error();
      showToast('MAGIC NUMBER MUST BE AN INTEGER');
      return;
    }

    btnSubmitEncrypt.disabled = true;
    btnSubmitEncrypt.textContent = 'CHOOSE LOCATION & ENCRYPTING...';
    CyberSound.lock();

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
        showToast('SAVE CANCELLED');
        return;
      }

      lastSavedPath = data.saved_path;
      if (saveSuccessPath) {
        saveSuccessPath.textContent = data.saved_path || data.filename;
      }
      if (saveSuccessBox) {
        saveSuccessBox.style.display = 'block';
      }

      CyberSound.success();
      showToast(`VAULT SAVED: ${data.filename}`);
    } catch (e) {
      CyberSound.error();
      showToast(`ENCRYPTION ERROR: ${e.message}`);
    } finally {
      btnSubmitEncrypt.disabled = false;
      btnSubmitEncrypt.textContent = 'ENCRYPT & SAVE VAULT (.XXXX)';
    }
  }

  // -------------------------------------------------------------------------
  // Decrypt Flow
  // -------------------------------------------------------------------------
  function handleFileSelected(file) {
    if (!file.name.endsWith('.xxxx')) {
      CyberSound.error();
      showToast('MUST BE A .XXXX VAULT FILE');
      return;
    }
    CyberSound.success();
    selectedFile = file;
    selectedFilePath = null;
    dropzoneText.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
    showToast(`FILE SELECTED: ${file.name}`);
  }

  async function handleDecryptSubmit() {
    CyberSound.click();
    if (!selectedFile && !selectedFilePath) {
      CyberSound.error();
      showToast('PLEASE SELECT A .XXXX VAULT FILE');
      return;
    }

    const password = pwdDecrypt.value;
    if (!password) {
      CyberSound.error();
      showToast('ENTER MASTER PASSWORD');
      return;
    }

    const magic = magicDecrypt.value.trim();
    if (!magic || !/^\d+$/.test(magic)) {
      CyberSound.error();
      showToast('MAGIC NUMBER MUST BE AN INTEGER');
      return;
    }

    btnSubmitDecrypt.disabled = true;
    btnSubmitDecrypt.textContent = 'DECRYPTING VAULT...';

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
      resultCard.style.display = 'block';

      CyberSound.unlock();
      showToast('VAULT DECRYPTED SUCCESSFULLY');
    } catch (e) {
      CyberSound.error();
      resultCard.style.display = 'none';
      showToast(`AUTHENTICATION FAILED: ${e.message}`);
    } finally {
      btnSubmitDecrypt.disabled = false;
      btnSubmitDecrypt.textContent = 'DECRYPT VAULT';
    }
  }

  function renderDecryptedGrid(words, masked) {
    decryptGrid.innerHTML = '';
    words.forEach((w, idx) => {
      const tile = document.createElement('div');
      tile.className = 'word-tile';

      const num = document.createElement('span');
      num.className = 'tile-number';
      num.textContent = `${String(idx + 1).padStart(2, '0')}.`;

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
