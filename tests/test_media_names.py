import unittest
from types import SimpleNamespace

from database.media_names import is_nameless_audio, resolve_file_name


def audio(**kwargs):
    values = {
        "file_name": None,
        "title": None,
        "performer": None,
        "mime_type": "audio/mpeg",
        "file_unique_id": "AgADuniq",
    }
    values.update(kwargs)
    return SimpleNamespace(**values)


class ResolveFileNameTests(unittest.TestCase):
    def test_keeps_file_name_without_audio_tags(self):
        self.assertEqual(resolve_file_name(audio(file_name="book.m4b")), "book.m4b")

    def test_prepends_audio_tags_to_file_name(self):
        self.assertEqual(
            resolve_file_name(audio(
                file_name="LittleStranger_ep7.m4b",
                title="Little Stranger",
                performer="Leigh Rivers",
            )),
            "Leigh Rivers - Little Stranger LittleStranger_ep7.m4b",
        )

    def test_does_not_repeat_tags_already_in_file_name(self):
        self.assertEqual(
            resolve_file_name(audio(
                file_name="Leigh Rivers - Little Stranger.m4b",
                title="Little Stranger",
                performer="Leigh Rivers",
            )),
            "Leigh Rivers - Little Stranger.m4b",
        )

    def test_builds_name_from_performer_and_title(self):
        self.assertEqual(
            resolve_file_name(audio(title="Little Stranger", performer="Leigh Rivers")),
            "Leigh Rivers - Little Stranger.mp3",
        )

    def test_uses_mime_type_extension(self):
        self.assertEqual(
            resolve_file_name(audio(title="Book", mime_type="audio/mp4")),
            "Book.m4a",
        )

    def test_falls_back_to_unique_id_and_never_returns_none_text(self):
        name = resolve_file_name(audio())
        self.assertEqual(name, "AgADuniq.mp3")
        self.assertNotIn("None", name)


class NamelessAudioTests(unittest.TestCase):
    def test_detects_nameless_audio(self):
        self.assertTrue(is_nameless_audio(audio(title="Little Stranger")))

    def test_named_or_non_audio_files_are_not_nameless_audio(self):
        self.assertFalse(is_nameless_audio(audio(file_name="a.mp3")))
        self.assertFalse(
            is_nameless_audio(SimpleNamespace(file_name=None, mime_type="application/pdf"))
        )


if __name__ == "__main__":
    unittest.main()
