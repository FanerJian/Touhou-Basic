# Touhou Basic 3.0

[简体中文](README.md) · English · [日本語](README_JP.md)

A set of 64 melodic presets and three drum kits by **FANER** for Touhou-inspired arrangements. The Python code in this repository synthesizes every sample.

[Listen to On the Way Home](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/On-the-Way-Home.mp3) · [Hear all 67 presets](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/67-Presets.mp3) · [Hear Plus articulations](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Plus-Techniques.mp3)

## Choose one edition

| Edition | Download | Contents |
|---|---|---|
| Lite · SF2 | [165 MB](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Lite-v3.0.zip) | Smaller 22.05 kHz bank with all 67 programs |
| Basic · SF2 | [1.12 GB](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-v3.0.zip) | Full velocity layers and independent ensemble parts |
| Plus · SFZ | [Part 1](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.001) · [Part 2](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.002) · [Part 3](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Plus-v3.0.zip.003) | 2.45 GB total. Round robins, keyswitches, pedal resonance and solo transitions |

For Plus, keep all three parts together with their original names. Open `.zip.001` with 7-Zip and extract it. If you get a single ZIP, extract that too. Keep the SFZ files and the Samples folder together.

## Play the examples

- Load either SoundFont in your player and open [On-the-Way-Home.mid](On-the-Way-Home.mid). Use bank 0 for melodies and bank 128 for drums, usually on channel 10. Keep program changes enabled. The bank covers selected GM programs.
- In sfizz, load `KS-Trumpets.sfz` and play [KS-Trumpets.mid](Examples/KS-Trumpets.mid). MIDI notes 12 to 21 switch between ten trumpet sounds. Each MIDI in [Examples](Examples) has a matching SFZ.
- [67-Presets.mid](67-Presets.mid) changes presets every four seconds. The [preset list](音色表.md) includes English names, zero-based programs and filenames.

## Build

Use Python 3.12. Run `python -m pip install -r requirements.txt`, then `python -B src/build.py --format all`. Replace `all` with `lite`, `full` or `plus` to build one edition. Output goes to `rebuilt`.

[Release](https://github.com/FanerJian/Touhou-Basic/releases/tag/v3.0) · [Source and MIDI only](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/Touhou-Basic-Source-v3.0.zip) · [SHA-256](https://github.com/FanerJian/Touhou-Basic/releases/download/v3.0/SHA256SUMS.txt)

## Attribution

Touhou Basic 3.0 · FANER · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The [license](LICENSE.txt) covers the instruments, synthetic samples, code, documentation and original MIDI examples. Credit FANER and indicate changes. This independent fan project has no official affiliation with Touhou Project. It uses no official recordings or samples from commercial libraries.
