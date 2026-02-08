import typer
from pathlib import Path
import json
import os
from enum import Enum
from collections import defaultdict
import ctypes
import winreg
from PIL import Image, ImageDraw, ImageFont

APP_NAME = "wallnote"
APP_DIR = Path(os.getenv("APPDATA")) / APP_NAME
STATE_FILE = APP_DIR / "state.json"
FONT_FILE = Path(__file__).parent / "font.ttf"
ORIGINAL_WALLPAPER_FILE = APP_DIR / "original_wallpaper.bmp"
MODIFIED_WALLPAPER_FILE = APP_DIR / "modified_wallpaper.bmp"

app = typer.Typer()

class Corner(str, Enum):
    top_left = "top-left"
    top_right = "top-right"
    bottom_left = "bottom-left"
    bottom_right = "bottom-right"

def get_state():
    if not STATE_FILE.exists():
        return {"notes": []}
    return json.loads(STATE_FILE.read_text())

def save_state(state):
    APP_DIR.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=4))

@app.command()
def add(
    note: str = typer.Argument(..., help="The text of the note to add."),
    corner: Corner = typer.Option(Corner.bottom_right, help="The corner to add the note to."),
):
    """
    Add a note to a specified corner.
    """
    if not FONT_FILE.exists():
        print(f"Font file not found at {FONT_FILE}")
        print("Please add a .ttf font file to the wallnote directory and name it font.ttf")
        raise typer.Exit(1)
        
    state = get_state()
    note_id = max([n["id"] for n in state["notes"]]) + 1 if state["notes"] else 1
    state["notes"].append({"id": note_id, "text": note, "corner": corner.value})
    save_state(state)
    print(f"Added note: \"{note}\" to {corner.value}")

@app.command(name="list")
def list_notes():
    """
    List all current notes.
    """
    state = get_state()
    if not state["notes"]:
        print("No notes found.")
        return

    for note in state["notes"]:
        print(f"{note['id']}: \"{note['text']}\" ({note['corner']})")

@app.command()
def remove(
    note_id: int = typer.Argument(..., help="The ID of the note to remove."),
):
    """
    Remove a note by ID.
    """
    state = get_state()
    note_to_remove = None
    for note in state["notes"]:
        if note["id"] == note_id:
            note_to_remove = note
            break

    if not note_to_remove:
        print(f"Note with ID {note_id} not found.")
        raise typer.Exit(1)

    state["notes"].remove(note_to_remove)
    save_state(state)
    print(f"Removed note: \"{note_to_remove['text']}\"")

@app.command()
def move(
    from_corner: Corner = typer.Argument(..., help="The corner to move notes from."),
    to_corner: Corner = typer.Argument(..., help="The corner to move notes to.")
):
    """
    Move all notes from one corner to another.
    """
    state = get_state()
    notes_moved = 0
    for note in state["notes"]:
        if note["corner"] == from_corner.value:
            note["corner"] = to_corner.value
            notes_moved += 1
    
    if notes_moved > 0:
        save_state(state)
        print(f"Moved {notes_moved} notes from {from_corner.value} to {to_corner.value}.")
    else:
        print(f"No notes found in {from_corner.value}.")

def get_current_wallpaper():
    themes_path = Path(os.getenv("APPDATA")) / "Microsoft" / "Windows" / "Themes"
    transcoded_wallpaper_path = themes_path / "TranscodedWallpaper"
    if transcoded_wallpaper_path.exists():
        return str(transcoded_wallpaper_path)
    
    print("TranscodedWallpaper not found. Falling back to registry.")
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", 0, winreg.KEY_READ)
        path, _ = winreg.QueryValueEx(key, "Wallpaper")
        winreg.CloseKey(key)
        return path
    except Exception as e:
        print(f"Failed to get wallpaper from registry: {e}")
        raise typer.Exit(1)

def set_wallpaper(path):
    ctypes.windll.user32.SystemParametersInfoW(20, 0, str(path), 3)

@app.command()
def apply(
    margin_x: int = typer.Option(50, "--margin-x", help="Set a custom horizontal margin in pixels."),
    margin_y: int = typer.Option(150, "--margin-y", help="Set a custom vertical margin in pixels.")
):
    """
    Render notes onto wallpaper and set it.
    """
    current_wallpaper_path = get_current_wallpaper()
    
    img = Image.open(current_wallpaper_path).convert("RGB")

    if not ORIGINAL_WALLPAPER_FILE.exists():
        backup_img = img.copy()
        backup_img.save(ORIGINAL_WALLPAPER_FILE, "bmp")

    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(str(FONT_FILE), 24)

    state = get_state()
    notes_by_corner = defaultdict(list)
    for note in sorted(state["notes"], key=lambda n: n["id"]):
        notes_by_corner[note["corner"]].append(note["text"])

    line_spacing = 10

    for corner, texts in notes_by_corner.items():
        full_text_block = "\n".join(texts)

        align = "left"
        if corner in ["top-right", "bottom-right"]:
            align = "right"

        block_bbox = draw.textbbox((0, 0), full_text_block, font=font, spacing=line_spacing, align=align)
        block_width = block_bbox[2] - block_bbox[0]
        block_height = block_bbox[3] - block_bbox[1]

        x, y = 0, 0
        if corner == "top-left":
            x, y = margin_x, margin_y
        elif corner == "top-right":
            x = img.width - block_width - margin_x
            y = margin_y
        elif corner == "bottom-left":
            x = margin_x
            y = img.height - block_height - margin_y
        elif corner == "bottom-right":
            x = img.width - block_width - margin_x
            y = img.height - block_height - margin_y
        
        draw.text((x, y), full_text_block, font=font, fill="black", spacing=line_spacing, align=align)

    img.save(MODIFIED_WALLPAPER_FILE, "bmp")
    set_wallpaper(MODIFIED_WALLPAPER_FILE)
    print("Applied notes to wallpaper.")

@app.command()
def reset():
    """
    Resets the application state by deleting the saved wallpaper and all notes.
    """
    if ORIGINAL_WALLPAPER_FILE.exists():
        ORIGINAL_WALLPAPER_FILE.unlink()
        print("Removed saved wallpaper backup.")
    else:
        print("No saved wallpaper backup to remove.")

    state = get_state()
    state["notes"] = []
    save_state(state)
    print("Removed all notes. Run `add` and `apply` to start over.")

@app.command()
def restore():
    """
    Restore the original wallpaper image.
    """
    if not ORIGINAL_WALLPAPER_FILE.exists():
        print("No original wallpaper found. Run `apply` first to save the original wallpaper.")
        raise typer.Exit(1)

    set_wallpaper(ORIGINAL_WALLPAPER_FILE)
    print("Restored original wallpaper.")

if __name__ == "__main__":
    app()