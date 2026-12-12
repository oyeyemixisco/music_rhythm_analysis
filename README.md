# Music Rhythm and Audio Feature Analysis

A small research prototype for analysing rhythm and acoustic features of music. It accepts a single audio file or recursively scans a directory of genre-labelled audio files. It produces CSV and JSON exports, per-track plots, a group summary and a standalone HTML dashboard.

<img width="3584" height="2240" alt="image" src="https://github.com/user-attachments/assets/975784c7-110e-48fd-bdef-920e6d930650" />

SIgnal
<img width="3584" height="2240" alt="image" src="https://github.com/user-attachments/assets/5634bc05-83e6-420a-a5cd-507603e44993" />



## Quick start

Python 3.10+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

Open `results/demo/index.html` in a browser. 

## Analyse your music or use GTZAN datatset

```bash
python rhythm.py path/to/audio.wav --out results/single
python rhythm.py path/to/genres_original --out results/gtzan
```

Supported extensions for directory scans: WAV, FLAC, AU, OGG (decoder support depends on libsndfile). Directory labels are taken from each file's immediate parent. The [GTZAN dataset](https://marsyas.info/downloads/datasets.html) is not bundled.

## Method

1. Convert audio to mono and resample to 22.05 kHz.
2. Calculate STFT magnitude, positive log-spectral flux and peak-based onset estimates.
3. Estimate tempo by finding the strongest autocorrelation peak between 55 and 200 BPM. Abstain on weak periodicity.
4. Estimate beat phase and produce a periodic beat grid. This is not a dynamic beat tracker.
5. Calculate onset density, power-weighted spectral centroid and RMS amplitude.
6. Export track and group summaries and visualisations.

## Research relevance

This prototype supports exploratory rhythm analysis as a foundation for studying relationships between audio features and human movement. It does not measure human movement or establish effects of AI-generated music. Those questions require paired movement and audio observations.
