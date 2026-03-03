#!/usr/bin/env python3
"""
KW File Manager — GUI duplicate finder & folder organizer.

A desktop application with a graphical interface for:
  - Finding and removing duplicate files
  - Organizing folders by file type or date
  - Browsing and managing files visually

Uses tkinter (included with Python) for the GUI.

Author: Kindware (https://kindware.dev)
License: MIT
"""

import argparse
import hashlib
import os
import shutil
import sys
import threading
from collections import defaultdict
from datetime import datetime
from pathlib import Path

__version__ = "1.0.0"

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    HAS_TK = True
except ImportError:
    HAS_TK = False


# ─── Core Functions ─────────────────────────────────────────────────

def hash_file(path: Path, algorithm: str = "sha256") -> str:
    """Compute hash of a file."""
    h = hashlib.new(algorithm)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def find_duplicates(directory: Path) -> dict:
    """Find duplicate files grouped by hash."""
    size_groups = defaultdict(list)
    for root, _, files in os.walk(directory):
        for name in files:
            fp = Path(root) / name
            try:
                size = fp.stat().st_size
                if size > 0:
                    size_groups[size].append(fp)
            except (OSError, PermissionError):
                continue

    hash_groups = defaultdict(list)
    for size, paths in size_groups.items():
        if len(paths) < 2:
            continue
        for p in paths:
            try:
                h = hash_file(p)
                hash_groups[h].append(p)
            except (OSError, PermissionError):
                continue

    return {h: paths for h, paths in hash_groups.items() if len(paths) > 1}


def organize_by_type(directory: Path, dry_run: bool = False) -> list:
    """Organize files into subdirectories by extension."""
    type_map = {
        "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"},
        "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".csv"},
        "Videos": {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"},
        "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"},
        "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
        "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".yaml", ".yml",
                 ".rs", ".go", ".java", ".c", ".cpp", ".h", ".sh", ".bat", ".ps1"},
        "Executables": {".exe", ".msi", ".dmg", ".appimage", ".deb", ".rpm"},
    }

    moves = []
    for item in directory.iterdir():
        if item.is_file():
            ext = item.suffix.lower()
            dest_folder = "Other"
            for folder, exts in type_map.items():
                if ext in exts:
                    dest_folder = folder
                    break

            dest_dir = directory / dest_folder
            if not dry_run:
                dest_dir.mkdir(exist_ok=True)
                dest_path = dest_dir / item.name
                if not dest_path.exists():
                    shutil.move(str(item), str(dest_path))
            moves.append((item.name, dest_folder))

    return moves


# ─── GUI Application ───────────────────────────────────────────────

class FileManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("KW File Manager")
        self.root.geometry("900x600")
        self.root.minsize(700, 400)

        # Style
        style = ttk.Style()
        style.theme_use("clam")

        self.create_widgets()

    def create_widgets(self):
        # Top frame — directory selection
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Directory:").pack(side="left")
        self.dir_var = tk.StringVar(value=str(Path.home()))
        self.dir_entry = ttk.Entry(top, textvariable=self.dir_var, width=60)
        self.dir_entry.pack(side="left", padx=5, expand=True, fill="x")
        ttk.Button(top, text="Browse", command=self.browse_dir).pack(side="left")

        # Action buttons
        btn_frame = ttk.Frame(self.root, padding=(10, 0))
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="🔍 Find Duplicates",
                   command=self.run_find_duplicates).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="📁 Organize by Type",
                   command=self.run_organize).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="📊 Analyze",
                   command=self.run_analyze).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Clear",
                   command=self.clear_output).pack(side="right", padx=2)

        # Output area
        output_frame = ttk.Frame(self.root, padding=10)
        output_frame.pack(fill="both", expand=True)

        self.output = tk.Text(output_frame, wrap="word", font=("Consolas", 10))
        scrollbar = ttk.Scrollbar(output_frame, command=self.output.yview)
        self.output.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.output.pack(fill="both", expand=True)

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(self.root, textvariable=self.status_var,
                  relief="sunken", padding=5).pack(fill="x")

    def browse_dir(self):
        d = filedialog.askdirectory(initialdir=self.dir_var.get())
        if d:
            self.dir_var.set(d)

    def log(self, msg: str):
        self.output.insert("end", msg + "\n")
        self.output.see("end")

    def clear_output(self):
        self.output.delete("1.0", "end")

    def run_find_duplicates(self):
        directory = Path(self.dir_var.get())
        if not directory.is_dir():
            messagebox.showerror("Error", f"Not a valid directory: {directory}")
            return

        self.status_var.set("Scanning for duplicates...")
        self.clear_output()

        def scan():
            dupes = find_duplicates(directory)
            if not dupes:
                self.log("✅ No duplicates found!")
            else:
                total = sum(len(p) - 1 for p in dupes.values())
                self.log(f"🔴 Found {total} duplicate files in {len(dupes)} groups:\n")
                for h, paths in dupes.items():
                    size = paths[0].stat().st_size
                    self.log(f"  [{h[:12]}...] ({size:,} bytes) × {len(paths)} copies:")
                    for i, p in enumerate(paths):
                        marker = "KEEP" if i == 0 else "DUP "
                        self.log(f"    {marker} {p}")
                    self.log("")
            self.status_var.set("Done")

        threading.Thread(target=scan, daemon=True).start()

    def run_organize(self):
        directory = Path(self.dir_var.get())
        if not directory.is_dir():
            messagebox.showerror("Error", f"Not a valid directory: {directory}")
            return

        if not messagebox.askyesno("Confirm",
                                    f"Organize files in {directory} by type?\n\n"
                                    "This will move files into subfolders."):
            return

        self.clear_output()
        self.status_var.set("Organizing files...")

        def organize():
            moves = organize_by_type(directory)
            if moves:
                self.log(f"📁 Organized {len(moves)} files:\n")
                for name, folder in moves:
                    self.log(f"  {name} → {folder}/")
            else:
                self.log("📁 No files to organize.")
            self.status_var.set("Done")

        threading.Thread(target=organize, daemon=True).start()

    def run_analyze(self):
        directory = Path(self.dir_var.get())
        if not directory.is_dir():
            messagebox.showerror("Error", f"Not a valid directory: {directory}")
            return

        self.clear_output()
        self.status_var.set("Analyzing...")

        def analyze():
            ext_stats = defaultdict(lambda: {"count": 0, "size": 0})
            total_files = 0
            total_dirs = 0
            total_size = 0

            for root, dirs, files in os.walk(directory):
                total_dirs += len(dirs)
                for name in files:
                    fp = Path(root) / name
                    try:
                        size = fp.stat().st_size
                        ext = fp.suffix.lower() or "(none)"
                        ext_stats[ext]["count"] += 1
                        ext_stats[ext]["size"] += size
                        total_files += 1
                        total_size += size
                    except (OSError, PermissionError):
                        continue

            self.log(f"📊 Analysis of {directory}\n")
            self.log(f"  Files: {total_files:,}")
            self.log(f"  Folders: {total_dirs:,}")
            self.log(f"  Total size: {total_size / 1024 / 1024:.2f} MB\n")
            self.log("  File types:")
            sorted_exts = sorted(ext_stats.items(), key=lambda x: x[1]["size"], reverse=True)
            for ext, s in sorted_exts[:20]:
                self.log(f"    {ext:<12} {s['count']:>6} files  {s['size'] / 1024:>10.1f} KB")
            self.status_var.set("Done")

        threading.Thread(target=analyze, daemon=True).start()


# ─── CLI Mode ───────────────────────────────────────────────────────

def cli_duplicates(args):
    dupes = find_duplicates(Path(args.directory))
    if not dupes:
        print("✅ No duplicates found.")
    else:
        total = sum(len(p) - 1 for p in dupes.values())
        print(f"\n🔴 Found {total} duplicate files in {len(dupes)} groups:\n")
        for h, paths in dupes.items():
            size = paths[0].stat().st_size
            print(f"  [{h[:12]}...] ({size:,} bytes):")
            for i, p in enumerate(paths):
                print(f"    {'KEEP' if i == 0 else 'DUP '} {p}")
            print()


def cli_organize(args):
    moves = organize_by_type(Path(args.directory), dry_run=args.dry_run)
    action = "Would move" if args.dry_run else "Moved"
    print(f"\n📁 {action} {len(moves)} files:\n")
    for name, folder in moves:
        print(f"  {name} → {folder}/")


def main():
    parser = argparse.ArgumentParser(
        prog="kw-file-manager",
        description="GUI duplicate finder & folder organizer.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode (no GUI)")

    subparsers = parser.add_subparsers(dest="command")

    dup_p = subparsers.add_parser("duplicates", help="Find duplicate files")
    dup_p.add_argument("directory", help="Directory to scan")

    org_p = subparsers.add_parser("organize", help="Organize files by type")
    org_p.add_argument("directory", help="Directory to organize")
    org_p.add_argument("--dry-run", action="store_true", help="Preview without moving")

    args = parser.parse_args()

    if args.command == "duplicates":
        cli_duplicates(args)
    elif args.command == "organize":
        cli_organize(args)
    elif HAS_TK and not getattr(args, 'cli', False):
        root = tk.Tk()
        FileManagerApp(root)
        root.mainloop()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
