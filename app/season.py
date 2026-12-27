"""The season recording: every choir that sang, one after another. It ends with the band alone.

One chorus is kept each time the choir changes. File names hold numbers only: the run, then who sang.
"""
import subprocess

from music import melody


def choirs(data):
    """[(run, [ids of who sang])], oldest first."""
    names = sorted(file.stem for file in (data / "season").glob("run*.mp3"))
    return [(int(run[3:]), [int(n) for n in who.split("-") if n])
            for run, _, who in (name.partition("-") for name in names)]


def whole(data):
    return data / "season" / "season.mp3"


def keep(data, run, show):
    """Add tonight's chorus, if the choir has changed."""
    singers, before = show["singers"], choirs(data)
    ids = sorted(int(s["id"][1:]) for s in singers)
    if ids == (before[-1][1] if before else []):
        return
    folder = data / "season"
    folder.mkdir(exist_ok=True)
    if len(singers) == 1:
        tracks = [singers[0]["alone"]]
    else:
        tracks = [s["refrain_parts"][part] for s, part in zip(singers, melody.parts_for(len(singers)) if singers else [])]
    tracks.append(show["band"])
    clip = folder / f"run{run:06d}-{'-'.join(map(str, ids))}.mp3"
    _ffmpeg(clip, *(word for t in tracks for word in ("-i", str(data / "audio" / t.split("/")[-1]))),
            "-filter_complex", f"amix=inputs={len(tracks)}:normalize=0", "-ac", "1", "-b:a", "64k")
    listed = "".join(f"file '{file.name}'\n" for file in sorted(folder.glob("run*.mp3")))
    (folder / "list.txt").write_text(listed)
    _ffmpeg(whole(data), "-f", "concat", "-i", str(folder / "list.txt"), "-c", "copy")


def _ffmpeg(into, *how):
    """Write beside the old file, then swap, so nobody hears half a season."""
    half = into.with_name(f"half-{into.name}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *how, str(half)], check=True, timeout=120)
    half.replace(into)
