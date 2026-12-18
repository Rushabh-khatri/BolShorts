"""Build a Hindi timing demo using original synthesized tones, without credentials."""
import math
import struct
import tempfile
import wave
from pathlib import Path
from render import render


def demo(output):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        script = root/"script.txt"
        script.write_bytes(Path(__file__).with_name("example.txt").read_bytes())
        for i, notes in enumerate(((392, 493.88, 587.33), (659.25, 587.33, 493.88, 392)), 1):
            with wave.open(str(root/f"{i:03}.wav"), "wb") as wav:
                wav.setparams((1, 2, 24000, 0, "NONE", "PCM"))
                for hz in notes:
                    tone = bytearray()
                    for n in range(19200):
                        t = n / 24000
                        env = min(1, t*80, (.8-t)*20) * math.exp(-4*t)
                        tone.extend(struct.pack("<h", int(4200*env*math.sin(2*math.pi*hz*t))))
                    wav.writeframes(tone)
        render(script, output)


if __name__ == "__main__":
    demo(Path("demo.mp4"))
