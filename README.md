# GANDHARWA: AI Gamelan Synthesizer

**Gandharwa** is a generative audio system that creates endless, evolving Gamelan-inspired music using algorithmic composition and real-time audio synthesis (SoX).

## Features
- **Generative Composition**: Uses Markov Chains and Euclidean Rhythms to create non-repetitive melodies.
- **Hybrid Synthesis**: Combines physical modeling (Pluck/Sine) with real samples (Gong).
- **Cinematic Sound**: Built-in FX chain (Chorus, Echo, Reverb, Sidechain Pumping) for studio-quality output.
- **Live Coding / Jamming**: Interactive CLI to change genres and moods on the fly.
- **Narrative Engine**: "Forest" and "Ocean" modes that adapt the music's tempo and texture.

## Installation

### Prerequisites
1.  **Python 3.10+**
2.  **SoX (Sound eXchange)**: Included in `sox_install/` (Windows). 
    - *Note: The system automatically adds this to PATH at runtime.*

### Setup
No extra PIP packages are required for the core engine. It uses standard libraries (`subprocess`, `threading`, `random`).

## Usage

### Running the Synthesizer
Open a terminal in the project folder and run:
```bash
python gandharwa_core.py
```

### Interactive Commands
Once running, you will see the `gw>>` prompt.
- `start [Genre]`: Begin session. Genres: `Pop-Ethnic`, `Lo-fi-Ethnic`, `Cinematic`.
  - Flags: `--forest` (slower, nature vibe), `--ocean` (ambient, drone heavy).
  - Example: `start Pop-Ethnic --forest`
- `stop`: Stop the session gracefully (fade out).
- `[Text]`: Type any sentence to convert it into a musical motif based on the text structure.
  - Example: `aku sayang kamu` -> Generates a specific melody pattern.
- `exit`: Quit the application.

## Configuration logic
The file `gandharwa_config.py` contains all musical data. You can edit this file to change:
- **Scales**: `slendro`, `pelog`.
- **Genres**: BPM and Instrument settings.
- **Motifs**: Pre-defined melodic patterns (e.g., `Sekaten`, `Suling`).

## Design Architecture
- **Core**: `gandharwa_core.py` (Main Logic & Audio Engine Wrapper)
- **Config**: `gandharwa_config.py` (Musical Database)
- **Assets**: `samples/` (WAV files for hybrid synthesis)
- **Engine**: `sox_install/` (Portable SoX binary)

---
*Created by Thoriq & Antigravity (2026)*
