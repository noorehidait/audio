# mominat — Women of Faith audio (Saraiki)

Audio for the Saraiki *Women of Faith* (قصَصُ الٛمومنات) stories: Hawa, Sara, Hajar, Ruth, Bilquis and Maryam.

The folder holds two kinds of files:

- **Originals**, in a subfolder per story. These are the recordings as they were delivered. Treat them as the source and don't edit them.
- **App files**, at the top level. These are built from the originals by `make_app_audio.py` and are what the Flutter app downloads.

## App files (top level)

Each file is one page of a story: `<BOOK>-<NNN>.m4a`. `NNN` is the `\c` chapter number in the app's text, and `000` is the story's intro page.

| Book | Story | Files | Built from |
|---|---|---|---|
| EVE | Hawa | EVE-000 – 007 | `hawa/` |
| SAR | Sara | SAR-000 – 012 | `sara/` |
| HGR | Hajar | HGR-000 – 008 | `hagrah/` |
| RTH | Ruth | RTH-000 – 008 | `raya/` |
| BLQ | Bilquis | BLQ-000 – 006 | `bilqis/` |
| MRY | Maryam | MRY-000 – 021 | `maryam/` |

**Format.** Every file is AAC in an `.m4a` file: mono, 44.1 kHz, 48 kbps. The index is at the front of the file, so playback can start while it's still downloading. All files are normalised to the same loudness (-18 LUFS, peaks under -1.5 dBTP) with one fixed gain per file. That keeps the stories at the same volume without changing any timings.

AAC was chosen because it plays everywhere the app runs (Android, iOS and web) and sounds better than MP3 at the same size. Opus/WebM would be slightly smaller, but iOS can't play it.

The app downloads the files from `https://noorehidait.github.io/audio/mominat/`. The list of files it expects is in the Flutter repo, at `flutter_apps/srk_apps/apps/women_of_faith/assets/config/audio_manifest.json`.

### How each story is built

- **Hawa (EVE).** Chapters 1–7 are cut from the full recording `hawa/Hawa Audio 26 Feb updated.mp3` (99 kbps). The per-chapter files in `hawa/` are only 48 kbps. Each cut point is where the matching per-chapter file starts. Chapter 0 is the intro from the full recording (to 110.359 s), then `Hawa 0 - Surat Bqarah Ayat 35 SRK.mp3` (the ayah reference, the Arabic recitation and its translation). That is the order the app's text has them in. `Hawa 0 - combined.mp3` puts the recitation 4.55 s from the start instead, which doesn't match the text.
- **Sara (SAR) and Hajar (HGR).** Each file is re-encoded from the matching file in `sara/` or `hagrah/`. `SAR-00a` and `SAR-00b` are the two halves of `SAR-00` and aren't used.
- **Ruth (RTH).** Chapter 0 is `R- 00.mp3` followed by `R- 00 Qurani and SRK.mp3`. That is the same as `R- 00 combined.mp3`, which is only 48 kbps. Chapters 1–8 come from `R- 01` to `R- 08`.
- **Bilquis (BLQ).** `bilqis/Malka Balkes Audio.mp3` is one recording of the whole story. It's cut into pages in the pause before each chapter title is read, at 80.22, 141.52, 276.48, 365.65, 428.14 and 550.18 s. The cut points were found by transcribing the recording and matching the `\s` titles in `05 Bilquis.txt`.
- **Maryam (MRY).** Files `01` and `02` are joined to make the intro page. File 02 is the Qur'an recitation (Aal-Imran 3:42) and its translation. Files `03` to `23` become chapters 1–21.

Each page's length was checked against the length of its text. Every story reads at a steady 10–13 seconds per 100 characters.

### Rebuilding

```
C:\Python312\python.exe make_app_audio.py          # all stories
C:\Python312\python.exe make_app_audio.py MRY BLQ  # only some
```

Edit the tables in `make_app_audio.py` to change a source file or a cut point. The script needs FFmpeg at `C:\Program Files (x86)\FFmpeg\bin`.

## Original files (subfolders)

| Folder | Contents | Used for |
|---|---|---|
| `hawa/` | Hawa: the full recording (several versions), per-chapter files `Hawa Audio 26 Feb updated 0–7`, the recitation, and `Hawa 0 - combined` | EVE app files; the Scripture App Builder app |
| `sara/` | `SAR-00` to `SAR-12` (plus `SAR-00a`/`00b`) | SAR app files; the SAB app |
| `hagrah/` | `HGR-00` to `HGR-08` | HGR app files; the SAB app |
| `raya/` | `R- 00` to `R- 08`, `R- 00 Qurani and SRK`, `R- 00 combined`. Also `BB Raya SRK Audio Complet.mp3` (the whole story in one file) and `BB Raya Arbic and Saraiki.mp3` (part of the intro recitation). Neither of these two is used. | RTH app files; the SAB app |
| `bilqis/` | `Malka Balkes Audio.mp3`, the whole story in one file | BLQ app files |
| `maryam/` | `BB Maryam Audio- 01` to `23` | MRY app files |

**The Scripture App Builder app still downloads from these folders.** The older SAB project *Saraiki Women of Faith* gets its Hawa, Sara, Hajar and Ruth audio from `hawa/`, `sara/`, `hagrah/` and `raya/` by file name. Don't rename or remove files in those folders while that app is in use.
