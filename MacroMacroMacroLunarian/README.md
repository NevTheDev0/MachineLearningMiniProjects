# MacroMacroMacroLunarian

Day 12/30 of LARP — Learning AI through Real Projects

I spent 4 hours coding because I didn't want to spend 250 Robux.

I had 43,662 rerolls in Grand Piece Online, a 0.1% chance of rolling Lunarian, and absolutely zero intention of manually clicking a button for hours.

So I built my own autoroller using Python and OpenCV.

## How does it work?

The biggest problem was figuring out how to detect Lunarian without actually having a screenshot of Lunarian.

Then I realized I could just detect everything else lol.

The program recognizes the six other races using template matching and automatically rerolls them.

- Captures the race text using MSS
- Converts the image to grayscale
- Compares it against reference images using OpenCV
- Requires a similarity score of at least 0.95 for five consecutive frames
- Automatically rerolls recognized races
- Pauses and alerts the user when an unknown result persists until timeout

## Features

- Real-time computer vision
- Finite state machine
- Automatic Cyborg confirmation handling
- Configurable spin limits
- Global keyboard controls
- Automatic pause when Roblox loses focus
- Timeout protection
- Audible alerts and automatic screenshots

## Tech Stack

| Library | Purpose |
|---|---|
| OpenCV | Template matching |
| NumPy | Image processing |
| MSS | Screen capture |
| PyAutoGUI | Mouse clicks |
| PyDirectInput | Mouse movement |
| PyGetWindow | Window focus detection |
| pynput | Keyboard listeners |
| winsound | Audible alerts |

## Installation

Run these commands from the project directory on Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Controls

| Key | Action |
|---|---|
| F6 | Start or resume |
| F7 | Pause |
| F8 | Exit |

## Project Structure

- `main.py` — Application entry point
- `detector.py` — Screen capture and template matching
- `macro.py` — Automation, state management and safeguards
- `templates/` — Reference images

## Limitations

- Designed for Windows at 1920x1080 resolution.
- Coordinates may require adjustments for different displays.
- Unknown results are not guaranteed to be Lunarian.
- Lunarian alerts have been tested using simulated detections.
- Game UI updates may affect recognition accuracy.

## What I Learned

- Classical computer vision
- Template matching
- Finite state machines
- Object-oriented programming
- Dependency injection
- Event-driven programming
- Refactoring spaghetti code into slightly less spaghetti code

All of this to save 250 Robux.

Check the current game and platform rules before using automation.
