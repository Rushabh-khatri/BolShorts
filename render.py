"""Make a vertical narrated video from one caption per line."""
import argparse, os, re, shutil, subprocess, tempfile, wave
from layout import check_layout, stamp, subtitle_filter
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape


def speech(line, path):
    region = os.environ["SPEECH_REGION"]
    if not re.fullmatch("[a-z0-9]+", region):
        raise ValueError("Invalid Azure region")
    ssml = ('<speak version="1.0" xml:lang="hi-IN" xmlns="http://www.w3.org/2001/10/synthesis">'
            '<voice name="hi-IN-ArjunNeural"><prosody rate="+10%" pitch="+4%">'
            + escape(line) + '</prosody></voice></speak>')
    request = Request(f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
                      ssml.encode(), {"Ocp-Apim-Subscription-Key": os.environ["SPEECH_KEY"],
                      "Content-Type": "application/ssml+xml",
                      "X-Microsoft-OutputFormat": "riff-24000hz-16bit-mono-pcm",
                      "User-Agent": "BolShorts"})
    with urlopen(request, timeout=45) as response:
        path.write_bytes(response.read())


def render(script, output, azure=False, check=False):
    lines = [s.strip() for s in script.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
    if not lines or any(len(s)>85 for s in lines):
        raise ValueError("Use one or more short captions, up to 85 characters each")
    if not check and (output.suffix.lower() != ".mp4" or output.exists() or output.with_suffix(".srt").exists()):
        raise ValueError("Choose a new MP4 and SRT file name")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("Install FFmpeg with libass")
    if any(any(c in line for c in ("{", "}", "<", ">", chr(92))) for line in lines):
        raise ValueError("Use plain captions without markup, backslashes or braces")
    size = check_layout(lines)
    print(f"{len(lines)} captions fit at size {size}")
    if check:
        return
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        cues = []
        frames = 0
        with wave.open(str(root/"track.wav"), "wb") as mix:
            mix.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            for i, line in enumerate(lines, 1):
                path = script.parent/f"{i:03}.wav"
                if azure:
                    path = root/"voice.wav"
                    speech(line, path)
                with wave.open(str(path), "rb") as part:
                    if part.getparams()[:3] != (1, 2, 24000) or not part.getnframes():
                        raise ValueError(f"{path.name} must be nonempty mono 24 kHz PCM16")
                    audio = part.readframes(part.getnframes())
                start = frames
                mix.writeframes(audio + bytes(8640))
                frames += len(audio)//2 + 4320
                cues.append(f"{i}\n{stamp(start//24)} --> {stamp(frames//24)}\n{line}\n\n")
        captions = root/"text.srt"
        captions.write_text("".join(cues), encoding="utf-8")
        filters = ("drawbox=x=72:y=390:w=576:h=500:color=0x173356:t=fill,"
                   "drawbox=x=310:y=440:w=100:h=7:color=0x52EAC5:t=fill,"
                   f"{subtitle_filter(size)},"
                   f"drawbox=x=0:y=1240:w=720:h=8:color=0x254362:t=fill,"
                   f"drawbox=x=0:y=1240:w=720:h=8:color=0x52EAC5:t=fill:enable='gte(t,{frames/24000-0.18})'")
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=0x091B30:s=720x1280:r=25",
                        "-i","track.wav","-vf",filters,"-t",str(frames/24000),"-c:v","libx264",
                        "-preset","veryfast","-c:a","aac","-movflags","+faststart","video.mp4"],
                       cwd=root, check=True)
        shutil.copyfile(root/"video.mp4", output)
        shutil.copyfile(captions, output.with_suffix(".srt"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check", action="store_true", help="Check layout only. Skip audio and Azure.")
    parser.add_argument("--azure", action="store_true", help="Send each line to Azure Speech for paid or free-tier synthesis")
    render(**vars(parser.parse_args()))
