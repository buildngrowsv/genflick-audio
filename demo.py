"""Create three synthetic calibration clips and report the proposed dialogue gains."""
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    with tempfile.TemporaryDirectory() as directory:
        clips = []
        for name, gain in [("room", -20), ("quiet", -6), ("loud", 7)]:
            path = Path(directory) / f"{name}.m4a"
            subprocess.run([
                "ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
                "-i", "sine=frequency=440:duration=2", "-af", f"volume={gain}dB",
                "-c:a", "aac", "-b:a", "192k", str(path),
            ], check=True)
            clips.append(path)
        subprocess.run([
            sys.executable, str(Path(__file__).with_name("level_clips.py")),
            *clips, "--spoken", "2,3",
        ], check=True)


if __name__ == "__main__":
    main()
