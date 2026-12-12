import json
from pathlib import Path
from statistics import mean

folder = Path("results/gtzan")

tracks = json.loads((folder / "tracks.json").read_text())
errors = json.loads((folder / "errors.json").read_text())
genres = json.loads((folder / "genre_summary.json").read_text())

tempos = [
    t["tempo_bpm"] for t in tracks
    if t["tempo_bpm"] is not None
]

print("\n===== RESEARCH RESULTS =====")

print("Tracks analysed:", len(tracks))
print("Genres analysed:", len(genres))
print("Failed tracks:", len(errors))

print(f"Processing success rate: "
      f"{100 * len(tracks) / (len(tracks) + len(errors)):.2f}%")

print(f"Tempo estimation coverage: "
      f"{100 * len(tempos) / len(tracks):.2f}%")

if tempos:
    print(f"Average tempo: {mean(tempos):.2f} BPM")
    print(f"Minimum tempo: {min(tempos):.2f} BPM")
    print(f"Maximum tempo: {max(tempos):.2f} BPM")

print(f"Average rhythmic periodicity: "
      f"{mean(t['periodicity'] for t in tracks):.4f}")

print(f"Average onset rate: "
      f"{mean(t['onsets_per_second'] for t in tracks):.2f}")

print("\n===== RESULTS BY GENRE =====")

for g in genres:
    print(
        f"{g['genre']}: "
        f"{g['tracks']} tracks | "
        f"Mean BPM: {g['mean_tempo_bpm']} | "
        f"Onsets/sec: {g['mean_onsets_per_second']}"
    )

benchmark = Path("results/demo/benchmark.json")

if benchmark.exists():
    b = json.loads(benchmark.read_text())

    print("\n===== SYNTHETIC BENCHMARK =====")
    print("Test tracks:", b["tracks"])
    print(f"Tempo accuracy within 5% tolerance: "
          f"{b['within_5_percent'] * 100:.2f}%")
    print(f"Mean absolute tempo error: "
          f"{b['tempo_mae_bpm']:.2f} BPM")