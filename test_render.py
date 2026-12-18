import tempfile, unittest, wave
from pathlib import Path
from render import render, stamp


class VideoTest(unittest.TestCase):
    def test_hour(self):
        self.assertEqual(stamp(3600020), "01:00:00,020")

    def test_local(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            text = root/"script.txt"
            text.write_bytes(Path(__file__).with_name("example.txt").read_bytes())
            for i in (1, 2):
                with wave.open(str(root/f"{i:03}.wav"), "wb") as wav:
                    wav.setparams((1,2,24000,0,"NONE","PCM"))
                    wav.writeframes(bytes(48000))
            video = root/"demo.mp4"
            render(text, video)
            self.assertGreater(video.stat().st_size, 1000)
            self.assertIn("00:00:01,180 --> 00:00:02,360", video.with_suffix(".srt").read_text(encoding="utf8"))
            with self.assertRaises(ValueError):
                render(text, video)
