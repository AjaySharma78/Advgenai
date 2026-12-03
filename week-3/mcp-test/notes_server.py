"""notes_server.py: notes about the student, kept in notes.txt next to this file, one note per line.

Five tools: save_note, read_notes, search_notes, delete_note, clear_notes.

Run it:   python notes_server.py          stdio: an app starts this file. It starts in a second (no model to load).
          python notes_server.py http     HTTP: serves http://127.0.0.1:8001/mcp
On Render (see DEPLOY.md) it serves on the internet and asks for the password MCP_TOKEN.
Note: on Render's free plan, notes.txt is wiped whenever the server restarts or sleeps."""
import os
import sys
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

load_dotenv(find_dotenv())                        # MCP_TOKEN, if you set one
NOTES = Path(__file__).parent / "notes.txt"

auth = None
if os.getenv("MCP_TOKEN"):                        # on the internet: only apps that send this password may use the tools
    auth = StaticTokenVerifier(tokens={os.getenv("MCP_TOKEN"): {"client_id": "student", "scopes": []}})
mcp = FastMCP("notes", auth=auth)


def all_notes():
    """All the saved notes, as a list (one note per line of notes.txt). Not a tool: a helper for the tools."""
    if not NOTES.exists():
        return []
    return NOTES.read_text(encoding="utf-8").splitlines()


@mcp.tool
def save_note(note: str) -> str:
    """Save one short note about the student, for example a goal or an exam date."""
    with open(NOTES, "a", encoding="utf-8") as file:
        file.write(note.replace("\n", " ") + "\n")        # one note = one line
    return "Saved."


@mcp.tool
def read_notes() -> str:
    """Read all the saved notes about the student, numbered 1, 2, 3, ..."""
    notes = all_notes()
    if not notes:
        return "No notes yet."
    lines = []
    for number, note in enumerate(notes, start=1):
        lines.append(f"{number}. {note}")
    return "\n".join(lines)


@mcp.tool
def search_notes(word: str) -> str:
    """Find the saved notes that contain a word, for example 'exam' or 'goal'."""
    lines = []
    for number, note in enumerate(all_notes(), start=1):
        if word.lower() in note.lower():                   # not case-sensitive: Exam = exam
            lines.append(f"{number}. {note}")
    if not lines:
        return f"No note contains '{word}'."
    return "\n".join(lines)


@mcp.tool
def delete_note(number: int) -> str:
    """Delete one note by its number (the number that read_notes shows)."""
    notes = all_notes()
    if number < 1 or number > len(notes):
        return f"There is no note {number}: there are {len(notes)} notes."
    removed = notes.pop(number - 1)                        # lists count from 0, our notes from 1
    NOTES.write_text("".join(note + "\n" for note in notes), encoding="utf-8")
    return f"Deleted note {number}: {removed}"


@mcp.tool
def clear_notes() -> str:
    """Delete ALL the saved notes. This cannot be undone."""
    NOTES.unlink(missing_ok=True)                          # delete the file, if it is there
    return "All notes deleted."


if __name__ == "__main__":
    if os.getenv("PORT"):                         # on Render: the internet (0.0.0.0), on the port Render gives
        mcp.run(transport="http", host="0.0.0.0", port=int(os.getenv("PORT")))
    elif "http" in sys.argv:                      # on your computer, as an HTTP server
        mcp.run(transport="http", host="127.0.0.1", port=8001)
    else:                                         # stdio: an app starts this file
        mcp.run()
