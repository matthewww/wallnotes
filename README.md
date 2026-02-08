# Wallnotes

A simple command-line tool for Windows to add, remove, and manage persistent text notes directly on your desktop wallpaper.

## Features

- Add notes to any corner of your screen.
- List all active notes.
- Remove notes by their ID.
- Apply notes to your current wallpaper.
- Restore your original wallpaper.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd wallnotes
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Add a font:**
    This tool requires a TrueType font file (`.ttf`) to render the notes. 
    - Place your desired font file in the `wallnote/` directory.
    - Rename the font file to `font.ttf`.

## Usage

The tool is run from the command line using Python.

### Add a Note

Adds a new note to a corner of the wallpaper. The default corner is the bottom-right.

```bash
python -m wallnote.main add "This is my first note!"
```

To specify a corner:
```bash
python -m wallnote.main add "Important task" --corner top-left
```

Available corners: `top-left`, `top-right`, `bottom-left`, `bottom-right`.

### List Notes

Lists all the notes you have added, along with their IDs and corner positions.

```bash
python -m wallnote.main list
```

### Remove a Note

Removes a note using its ID (which you can get from the `list` command).

```bash
python -m wallnote.main remove <note_id>
```

### Apply Changes

Renders the notes onto your current wallpaper and sets it as the new desktop background. The first time you run this, it will save a copy of your original wallpaper.

```bash
python -m wallnote.main apply
```

### Restore Original Wallpaper

Restores the wallpaper to its state before any notes were applied.

```bash
python -m wallnote.main restore
```
