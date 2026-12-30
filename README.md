# Genflick dialogue leveling

Measure the first audio track of each clip and preview one gain adjustment per shot. Mark spoken clips by their position in the list, starting at 1.

## Run locally

Use Python 3.10+ and FFmpeg on your PATH. FFmpeg needs the ebur128 filter and AAC encoder. The demo also uses the lavfi sine source. No Python packages, user account or network connection are needed.

```sh
python3 demo.py
python3 level_clips.py room.mp4 close.mp4 wide.mp4 --spoken 2,3
python3 level_clips.py room.mp4 close.mp4 wide.mp4 --spoken 2,3 --write leveled
```

The demo generates three calibration tones in a temporary directory. Look for a zero adjustment in the first row, a positive gain in the second and a reduction in the third.

The first command using your footage prints a plan. The last writes your copies into a new directory. Supply unique basenames and use local MP4, MOV or M4A inputs compatible with AAC. A failed encode can leave partial results in the new directory. Check those files before trying again with a fresh destination.

## How it works

The script aims for −20 LUFS on spoken clips, with a maximum gain of 6 dB and a maximum reduction of 18 dB. Measured true peak limits positive gain. Quiet clips outside the spoken list keep their level. The script reports silence or a missing measurement as “no sound.” Check the source audio if you see that label unexpectedly.

Writing copies the first video stream and encodes the first audio stream as AAC. Other tracks are omitted. Measure the encoded output separately before delivery, since encoding can change peaks.

## Source and dependencies

The algorithm comes from the [clip loudness study](https://genflick.com/benchmarks/ai-video-clip-loudness-leveling-2026-10-04/assets/scripts/level_clips.py). This standalone edition requires a fresh output directory, rejects duplicate basenames and disables overwrites. FFmpeg is a separate executable under its own [license terms](https://ffmpeg.org/legal.html).
