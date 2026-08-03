"""
Project 5a: File Organizer Script
===================================
Learn: os module, pathlib, shutil, working with file system
Python-specific: Python is the king of automation scripts!

Run: python file_organizer.py <folder_path>
Example: python file_organizer.py ~/Downloads

This script organizes messy folders by moving files into
subfolders based on their file type (Images, Documents, etc.)
"""

import os
import shutil
import sys
from pathlib import Path
from collections import defaultdict

# File type categories (like a JS object/map)
FILE_CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".csv"},
    "Videos": {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"},
    "Code": {".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".css", ".json", ".xml", ".yaml", ".yml"},
    "Executables": {".exe", ".msi", ".bat", ".sh", ".app", ".dmg"},
}


def get_category(file_extension):
    """Get the category for a file extension."""
    ext = file_extension.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"


def organize_folder(folder_path, dry_run=True):
    """
    Organize files in a folder by type.
    dry_run=True means it only shows what it WOULD do (safe preview).
    """
    folder = Path(folder_path)

    if not folder.exists():
        print(f"Error: '{folder_path}' does not exist!")
        return

    if not folder.is_dir():
        print(f"Error: '{folder_path}' is not a directory!")
        return

    # defaultdict is like a JS object that auto-creates missing keys
    moves = defaultdict(list)

    # Path.iterdir() is like fs.readdirSync() in Node
    for item in folder.iterdir():
        if item.is_file():
            category = get_category(item.suffix)
            moves[category].append(item)

    if not moves:
        print("No files to organize!")
        return

    print(f"\n{'[DRY RUN] ' if dry_run else ''}Organizing: {folder_path}\n")
    print("-" * 50)

    total_moved = 0
    for category, files in sorted(moves.items()):
        print(f"\n{category}/ ({len(files)} files)")
        dest_folder = folder / category

        for file_path in files:
            print(f"  -> {file_path.name}")
            total_moved += 1

            if not dry_run:
                dest_folder.mkdir(exist_ok=True)
                dest = dest_folder / file_path.name

                # Handle duplicate filenames
                counter = 1
                while dest.exists():
                    stem = file_path.stem
                    dest = dest_folder / f"{stem}_{counter}{file_path.suffix}"
                    counter += 1

                shutil.move(str(file_path), str(dest))

    print(f"\n{'-' * 50}")
    print(f"Total: {total_moved} files -> {len(moves)} categories")

    if dry_run:
        print("\nThis was a DRY RUN. No files were moved.")
        print("Run with --execute to actually move files:")
        print(f"  python file_organizer.py {folder_path} --execute")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python file_organizer.py <folder_path> [--execute]")
        print("       Default is dry-run (preview only)")
        sys.exit(1)

    target_folder = sys.argv[1]
    dry_run = "--execute" not in sys.argv

    organize_folder(target_folder, dry_run=dry_run)
