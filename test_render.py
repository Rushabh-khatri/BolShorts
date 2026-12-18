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


class LayoutTest(unittest.TestCase):
    def test_unbroken_word(self):
        from layout import check_layout
        with self.assertRaisesRegex(ValueError, r"\[2\]"):
            check_layout(["Hello", "W"*74])

    def test_multiple_batches(self):
        from layout import check_layout
        self.assertEqual(check_layout(["क्या आप तैयार हैं?"]*13), 15)

    def test_check_never_calls_azure(self):
        from unittest.mock import patch
        with patch("render.speech") as synth:
            render(Path(__file__).with_name("example.txt"), Path("unused.mp4"),
                   azure=True, check=True)
            synth.assert_not_called()

    def test_no_markup(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder)/"script.txt"
            script.write_text("<i>Hidden</i>", encoding="utf8")
            with self.assertRaisesRegex(ValueError, "plain captions"):
                render(script, Path("unused.mp4"), check=True)
