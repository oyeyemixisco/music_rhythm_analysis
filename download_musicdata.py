import urllib.request
import tarfile
from pathlib import Path
from collections import defaultdict

URL = (
    "https://huggingface.co/datasets/marsyas/gtzan/"
    "resolve/main/data/genres.tar.gz"
)

TRACKS_PER_GENRE = 10

GENRES = {
    "blues", "classical", "country", "disco",
    "hiphop", "jazz", "metal", "pop", "reggae", "rock"
}

OUTPUT = Path("data/genres_original")
counts = defaultdict(int)

OUTPUT.mkdir(parents=True, exist_ok=True)

print("Streaming GTZAN archive...")

with urllib.request.urlopen(URL, timeout=120) as response:
    with tarfile.open(fileobj=response, mode="r|gz") as archive:

        for member in archive:

            if not member.isfile():
                continue

            path = Path(member.name)
            if path.name.startswith("."):
                continue

            if path.suffix.lower() not in {".wav", ".au"}:
                continue

            genre = path.parent.name.lower()

            if genre not in GENRES:
                continue

            if counts[genre] >= TRACKS_PER_GENRE:
                continue

            folder = OUTPUT / genre
            folder.mkdir(parents=True, exist_ok=True)

            audio = archive.extractfile(member)

            if audio is None:
                continue

            destination = folder / path.name

            with open(destination, "wb") as file:
                file.write(audio.read())

            counts[genre] += 1

            print(
                f"Saved: {destination} "
                f"({counts[genre]}/{TRACKS_PER_GENRE})"
            )

            if all(
                counts[g] >= TRACKS_PER_GENRE
                for g in GENRES
            ):
                break

print("\nDownload summary:")

for genre in sorted(GENRES):
    print(f"{genre}: {counts[genre]} tracks")

print(f"\nTotal tracks: {sum(counts.values())}/100")