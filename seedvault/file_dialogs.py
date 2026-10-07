"""
Native OS File Dialog Utilities for SeedSafe
--------------------------------------------
Provides cross-platform native save and open file dialogs
using Zenity (GNOME/Ubuntu) and Tkinter as fallback.
"""

import os
import subprocess
import sys
from typing import Optional


def ask_save_path(default_name: str = "seedsafe_vault.xxxx") -> Optional[str]:
    """
    Opens native OS Save As dialog to choose file destination.
    Returns absolute file path or None if cancelled.
    """
    # 1. On Linux, try zenity first (native GTK dialog)
    if sys.platform.startswith("linux"):
        try:
            home = os.path.expanduser("~")
            documents = os.path.join(home, "Documents")
            start_dir = documents if os.path.isdir(documents) else home
            default_path = os.path.join(start_dir, default_name)

            cmd = [
                "zenity",
                "--file-selection",
                "--save",
                f"--filename={default_path}",
                "--file-filter=SeedSafe Vault (*.xxxx) | *.xxxx",
                "--file-filter=All Files (*.*) | *",
                "--title=Save Encrypted SeedSafe Vault"
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and res.stdout.strip():
                chosen = res.stdout.strip()
                if not chosen.endswith(".xxxx"):
                    chosen += ".xxxx"
                return chosen
            elif res.returncode != 0:
                # User cancelled dialog
                return None
        except Exception:
            pass

    # 2. Cross-platform Tkinter fallback
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        chosen = filedialog.asksaveasfilename(
            parent=root,
            initialfile=default_name,
            defaultextension=".xxxx",
            filetypes=[("SeedSafe Vault (*.xxxx)", "*.xxxx"), ("All Files", "*.*")],
            title="Save Encrypted SeedSafe Vault"
        )
        root.destroy()
        if chosen:
            if not chosen.endswith(".xxxx"):
                chosen += ".xxxx"
            return chosen
        return None
    except Exception:
        pass

    return None


def ask_open_path() -> Optional[str]:
    """
    Opens native OS Open File dialog to pick an existing .xxxx vault.
    Returns absolute file path or None if cancelled.
    """
    if sys.platform.startswith("linux"):
        try:
            cmd = [
                "zenity",
                "--file-selection",
                "--file-filter=SeedSafe Vault (*.xxxx) | *.xxxx",
                "--file-filter=All Files (*.*) | *",
                "--title=Select Encrypted SeedSafe Vault"
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip()
            elif res.returncode != 0:
                return None
        except Exception:
            pass

    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        chosen = filedialog.askopenfilename(
            parent=root,
            filetypes=[("SeedSafe Vault (*.xxxx)", "*.xxxx"), ("All Files", "*.*")],
            title="Select Encrypted SeedSafe Vault"
        )
        root.destroy()
        return chosen if chosen else None
    except Exception:
        pass

    return None


def reveal_in_file_manager(file_path: str):
    """Opens system file manager with the file or its parent folder."""
    if not file_path or not os.path.exists(file_path):
        return

    folder = os.path.dirname(os.path.abspath(file_path))
    if sys.platform.startswith("linux"):
        try:
            subprocess.Popen(["xdg-open", folder])
        except Exception:
            pass
    elif sys.platform == "darwin":
        try:
            subprocess.Popen(["open", "-R", file_path])
        except Exception:
            pass
    elif sys.platform == "win32":
        try:
            subprocess.Popen(["explorer", f"/select,{file_path}"])
        except Exception:
            pass
