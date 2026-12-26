# colours-of-noise 🎵

A lightweight standalone desktop noise machine for focus, studies, work, and sleep. Generates White, Pink, and Brown noise — refined from raw waveforms — continuously in real time.

---

## Table of Contents

1. [Project Objectives](#project-objectives)
2. [How It Works](#how-it-works)
3. [Project Structure](#project-structure)
4. [Installation & Usage](#installation--usage)
5. [Features](#features)
6. [Problems Faced & Solutions](#problems-faced--solutions)
7. [Testing](#testing)
8. [What We Learnt](#what-we-learnt)
9. [Future Improvements](#future-improvements)
10. [License](#license)

---

## Project Objectives

Build a simple, reliable, desktop noise generator that:

- Produces **White**, **Pink**, and **Brown** noise in real time.
- Lets the user **blend** all three noise types with adjustable weights.
- Provides **volume** control and a **countdown timer** with fade-out.
- Lets the user **save, load, and delete presets** of their favourite mixes.
- Stops audio **immediately when the application window is closed** (no orphaned audio threads).
- Provides **keyboard shortcuts** (`Ctrl+Space` to toggle play/stop) for quick control.
- Is packaged as a single, dependency-light Python desktop app with no external audio hardware required for testing.

---

## How It Works

### Audio generation (`sound_engine/wave_generator.py`)

- **White noise**: Gaussian random samples, normalised to a low target amplitude.
- **Pink noise**: Gaussian steps filtered by `1/sqrt(f)` in the frequency domain (equal energy per octave).
- **Brown noise**: Gaussian steps filtered by `1/f` in the frequency domain (more low-end energy).
- All waveforms are normalised so they do not clip (`max |amplitude| <= 1.0`).

### Audio streaming (`sound_engine/sound_generator.py`)

- `NoisePlayer` owns a background daemon thread that runs a `sounddevice.OutputStream` callback.
- Each callback pulls the next chunk from the pre-generated white/pink/brown loops, applies the current blend weights and volume, mixes them, and writes to the output device.
- A `threading.Lock` guards shared state (weights, volume, timer) so the real-time audio callback and the UI thread never read/write inconsistently.
- Timer with fade-out: in the final seconds before expiry, volume ramps down to zero so the noise does not cut abruptly.
- Setting all three blend weights to zero silences the output entirely.

### UI (`app.py`)

- Built with **customtkinter** (modern Tkinter look-and-feel).
- Three sliders for White / Pink / Brown blend weights (0.0 – 1.0).
- Volume slider (0 – 100, mapped to a comfortable 0.0 – 0.5 range so max volume is never deafening).
- Timer slider (0 – 60 minutes). When Play is pressed with a timer set, an `MM:SS` countdown label appears, the timer slider counts down minute-by-minute, and at `00:00` the audio stops and the button resets to Play.
- Play/Stop toggle button with **`Ctrl+Space`** keyboard shortcut to toggle play/stop from anywhere in the window. Closing the window stops the audio immediately via `WM_DELETE_WINDOW`.
- Preset section: dropdown, Save, Load, Delete. Presets are persisted to `presets.json` on disk.

### Configuration (`config.py`)

All constants (sample rate, buffer size, colours, fonts, dimensions, default weights) live in one place for easy tuning.

---

## Project Structure

```
colours-of-noise/
├── app.py                      # Entry point: builds the Tkinter Dashboard and runs mainloop
├── config.py                   # All constants, colours, fonts, defaults
├── requirements.txt            # Python dependencies
├── README.md
├── sound_engine/
│   ├── __init__.py
│   ├── wave_generator.py       # Raw numpy signal generation (white/pink/brown)
│   └── sound_generator.py      # NoisePlayer: streaming, blending, timer, thread safety
├── utils/
│   ├── __init__.py
│   ├── ux_controls.py          # Reusable widget builders (dividers, labels, sliders)
│   └── preset_manager.py       # JSON preset save / load / delete
└── tests/
    ├── conftest.py             # Pytest fixtures (temp presets file, max_presets override)
    ├── test_wave_generator.py  # Noise generation tests (9 tests)
    ├── test_sound_generator.py # NoisePlayer tests (7 tests)
    └── test_preset_manager.py  # Preset persistence tests (8 tests)
```

---

## Installation & Usage

### Requirements

- Python 3.10+
- `pip install -r requirements.txt`

Dependencies:
- `numpy` — signal generation
- `sounddevice` — real-time audio output
- `customtkinter` — desktop UI
- `pytest` — test suite

### Run the app

```bash
git clone https://github.com/Mahraan24/colours-of-noise.git
cd colours-of-noise
pip install -r requirements.txt
python app.py
```

### Using the app

1. Move the **White / Pink / Brown** sliders to mix your noise.
2. Adjust **Volume** (0 – 100; 100 maps to a comfortable max volume, never deafening).
3. Set a **Timer** in minutes (optional).
4. Press **PLAY** — or press **`Ctrl+Space`** — to start; the countdown shows if a timer is set.
5. Press **STOP** — or press **`Ctrl+Space`** again — to silence immediately.
6. Click **Save Preset** to store the current mix to disk; pick it from the dropdown later and click **Load**.
7. **Close the window** — audio stops automatically.

---

## Features

| Feature | Description |
|---------|-------------|
| Three noise types | White, Pink, Brown generated in real time |
| Blend sliders | Independent 0.0–1.0 weights for each noise type |
| Volume control | 0–100 slider mapped to a comfortable max volume |
| Timer + fade-out | Countdown in minutes; fades out at expiry instead of cutting |
| Presets | Save, load, delete mixes persisted to `presets.json` |
| Safe shutdown | Audio thread stops on window close |
| Keyboard shortcuts | `Ctrl+Space` toggles play/stop from anywhere in the window |
| Thread-safe UI/audio | Lock-protected shared state between UI and audio callback |
| Test suite | 24 automated pytest tests, no audio hardware needed |

---

## Problems Faced & Solutions

### 1. Streamlit UI kept audio playing after tab/browser close

**Problem:** The first UI version used Streamlit. Streamlit has no server-side hook for browser or tab close, so the daemon audio thread kept running indefinitely after the user closed the tab. Audio would play unattended until the server was manually stopped — unsafe and confusing for users.

**Solution:** Switched to **Tkinter (customtkinter)**, a local desktop GUI. Tkinter exposes `WM_DELETE_WINDOW`, so we register a close handler that calls `player.stop()` and `destroy()`. Audio stops reliably the moment the window closes.

### 2. Harsh / overly loud white and pink noise

**Problem:** White and Pink noise normalisation targets were too high compared to Brown, making them sound harsh and louder than expected.

**Solution:** Lowered the normalisation targets in `wave_generator.py` (White: 0.07 → 0.015; Pink: 0.09 → 0.02) so all three noise types sit at comfortable, balanced loudness levels.

### 3. Volume changes felt drastic

**Problem:** The volume slider ranged 0.0–1.0, so small movements caused large perceived jumps.

**Solution:** Restricted the volume slider to **0.0–0.5**, giving finer control over the usable loudness range.

### 4. Preset dropdown did not update after save/delete

**Problem:** After saving a new preset, the name did not appear in the dropdown. After deleting, the old name remained selectable.

**Solution:** Rebuild the dropdown values with `configure(values=...)` and explicitly `set(name)` to the newly saved preset, so the UI stays in sync with `presets.json`.

### 5. Preset values did not update the sliders/value labels

**Problem:** Loading a preset changed the audio blend but the slider bars and value labels stayed at their previous positions.

**Solution:** Store references to each slider frame's value label and update both `slider.set(...)` and `val_label.configure(...)` when a preset is loaded.

### 6. Timer slider did not count down visually

**Problem:** The timer countdown label existed, but the timer slider bar stayed frozen at the initial value.

**Solution:** During each countdown tick, update `slider.set(minutes_left)` and the value label so the bar visually counts down to `0 min`.

### 7. Race conditions between UI thread and audio callback

**Problem:** The audio callback reads blend weights, volume, and timer while the UI thread writes them, risking inconsistent reads.

**Solution:** Added a `threading.Lock` in `NoisePlayer`. All setters acquire the lock; the callback reads a local snapshot under the lock before mixing.

### 8. Old tests required real audio hardware

**Problem:** `tests/noise_streaming.py` played actual sound through `time.sleep`, had no assertions, and could not run in CI or without speakers.

**Solution:** Replaced with a deterministic pytest suite. `sounddevice.OutputStream` is mocked; tests assert on shapes, dtypes, RMS, clipping, weight normalisation, state transitions, and preset file behaviour. No audio hardware needed.

---

## Testing

### Test suite

24 tests across 3 modules:

- **`tests/test_wave_generator.py`** (9 tests)
  - Shape and dtype (`float32`) for white/pink/brown
  - No clipping (`max |amplitude| <= 1.0`)
  - Non-zero RMS (signal is present)
  - Three noise types are mutually different
  - Reproducible with a fixed numpy seed
  - Custom sample counts respected

- **`tests/test_sound_generator.py`** (7 tests)
  - Play/stop state machine
  - Double-play is ignored (same thread reused)
  - Blend weights normalise to sum = 1.0
  - Single-noise weights exact
  - All-zero blend silences all outputs
  - Volume and timer setters
  - Default blend is brown

- **`tests/test_preset_manager.py`** (8 tests)
  - Save/load round-trip
  - Duplicate preset rejection
  - Delete and delete-missing
  - Missing file → `{}`
  - Corrupt JSON → `{}`
  - Max-presets limit enforced

### How to run

```bash
python -m pip install pytest
python -m pytest tests/
```

Expected: **24 passed in ~1 second**.

No audio hardware, speakers, or microphone is required — `sounddevice` is mocked in the player tests.

---

## What We Learnt

- **Real-time audio + GUI threading:** Shared state between a real-time audio callback and a UI thread needs explicit locking; otherwise glitches or inconsistent reads occur.
- **Streamlit limitations:** Web-based GUIs like Streamlit lack reliable window/tab-close hooks, making them unsuitable for applications that must stop background threads (like audio) on close.
- **Audio perception:** Equal numerical amplitude does not mean equal perceived loudness across noise colours; normalisation targets must be tuned by ear.
- **Deterministic testing of audio code:** Mocking the audio backend makes tests fast, CI-friendly, and hardware-independent.
- **State synchronisation:** When programmatically changing a widget value (`slider.set()`), associated value labels do not update automatically — they must be refreshed manually.

---

## Packaging as a Standalone Installer

You can bundle the app into a single `.exe` (Windows) so users can run it without installing Python or any dependencies.

### Option 1: PyInstaller (recommended)

```bash
# Install PyInstaller
pip install pyinstaller

# Build a single-file executable
pyinstaller --onefile --windowed --name "colours-of-noise" app.py
```

- `--onefile` bundles everything into one `.exe`
- `--windowed` hides the console terminal when running
- Output goes to `dist/colours-of-noise.exe`

You can add an icon with `--icon=icon.ico`.

### Option 2: cx_Freeze

```bash
pip install cx_freeze
```

Create a `setup.py`:

```python
from cx_Freeze import setup, Executable

setup(
    name="colours-of-noise",
    version="1.0",
    description="Desktop noise machine",
    executables=[Executable("app.py", base="Win32GUI")]
)
```

Then build:

```bash
python setup.py build
```

### Notes

- The bundled `.exe` includes Python, `numpy`, `sounddevice`, `customtkinter`, and `matplotlib` — users just double-click to run.
- Test the built `.exe` on a clean machine (no Python installed) before distributing.
- `presets.json` will be created next to the `.exe` on first save.

---

## Download

Grab the standalone Windows executable from the [GitHub Releases](https://github.com/Mahraan24/colours-of-noise/releases) page:

[Download colours-of-noise.exe (v1.0.0)](https://github.com/Mahraan24/colours-of-noise/releases/latest/download/colours-of-noise.exe)

Just download and double-click — no Python or dependencies required.

---

## License

MIT
