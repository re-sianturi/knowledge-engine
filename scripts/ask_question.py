#!/usr/bin/env python3
"""
Knowledge Engine — NotebookLM Question Engine

Asks questions to NotebookLM via browser automation and returns
source-grounded answers with citations.

Usage:
    python3 ask_question.py --notebook "React Docs" --question "How does useEffect work?"
    python3 ask_question.py --notebook "React Docs" --question "How does useEffect work?" --context "Building subscriptions"
    python3 ask_question.py --notebook-id XXXX --question "What is X?"
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from datetime import datetime

SKILL_DIR = Path(__file__).parent.parent
DATA_DIR = SKILL_DIR / "data"
BROWSER_STATE_DIR = DATA_DIR / "browser_state"
LIBRARY_FILE = DATA_DIR / "library.json"

NOTEBOOKLM_URL = "https://notebooklm.google.com"


def load_library() -> dict:
    """Load the notebook library."""
    if LIBRARY_FILE.exists():
        with open(LIBRARY_FILE, "r") as f:
            return json.load(f)
    return {"notebooks": {}}


def find_notebook(name_or_id: str) -> dict | None:
    """Find a notebook by name or ID."""
    library = load_library()
    
    # Try by name
    if name_or_id in library["notebooks"]:
        return library["notebooks"][name_or_id]
    
    # Try by notebook_id
    for name, nb in library["notebooks"].items():
        if nb.get("notebook_id") == name_or_id:
            return nb
    
    return None


def ask_question(notebook_name: str, question: str, context: str = "") -> dict:
    """Ask a question to NotebookLM and return the answer with citations."""
    
    # Find the notebook
    notebook = find_notebook(notebook_name)
    if not notebook:
        return {
            "success": False,
            "error": f"Notebook not found: {notebook_name}",
            "available": list(load_library()["notebooks"].keys()),
        }
    
    # Check auth
    auth_file = DATA_DIR / "auth_info.json"
    if auth_file.exists():
        with open(auth_file, "r") as f:
            auth_info = json.load(f)
        if auth_info.get("status") != "authenticated":
            return {
                "success": False,
                "error": "Not authenticated. Run: python3 auth_manager.py --setup",
            }
    
    # Build the full question with context
    full_question = question
    if context:
        full_question = f"{question}\n\nContext: {context}"
    
    try:
        from patchright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                str(BROWSER_STATE_DIR),
                headless=True,
                channel="chrome",
            )
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Navigate to the notebook
            notebook_url = notebook.get("url", f"{NOTEBOOKLM_URL}/notebook/{notebook['notebook_id']}")
            page.goto(notebook_url, wait_until="networkidle", timeout=30000)
            time.sleep(2)  # Wait for page to stabilize
            
            # Find the input field and type the question
            input_selector = 'textarea[placeholder*="Ask"], textarea[aria-label*="Ask"], [contenteditable="true"]'
            try:
                input_field = page.wait_for_selector(input_selector, timeout=10000)
            except Exception:
                # Fallback: try common selectors
                input_field = page.query_selector("textarea") or page.query_selector("[contenteditable]")
            
            if not input_field:
                browser.close()
                return {
                    "success": False,
                    "error": "Could not find input field on NotebookLM page",
                }
            
            # Type the question with realistic speed
            input_field.click()
            time.sleep(0.5)
            
            # Type character by character for realism
            for char in full_question:
                input_field.type(char, delay=50 + (hash(char) % 30))
            
            time.sleep(1)
            
            # Submit (Enter key or click send button)
            input_field.press("Enter")
            
            # Wait for response
            time.sleep(3)
            
            # Wait for the response to appear (look for response container)
            response_selector = '.response-container, .model-response, [data-message-author="model"]'
            try:
                page.wait_for_selector(response_selector, timeout=30000)
                time.sleep(2)  # Wait for response to complete
            except Exception:
                time.sleep(10)  # Fallback: just wait
            
            # Extract response text
            response_text = page.inner_text("body")
            
            # Try to extract just the latest response
            # (This is a simplified extraction - real implementation would parse the DOM more carefully)
            
            # Extract citations if available
            sources = []
            citation_elements = page.query_selector_all('[class*="citation"], [class*="source"], a[href*="source"]')
            for elem in citation_elements[:5]:
                sources.append({
                    "title": elem.inner_text()[:100],
                    "url": elem.get_attribute("href") or "",
                })
            
            browser.close()
            
            return {
                "success": True,
                "answer": response_text[-2000:] if len(response_text) > 2000 else response_text,
                "sources": sources,
                "confidence": "high" if sources else "medium",
                "notebook": notebook_name,
                "timestamp": datetime.now().isoformat(),
            }
    
    except ImportError:
        return {
            "success": False,
            "error": "patchright not installed. Run: pip install patchright && patchright install chrome",
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


def main():
    parser = argparse.ArgumentParser(description="NotebookLM Question Engine")
    parser.add_argument("--notebook", required=True, help="Notebook name or ID")
    parser.add_argument("--question", required=True, help="Question to ask")
    parser.add_argument("--context", default="", help="Additional context")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    args = parser.parse_args()
    
    result = ask_question(args.notebook, args.question, args.context)
    
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["success"]:
            print(f"Answer from '{result['notebook']}':")
            print("-" * 40)
            print(result["answer"])
            if result["sources"]:
                print("\nSources:")
                for src in result["sources"]:
                    print(f"  - {src['title']}")
                    if src["url"]:
                        print(f"    {src['url']}")
        else:
            print(f"ERROR: {result['error']}")
            if "available" in result:
                print(f"Available notebooks: {', '.join(result['available'])}")
            sys.exit(1)


if __name__ == "__main__":
    main()
