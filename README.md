# Music Rhythm and Audio Feature Analysis

A small research prototype for analysing rhythm and acoustic features of music. It accepts a single audio file or recursively scans a directory of genre-labelled audio files. It produces CSV and JSON exports, per-track plots, a group summary and a standalone HTML dashboard.

## Quick start

Python 3.10+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

Open `results/demo/index.html` in a browser. The demo creates ten original synthetic percussion tracks with five known tempos and two noise levels. No external data or API key is required.

## Analyse your music or GTZAN

```bash
python rhythm.py path/to/audio.wav --out results/single
python rhythm.py path/to/genres_original --out results/gtzan
```

Supported extensions for directory scans: WAV, FLAC, AU, OGG (decoder support depends on libsndfile). Directory labels are taken from each file's immediate parent. The [GTZAN dataset](https://marsyas.info/downloads/datasets.html) is not bundled. Obtain it separately under the applicable terms. Its known duplicates and labelling issues should be considered when interpreting results. The software does not train a genre classifier.

## Method

1. Convert audio to mono and resample to 22.05 kHz.
2. Calculate STFT magnitude, positive log-spectral flux and peak-based onset estimates.
3. Estimate tempo by finding the strongest autocorrelation peak between 55 and 200 BPM. Abstain on weak periodicity.
4. Estimate beat phase and produce a periodic beat grid. This is not a dynamic beat tracker.
5. Calculate onset density, power-weighted spectral centroid and RMS amplitude.
6. Export track and group summaries and visualisations.

## Reproducible results

The included synthetic benchmark (seed 42, 10 tracks) estimated tempo on all 10 tracks, with a mean absolute tempo error of 18.30 BPM and 80% of tracks within 5% of the reference tempo. See `results/demo/benchmark.json` for ground truth and `tracks.csv` for individual predictions. Four automated tests passed in the development environment.

These are synthetic results, not GTZAN results. The autocorrelation method can confuse metrical subdivisions with the actual beat, especially when competing periods are strong. A natural-music evaluation should compare this baseline with a library beat tracker and use human-annotated beat references (GTZAN genre labels alone do not provide reference beats). Tempo errors, octave-tolerant accuracy and beat F1 are appropriate extensions. No beat F1 is reported here.

## Repository contents

- `rhythm.py`: analysis, plots, exports and command-line interface
- `demo.py`: synthetic benchmark generation and evaluation
- `tests/`: automated tests
- `results/demo/`: executed benchmark and report
- `.github/workflows/tests.yml`: CI configuration (runs after upload)

## Research relevance

This prototype supports exploratory rhythm analysis as a foundation for studying relationships between audio features and human movement. It does not measure human movement or establish effects of AI-generated music. Those questions require paired movement and audio observations.
