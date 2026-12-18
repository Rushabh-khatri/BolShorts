"""Measure captions using the same FFmpeg and libass as the final render."""
import subprocess
import tempfile
from pathlib import Path


def subtitle_filter(size):
    style = (f"FontName=Noto Sans Devanagari,FontSize={size},Bold=1,"
             "Alignment=10,Outline=0,Shadow=0,MarginL=55,MarginR=55")
    return f"subtitles=text.srt:force_style='{style}'"


def stamp(ms):
    minutes, rem = divmod(ms, 60000)
    return f"{minutes//60:02}:{minutes%60:02}:{rem//1000:02},{rem%1000:03}"


def check_layout(lines):
    """Choose one consistent size. Report any cue that still exceeds the safe area."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for size in (15, 13, 11):
            failed = []
            for offset in range(0, len(lines), 12):
                batch = lines[offset:offset + 12]
                text = "".join(f"{i+1}\n{stamp(i*1000)} --> {stamp((i+1)*1000)}\n{s}\n\n"
                               for i, s in enumerate(batch))
                (root/"text.srt").write_text(text, encoding="utf-8")
                data = subprocess.check_output([
                    "ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    f"color=black:s=720x1280:r=1:d={len(batch)}", "-vf",
                    subtitle_filter(size), "-pix_fmt", "gray", "-threads", "1",
                    "-f", "rawvideo", "-"], cwd=root)
                if len(data) != 720*1280*len(batch):
                    raise RuntimeError("Unexpected FFmpeg frame count")
                for i in range(len(batch)):
                    frame = data[i*921600:(i+1)*921600]
                    ink = frame.translate(bytes(40) + bytes([1])*216)
                    # Keep ink inside the card, clear of its accent and edges.
                    start, end = 720*465, 720*846
                    if (not ink.count(1) or ink[:start].count(1) or ink[end:].count(1)
                            or any(ink[y:y+90].count(1) or ink[y+630:y+720].count(1)
                                   for y in range(start, end, 720))):
                        failed.append(offset+i+1)
            if not failed:
                return size
    raise ValueError(f"Split or revise caption(s) {failed}. Check font installation too.")
