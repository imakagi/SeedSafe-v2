#!/usr/bin/env python3
"""
SeedSafe entry point.
Clean MetaMask-inspired UI/UX for BIP-39 Cryptographic Vaults.

Usage:
    python3 main.py          # Launches desktop window (Flask + PyWebView)
    python3 main.py --web    # Launches local web server and opens in browser
    python3 main.py --tk     # Launches CustomTkinter desktop GUI
"""

import sys
import threading
import time
import webbrowser


def run_desktop():
    """Launches the clean MetaMask UI in a standalone native desktop window."""
    try:
        import webview
        from seedvault.web_app import app

        window = webview.create_window(
            "SeedSafe — BIP-39 Cryptographic Vault",
            app,
            width=680,
            height=900,
            min_size=(540, 700)
        )
        webview.start()
    except Exception as e:
        print(f"[SeedSafe] Native webview notice ({e}), launching in default browser...")
        run_browser()


def run_browser():
    """Launches local loopback Flask server and opens the default web browser."""
    from seedvault.web_app import app

    def open_tab():
        time.sleep(0.8)
        webbrowser.open("http://127.0.0.1:5000")

    t = threading.Thread(target=open_tab, daemon=True)
    t.start()
    print("SeedSafe running at http://127.0.0.1:5000 (100% local & offline)")
    app.run(host="127.0.0.1", port=5000, debug=False)


def run_tk():
    """Launches the CustomTkinter desktop interface."""
    from seedvault.gui import run
    run()


if __name__ == "__main__":
    if "--web" in sys.argv or "--browser" in sys.argv:
        run_browser()
    elif "--tk" in sys.argv or "--native" in sys.argv:
        run_tk()
    else:
        run_desktop()
