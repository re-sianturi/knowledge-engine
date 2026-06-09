#!/usr/bin/env python3
"""
Knowledge Engine — Notebook Library Manager

Manages a local library of NotebookLM notebooks with metadata.
Provides add, remove, list, search, and smart selection.

Usage:
    python3 notebook_manager.py --add URL --name NAME [--tags TAGS] [--description DESC]
    python3 notebook_manager.py --remove NAME
    python3 notebook_manager.py --list
    python3 notebook_manager.py --search QUERY
    python3 notebook_manager.py --select QUERY  # Smart selection
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime
from difflib import SequenceMatcher

SKILL_DIR = Path(__file__).parent.parent
DATA_DIR = SKILL_DIR / "data"
LIBRARY_FILE = DATA_DIR / "library.json"


def ensure_dirs():
    """Create data directories if they don't exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_library() -> dict:
    """Load the notebook library."""
    if LIBRARY_FILE.exists():
        with open(LIBRARY_FILE, "r") as f:
            return json.load(f)
    return {"notebooks": {}, "last_updated": None}


def save_library(library: dict):
    """Save the notebook library."""
    ensure_dirs()
    library["last_updated"] = datetime.now().isoformat()
    with open(LIBRARY_FILE, "w") as f:
        json.dump(library, f, indent=2)


def add_notebook(url: str, name: str, tags: str = "", description: str = ""):
    """Add a notebook to the library."""
    library = load_library()
    
    # Extract notebook ID from URL
    notebook_id = url.split("/notebook/")[-1].split("?")[0] if "/notebook/" in url else url
    
    notebook = {
        "url": url,
        "notebook_id": notebook_id,
        "name": name,
        "tags": [t.strip().lower() for t in tags.split(",") if t.strip()],
        "description": description,
        "added_at": datetime.now().isoformat(),
        "last_used": None,
        "use_count": 0,
    }
    
    library["notebooks"][name] = notebook
    save_library(library)
    print(f"Added notebook: {name}")
    print(f"  URL: {url}")
    print(f"  Tags: {notebook['tags']}")
    print(f"  Description: {description}")


def remove_notebook(name: str):
    """Remove a notebook from the library."""
    library = load_library()
    
    if name in library["notebooks"]:
        del library["notebooks"][name]
        save_library(library)
        print(f"Removed notebook: {name}")
    else:
        print(f"Notebook not found: {name}")
        print(f"Available: {', '.join(library['notebooks'].keys())}")


def list_notebooks():
    """List all notebooks in the library."""
    library = load_library()
    
    if not library["notebooks"]:
        print("No notebooks in library. Add one with --add")
        return
    
    print(f"Notebook Library ({len(library['notebooks'])} notebooks)")
    print("=" * 60)
    
    for name, nb in library["notebooks"].items():
        print(f"\n  Name: {name}")
        print(f"  URL: {nb['url']}")
        print(f"  Tags: {', '.join(nb['tags'])}")
        print(f"  Description: {nb['description']}")
        print(f"  Added: {nb['added_at']}")
        if nb['last_used']:
            print(f"  Last used: {nb['last_used']} (used {nb['use_count']} times)")


def search_notebooks(query: str):
    """Search notebooks by query (name, tags, description)."""
    library = load_library()
    query_lower = query.lower()
    
    results = []
    for name, nb in library["notebooks"].items():
        score = 0
        
        # Name match
        if query_lower in name.lower():
            score += 3
        
        # Tag match
        for tag in nb["tags"]:
            if query_lower in tag:
                score += 2
        
        # Description match
        if query_lower in nb.get("description", "").lower():
            score += 1
        
        if score > 0:
            results.append((score, name, nb))
    
    results.sort(key=lambda x: x[0], reverse=True)
    
    if not results:
        print(f"No notebooks found for: {query}")
        return
    
    print(f"Search results for '{query}':")
    for score, name, nb in results:
        print(f"  [{score}] {name} — {nb['description'][:60]}")


def select_notebook(query: str) -> dict:
    """Smart selection: find the best notebook for a query."""
    library = load_library()
    query_lower = query.lower()
    query_words = set(query_lower.split())
    
    best_score = 0
    best_notebook = None
    best_name = None
    
    for name, nb in library["notebooks"].items():
        score = 0
        
        # Name similarity
        name_sim = SequenceMatcher(None, query_lower, name.lower()).ratio()
        score += name_sim * 3
        
        # Tag word overlap
        for tag in nb["tags"]:
            tag_words = set(tag.split())
            overlap = len(query_words & tag_words)
            score += overlap * 2
        
        # Description word overlap
        desc_words = set(nb.get("description", "").lower().split())
        overlap = len(query_words & desc_words)
        score += overlap * 1
        
        # Recency bonus (recently used notebooks get a small boost)
        if nb.get("last_used"):
            score += 0.5
        
        if score > best_score:
            best_score = score
            best_notebook = nb
            best_name = name
    
    if best_notebook:
        # Update usage stats
        best_notebook["last_used"] = datetime.now().isoformat()
        best_notebook["use_count"] = best_notebook.get("use_count", 0) + 1
        save_library(library)
        
        return {
            "name": best_name,
            "url": best_notebook["url"],
            "notebook_id": best_notebook["notebook_id"],
            "score": best_score,
        }
    
    return None


def main():
    parser = argparse.ArgumentParser(description="NotebookLM Library Manager")
    parser.add_argument("--add", metavar="URL", help="Add a notebook URL")
    parser.add_argument("--name", help="Notebook name (required with --add)")
    parser.add_argument("--tags", default="", help="Comma-separated tags")
    parser.add_argument("--description", default="", help="Notebook description")
    parser.add_argument("--remove", metavar="NAME", help="Remove a notebook")
    parser.add_argument("--list", action="store_true", help="List all notebooks")
    parser.add_argument("--search", metavar="QUERY", help="Search notebooks")
    parser.add_argument("--select", metavar="QUERY", help="Smart select notebook")
    
    args = parser.parse_args()
    
    if args.add:
        if not args.name:
            print("ERROR: --name is required with --add")
            sys.exit(1)
        add_notebook(args.add, args.name, args.tags, args.description)
    elif args.remove:
        remove_notebook(args.remove)
    elif args.list:
        list_notebooks()
    elif args.search:
        search_notebooks(args.search)
    elif args.select:
        result = select_notebook(args.select)
        if result:
            print(json.dumps(result, indent=2))
        else:
            print("No matching notebook found.")
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
