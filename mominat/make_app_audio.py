#!/usr/bin/env python3
"""
make_app_audio.py: build the Flutter Women of Faith app's audio files
(<BOOK>-NNN.m4a in this folder) from the original recordings in the per-story
subfolders. Re-runnable; overwrites the .m4a files. See README.md.

Every output is loudness-normalised (see LOUDNESS) and encoded as AAC-LC, mono, 44.1 kHz, 48 kbps, in an .m4a container with the
index at the front (faststart) so it can start playing while downloading.

Usage:  C:\\Python312\\python.exe make_app_audio.py [BOOK ...]
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FFMPEG = r"C:/Program Files (x86)/FFmpeg/bin/ffmpeg.exe"
ENCODE = ["-ac", "1", "-ar", "44100", "-c:a", "aac", "-b:a", "48k",
          "-movflags", "+faststart", "-map_metadata", "-1"]

# A piece is (source file, start seconds, end seconds or None for "to the end").
# A chapter is a list of pieces played one after another.

# --- Hawa (EVE) ---------------------------------------------------------------
# Chapters 1-7 are cut from the full 99 kbps recording, which is better than the
# 48 kbps per-chapter files in hawa/. The offsets were found by matching each
# per-chapter file against the full recording. Chapter 0 is the intro reading
# followed by the recitation file, which holds the "Surat al-Baqarah ayah 35"
# line, the Arabic and its Saraiki translation: the order the app's text has
# them in. (SAB's hawa/"Hawa 0 - combined.mp3" put the recitation 4.55 s from
# the start instead, which the app's timing cannot follow.)
HAWA_FULL = "hawa/Hawa Audio 26 Feb updated.mp3"
HAWA_RECITE = "hawa/Hawa 0 - Surat Bqarah Ayat 35 SRK.mp3"
HAWA_CUTS = [0.0, 110.359, 315.291, 353.267, 468.681, 706.063, 903.628, 944.756, None]
EVE = {0: [(HAWA_FULL, 0.0, 110.359), (HAWA_RECITE, 0.0, None)]}
for c in range(1, 8):
    EVE[c] = [(HAWA_FULL, HAWA_CUTS[c], HAWA_CUTS[c + 1])]

# --- Sara (SAR), Hajar (HGR): the per-chapter files are the originals ------------
SAR = {c: [(f"sara/SAR-{c:02d}.mp3", 0.0, None)] for c in range(13)}
HGR = {c: [(f"hagrah/HGR-{c:02d}.mp3", 0.0, None)] for c in range(9)}

# --- Ruth (RTH) ------------------------------------------------------------------
# Chapter 0 = the intro reading followed by the Qur'an recitation and its
# translation, as in raya/"R- 00 combined.mp3" (which is only 48 kbps).
RTH = {0: [("raya/R- 00.mp3", 0.0, None), ("raya/R- 00 Qurani and SRK.mp3", 0.0, None)]}
for c in range(1, 9):
    RTH[c] = [(f"raya/R- {c:02d}.mp3", 0.0, None)]

# --- Bilquis (BLQ) ---------------------------------------------------------------
# One recording, cut in the pause before each chapter's title is read. Cut points
# were found by transcribing the recording and matching the \s titles in
# "05 Bilquis.txt"; each is the middle of the pause.
BLQ_SRC = "bilqis/Malka Balkes Audio.mp3"
BLQ_CUTS = [0.0, 80.22, 141.52, 276.48, 365.65, 428.14, 550.18, None]
BLQ = {c: [(BLQ_SRC, BLQ_CUTS[c], BLQ_CUTS[c + 1])] for c in range(7)}

# --- Maryam (MRY) ----------------------------------------------------------------
# Files 01 + 02 are the intro page (02 is the Qur'an recitation, Aal-Imran 3:42,
# and its translation); files 03-23 are chapters 1-21.
MRY = {0: [("maryam/BB Maryam Audio- 01.mp3", 0.0, None),
           ("maryam/BB Maryam Audio- 02 Arbic and SRK.mp3", 0.0, None)]}
for c in range(1, 22):
    MRY[c] = [(f"maryam/BB Maryam Audio- {c + 2:02d}.mp3", 0.0, None)]

BOOKS = {"EVE": EVE, "SAR": SAR, "HGR": HGR, "RTH": RTH, "BLQ": BLQ, "MRY": MRY}


def graph(pieces, tail):
    """ffmpeg input args + filter graph that joins the pieces as mono, then `tail`."""
    args, filters = [], []
    for i, (src, start, end) in enumerate(pieces):
        args += ["-i", str(HERE / src)]
        trim = f"start={start}" + (f":end={end}" if end is not None else "")
        filters.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,"
                       f"atrim={trim},asetpts=PTS-STARTPTS[p{i}]")
    joined = "".join(f"[p{i}]" for i in range(len(pieces)))
    filters.append(f"{joined}concat=n={len(pieces)}:v=0:a=1,{tail}[out]")
    return args + ["-filter_complex", ";".join(filters), "-map", "[out]"]


# Loudness: every file is brought to the same level (EBU R128, -18 LUFS, peaks
# under -1.5 dB) so the stories play at one volume. Two passes: measure, then
# apply one fixed gain, so nothing is compressed and the timing files still
# line up.
TARGET_I = -18.0
PEAK_LIMIT = 0.84  # -1.5 dBFS
LOUDNESS = f"I={TARGET_I}:TP=-1.5:LRA=20"


def build(book, chapter, pieces):
    out = HERE / f"{book}-{chapter:03d}.m4a"
    measure = subprocess.run(
        [FFMPEG, "-hide_banner", "-nostats",
         *graph(pieces, f"loudnorm={LOUDNESS}:print_format=json"), "-f", "null", "-"],
        capture_output=True, text=True, check=True).stderr
    m = json.loads(measure[measure.rindex("{"):measure.rindex("}") + 1])
    # One fixed gain to the target, and a peak limiter for the odd peak the gain
    # pushes over. (loudnorm's own second pass is not used: the FFmpeg 4.2 build
    # here drops audio when it falls back to its dynamic mode.)
    gain = TARGET_I - float(m["input_i"])
    norm = f"volume={gain:.2f}dB,alimiter=limit={PEAK_LIMIT}:level=disabled"
    subprocess.run([FFMPEG, "-v", "error", "-y", *graph(pieces, norm), *ENCODE, str(out)],
                   check=True)
    return out


def main():
    wanted = sys.argv[1:] or list(BOOKS)
    for book in wanted:
        for chapter, pieces in sorted(BOOKS[book].items()):
            print(build(book, chapter, pieces).name)


if __name__ == "__main__":
    main()
