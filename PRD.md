# PRD: `wallnote` — Tiny Corner Notes for Your Windows Wallpaper

---

## 1. Purpose

A simple Python-based CLI tool that overlays small pixel-font notes onto the corners of a user's **Windows desktop wallpaper**. These notes are baked into the wallpaper image file and persist visually, without requiring any background processes or GUI widgets.

---

## 2. Problem Statement

Sticky notes and third-party apps are intrusive, float above windows, and require constant management. There’s no lightweight, elegant way to add **persistent corner notes** on Windows — especially ones that don’t feel like productivity spam.

---

## 3. Goals

### ✅ Functional Goals
- Run entirely from the command line
- Let users add notes to any screen corner (`top-left`, `top-right`, `bottom-left`, `bottom-right`)
- Stack multiple notes per corner
- Save notes in a small pixel-style font
- Bake modified image and set it as the active wallpaper
- Restore original wallpaper from backup

### ✅ Technical Goals
- Implement in Python
- Use only Windows-compatible codepaths
- Use Pillow for image/text rendering
- Use `ctypes.windll.user32.SystemParametersInfoW` to set wallpaper
- Save app state locally using JSON and preserve original wallpaper
- Output images in `.bmp` format for Windows compatibility

---

## 4. Non-Goals

- No cross-platform support (for now)
- No GUI interface
- No font styling or layout customization
- No dynamic overlays, widgets, or live services

---

## 5. Core Features

| Command              | Description |
|----------------------|-------------|
| `add`                | Add a note to a specified corner |
| `remove`             | Remove a note by ID or content match |
| `list`               | List all current notes |
| `apply`              | Render notes onto wallpaper and set it |
| `restore`            | Restore the original wallpaper image |

---

## 6. Usage Examples

```bash
# Add a goal for the day
wallnote add "Ship feature X" --corner bottom-right

# Remove a note
wallnote remove --id 1

# Bake and apply the wallpaper
wallnote apply

# Reset to the original
wallnote restore
````

---

## 7. Technical Overview

### Language

* Python 3.10+

### Dependencies

* `Pillow` (image manipulation)
* `typer` or `argparse` (CLI parser)
* `ctypes` (for wallpaper setting via WinAPI)
* `os`, `json`, `pathlib` (standard Python)

### File Structure

```
%APPDATA%\wallnote\
├── original_wallpaper.bmp     # Saved original image
├── modified_wallpaper.bmp     # Wallpaper with notes applied
└── state.json                 # Stores note text and corner
```

### Font

* Embedded bitmap font (e.g., `Pixel Operator`, `TinyUnicode`, `.ttf`)
* Use Pillow's `ImageFont.truetype()` for rendering
* Font should look sharp at 6–10pt size without anti-aliasing

---

## 8. Corner Layout Rules

* Margin from edges: \~30px
* Stack notes vertically with \~6px between
* Corner-specific alignment:

  * Top-left: from top to bottom
  * Bottom-left: from bottom up
  * Top-right: right-aligned, stacked down
  * Bottom-right: right-aligned, stacked up

---

## 9. Windows Integration

| Task                  | Method                                         |
| --------------------- | ---------------------------------------------- |
| Get current wallpaper | `winreg` to read registry value                |
| Set wallpaper         | `ctypes.windll.user32.SystemParametersInfoW`   |
| Wallpaper format      | `.bmp` only (required by Windows classic APIs) |

---

## 10. Success Criteria

* `wallnote add` and `wallnote apply` work end-to-end on Windows 10/11
* Notes are visible and correctly positioned
* `wallnote restore` reliably restores previous wallpaper
* Output wallpaper is accepted and applied by Windows without flicker
* Single image and metadata state file — no hidden processes or services

---

## 11. User Persona

### • Power User / Developer

Wants to see a short, ambient reminder each time they hit the desktop — IPs, focus reminders, TODOs, etc.

### • Minimalist Note-Taker

Uses their desktop wallpaper as a passive, ambient canvas — not for clutter, but for 1–2 pinned intentions or motivators.

---

## 12. Installation Strategy

* Target Python 3.10+ on Windows 10/11
* Install via:

  ```bash
  pip install wallnote
  ```
* Or ship a one-click `.exe`:

  * Bundle via `pyinstaller` or `shiv`
  * Output a \~30–60 MB `.exe` users can drop anywhere
  * No background process, no tray icon

```