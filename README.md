# KW File Manager

**GUI duplicate finder & folder organizer** — a desktop application with graphical interface.

Part of the [Kindware](https://kindware.dev) free developer tools collection.

## Features

- 🔍 **Duplicate Finder** — Find duplicate files by SHA-256 content hash
- 📁 **Folder Organizer** — Sort files into subfolders by type (Images, Documents, Code, etc.)
- 📊 **File Analyzer** — Directory statistics with file type breakdown
- 🖥️ **GUI + CLI** — Full tkinter GUI with optional command-line mode

## Screenshots

![KW File Manager](https://kindware.dev/assets/img/screenshots/1.png)

## Installation

```bash
# No external dependencies — uses Python standard library + tkinter
python kw_file_manager.py
```

**Requirements**: Python 3.10+ with tkinter (included on Windows, may need `python3-tk` on Linux)

## Usage

### GUI Mode (default)

```bash
python kw_file_manager.py
```

### CLI Mode

```bash
# Find duplicates
python kw_file_manager.py duplicates /path/to/folder

# Organize files by type
python kw_file_manager.py organize /path/to/folder
python kw_file_manager.py organize /path/to/folder --dry-run
```

## File Organization Categories

| Category | Extensions |
|----------|-----------|
| Images | .jpg, .png, .gif, .svg, .webp, .bmp, .ico |
| Documents | .pdf, .doc, .docx, .txt, .rtf, .xls, .xlsx, .csv |
| Videos | .mp4, .avi, .mkv, .mov, .wmv, .webm |
| Audio | .mp3, .wav, .flac, .aac, .ogg, .m4a |
| Archives | .zip, .rar, .7z, .tar, .gz |
| Code | .py, .js, .ts, .html, .css, .json, .rs, .go, .java |
| Executables | .exe, .msi, .dmg, .appimage, .deb |
| Other | Everything else |

## Platforms

- ✅ Windows 10+
- ✅ Linux (requires `python3-tk`)
- ✅ macOS

## License

MIT — see [LICENSE](LICENSE)

## Author

**Kindware** — [kindware.dev](https://kindware.dev)
