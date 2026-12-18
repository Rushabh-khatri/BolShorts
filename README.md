# BolShorts
Turn a Hindi script into a vertical caption video and reusable SRT subtitles. Each line follows the length of its own recording, with 180 ms between lines. The output is a simple 720 × 1280 title-card video at 25 fps, with H.264 video and AAC audio.

## Try it in two commands

After installing the requirements below, open a terminal in this folder.

    python render.py example.txt check.mp4 --check
    python demo.py

The first command checks caption placement without producing any files. The second builds demo.mp4 and demo.srt using the included Hindi example and locally generated musical tones. No recordings, keys or cloud account are needed. Move previous demo files before running it again.

**हिन्दी में शुरुआत** — पहले Python, FFmpeg और Noto Sans Devanagari फ़ॉन्ट इंस्टॉल करें। ऊपर दिए दोनों कमांड चलाएँ। अपनी स्क्रिप्ट के लिए example.txt में हर पंक्ति पर एक छोटा वाक्य लिखें। हर पंक्ति की रिकॉर्डिंग को क्रम से 001.wav, 002.wav जैसे नाम दें। नीचे दिए निर्देशों से वीडियो बनाएँ।

## Caption safety

Before recording or synthesis, use `--check` on your script. Every render also checks automatically. FFmpeg draws each cue on a temporary frame using the same subtitle filter as the video. The renderer selects one consistent size from 15, 13 and 11. If a cue still crosses the safe area, split it and renumber the matching recordings. Numbers refer to nonblank lines. Use plain text without angle brackets, braces or backslashes. Inspect the final render for missing glyphs or unexpected substitutions.

## Local use
Install Python 3.10+, FFmpeg with libass and libx264, and Noto Sans Devanagari. Make sure ffmpeg is on PATH. Open PowerShell in the extracted folder. No pip packages are required.

Run the offline smoke tests with `python -m unittest -v`. The tests use silent synthetic audio and remove their temporary files.

Edit example.txt in UTF-8. Put one short caption per line, ideally under 45 characters. Save matching recordings as 001.wav, 002.wav and so on beside the script. Blank lines are skipped. Convert each recording if needed.

    ffmpeg -i take1.m4a -ac 1 -ar 24000 -c:a pcm_s16le 001.wav
    python render.py example.txt episode.mp4

Check episode.mp4 for line wrapping and font support. Import episode.srt into an editor for further work. Use a fresh output name each time.

## Optional AI narration
The --azure flag sends every line to Azure Speech using hi-IN-ArjunNeural. This requires a Speech resource with that voice available and can incur charges. Offline rendering makes no network requests. This integration has not been tested with a live account.

Set SPEECH_REGION to the resource region and SPEECH_KEY to the key in the current shell only. Example for Windows PowerShell with a masked prompt

    $env:SPEECH_REGION = 'eastus'
    $env:SPEECH_KEY = (Get-Credential -UserName speech -Message 'Enter Speech key as password').GetNetworkCredential().Password
    try { python render.py example.txt narrated.mp4 --azure } finally { Remove-Item Env:SPEECH_KEY }

Never commit credentials or private recordings. Use only scripts and recordings you have permission to process. Long captions or unbroken words may require splitting. Timing is per line. There is no word alignment or scene generation.

## Contributing
Run the tests before submitting changes. Useful contributions include Windows playback reports, font fallback tests and support for other voices. Please include OS and FFmpeg version in bug reports and omit secrets.
