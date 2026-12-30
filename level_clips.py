#!/usr/bin/env python3
"""Level the clips of a film against each other: match the dialogue, leave the quiet scenes alone.

One volume change per clip. Nothing inside a clip is changed and the picture is copied, not re-encoded.

    python level_clips.py clip1.mp4 clip2.mp4 clip3.mp4 --spoken 2,3
    python level_clips.py *.mp4 --spoken 2,3 --write leveled/

--spoken lists, by position, the clips in which someone speaks. The script cannot tell that from the
sound; you have to say. Clips you do not list are only ever turned down, never up.

Needs ffmpeg on the PATH. No Python packages.
"""
import argparse, os, re, subprocess, sys

TARGET_LUFS = -20.0      # where dialogue lands
MAX_RAISE_DB = 6.0       # a quiet delivery brings its background up with it, so stop here
MAX_CUT_DB = 18.0        # a guard against a bad reading
PEAK_CEILING_DBTP = -1.0 # never raise a clip so far that its loudest moment passes this


def measure(path):
    """Integrated loudness (LUFS, ITU-R BS.1770, gated) and true peak (dBTP) of a file's first audio stream."""
    done = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-vn", "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
                          capture_output=True, text=True)
    text = done.stderr
    if "Summary:" not in text:
        return None, None
    summary = text[text.rfind("Summary:"):]
    loudness = re.search(r"I:\s*(-?[\d.]+)\s+LUFS", summary)
    peaks = [float(p) for p in re.findall(r"Peak:\s*(-?[\d.]+)\s+dBFS", summary)]
    value = float(loudness.group(1)) if loudness else None
    if value is not None and value <= -69.9:
        value = None                                   # nothing above the gate: silence
    return value, (max(peaks) if peaks else None)


def gain_for(loudness, peak, spoken):
    """The volume change in dB for one clip, and a word on why."""
    if loudness is None:
        return 0.0, "no sound"
    wanted = TARGET_LUFS - loudness
    if not spoken:
        if wanted >= 0:
            return 0.0, "no spoken lines: left as it is"
        return max(-MAX_CUT_DB, wanted), "no spoken lines, louder than the dialogue: turned down"
    gain = max(-MAX_CUT_DB, min(MAX_RAISE_DB, wanted))
    headroom = PEAK_CEILING_DBTP - peak if peak is not None else gain
    if gain > headroom:
        return max(0.0, headroom), "raised as far as its loudest moment allows"
    if wanted > MAX_RAISE_DB:
        return gain, "raised by the most allowed; still under the dialogue"
    return gain, "matched to the dialogue"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("clips", nargs="+", help="clips in film order")
    parser.add_argument("--spoken", default="", help="positions of the clips with spoken lines, e.g. 2,4,6")
    parser.add_argument("--write", metavar="FOLDER", help="write leveled copies here (picture copied, audio re-encoded once)")
    args = parser.parse_args()
    spoken = {int(part) for part in args.spoken.split(",") if part.strip()}
    if args.write:
        names = [os.path.basename(path).casefold() for path in args.clips]
        if len(names) != len(set(names)):
            parser.error("Use distinct file names for each clip when writing copies.")
        os.makedirs(args.write, exist_ok=False)
    print(f"{'clip':>4}  {'spoken':6}  {'measured':>9}  {'peak':>7}  {'change':>8}  {'volume':>6}  note")
    for position, path in enumerate(args.clips, 1):
        loudness, peak = measure(path)
        gain, note = gain_for(loudness, peak, position in spoken)
        shown = f"{loudness:7.1f}" if loudness is not None else "      -"
        peak_shown = f"{peak:6.1f}" if peak is not None else "     -"
        print(f"{position:>4}  {'yes' if position in spoken else 'no':6}  {shown} L  {peak_shown}  {gain:+6.1f} dB  {round(100 * 10 ** (gain / 20)):5d}%  {note}")
        if args.write:
            target = os.path.join(args.write, os.path.basename(path))
            done = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", path, "-map", "0:v?", "-map", "0:a:0?", "-c:v", "copy",
                                   "-af", f"volume={gain:.2f}dB", "-c:a", "aac", "-b:a", "192k", target], capture_output=True, text=True)
            if done.returncode != 0:
                sys.exit(f"ffmpeg failed on {path}: {done.stderr[-300:]}")


if __name__ == "__main__":
    main()
