#!/usr/bin/env python3
"""
Knowledge Engine — NotebookLM Authentication Manager

Manages Google authentication state for NotebookLM browser automation.
Uses Patchright (Playwright fork) for persistent browser sessions.

Usage:
    python3 auth_manager.py --setup     # First-time auth (opens Chrome)
    python3 auth_manager.py --refresh   # Refresh expired auth
    python3 auth_manager.py --status    # Check auth status
    python3 auth_manager.py --clear     # Clear saved auth
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Data directory relative to the skill root
SKILL_DIR = Path(__file__).parent.parent
DATA_DIR = SKILL_DIR / "data"
AUTH_FILE = DATA_DIR / "auth_info.json"
BROWSER_STATE_DIR = DATA_DIR / "browser_state"

NOTEBOOKLM_URL = "https://notebooklm.google.com"


def ensure_dirs():
    """Create data directories if they don't exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    BROWSER_STATE_DIR.mkdir(parents=True, exist_ok=True)


def load_auth_info() -> dict:
    """Load saved authentication info."""
    if AUTH_FILE.exists():
        with open(AUTH_FILE, "r") as f:
            return json.load(f)
    return {"status": "not_authenticated", "last_auth": None, "last_check": None}


def save_auth_info(info: dict):
    """Save authentication info."""
    ensure_dirs()
    with open(AUTH_FILE, "w") as f:
        json.dump(info, f, indent=2)


def check_auth_status() -> dict:
    """Check if browser state has valid Google session."""
    info = load_auth_info()
    
    if not BROWSER_STATE_DIR.exists() or not any(BROWSER_STATE_DIR.iterdir()):
        info["status"] = "not_authenticated"
        info["last_check"] = datetime.now().isoformat()
        save_auth_info(info)
        return info
    
    # Try to launch browser and check session
    try:
        from patchright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                str(BROWSER_STATE_DIR),
                headless=True,
                channel="chrome",
            )
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto(NOTEBOOKLM_URL, wait_until="networkidle", timeout=30000)
            
            # Check if we're on the login page or the actual NotebookLM page
            current_url = page.url
            if "accounts.google.com" in current_url:
                info["status"] = "expired"
            else:
                info["status"] = "authenticated"
            
            info["last_check"] = datetime.now().isoformat()
            save_auth_info(info)
            browser.close()
            
    except ImportError:
        info["status"] = "error"
        info["error"] = "patchright not installed. Run: pip install patchright && patchright install chrome"
        save_auth_info(info)
    except Exception as e:
        info["status"] = "error"
        info["error"] = str(e)
        save_auth_info(info)
    
    return info


def setup_auth():
    """Open Chrome for first-time Google authentication."""
    ensure_dirs()
    
    try:
        from patchright.sync_api import sync_playwright
        
        print("Opening Chrome for Google authentication...")
        print("Please log in to your Google account in the browser window.")
        print("The browser will save your session automatically.")
        print()
        
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                str(BROWSER_STATE_DIR),
                headless=False,  # Visible for user to log in
                channel="chrome",
            )
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto(NOTEBOOKLM_URL, wait_until="networkidle")
            
            print("Browser opened. Please log in to your Google account.")
            print("Once logged in, press Enter here to continue...")
            input()
            
            # Verify auth worked
            current_url = page.url
            if "accounts.google.com" not in current_url:
                info = {
                    "status": "authenticated",
                    "last_auth": datetime.now().isoformat(),
                    "last_check": datetime.now().isoformat(),
                }
                save_auth_info(info)
                print("Authentication successful! Session saved.")
            else:
                print("Authentication may have failed. Please try again.")
            
            browser.close()
            
    except ImportError:
        print("ERROR: patchright not installed.")
        print("Install with: pip install patchright && patchright install chrome")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)


def refresh_auth():
    """Refresh expired authentication."""
    print("Refreshing authentication...")
    setup_auth()  # Same process as setup


def clear_auth():
    """Clear saved authentication state."""
    if AUTH_FILE.exists():
        AUTH_FILE.unlink()
        print("Auth info cleared.")
    
    if BROWSER_STATE_DIR.exists():
        import shutil
        shutil.rmtree(BROWSER_STATE_DIR)
        print("Browser state cleared.")
    
    print("Authentication cleared. Run --setup to re-authenticate.")


def main():
    parser = argparse.ArgumentParser(description="NotebookLM Authentication Manager")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--setup", action="store_true", help="First-time auth setup")
    group.add_argument("--refresh", action="store_true", help="Refresh expired auth")
    group.add_argument("--status", action="store_true", help="Check auth status")
    group.add_argument("--clear", action="store_true", help="Clear saved auth")
    
    args = parser.parse_args()
    
    if args.setup:
        setup_auth()
    elif args.refresh:
        refresh_auth()
    elif args.status:
        info = check_auth_status()
        print(f"Status: {info['status']}")
        if info.get("last_check"):
            print(f"Last check: {info['last_check']}")
        if info.get("last_auth"):
            print(f"Last auth: {info['last_auth']}")
        if info.get("error"):
            print(f"Error: {info['error']}")
    elif args.clear:
        clear_auth()


if __name__ == "__main__":
    main()
