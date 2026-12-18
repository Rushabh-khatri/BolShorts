# BolShorts
Turn a Hindi script into a vertical caption video and reusable SRT subtitles. Each line follows the length of its own recording, with 180 ms between lines. The output is a simple 720 × 1280 title-card video at 25 fps, with H.264 video and AAC audio.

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

Never commit credentials or private recordings. Use only scripts and recordings you have permission to process. Long captions or unbroken words may overflow. Timing is per line. There is no word alignment or scene generation.

## Contributing
Run the tests before submitting changes. Useful additions include playback tests for Indic fonts, support for other voices and automatic checks for overflowing captions. Please include OS and FFmpeg version in bug reports and omit secrets.
