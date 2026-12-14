import os
import unittest

for name, value in {
    "API_ID": "123456",
    "API_HASH": "test-api-hash",
    "BOT_TOKEN": "123456:test-bot-token",
    "DATABASE_URI": "mongodb://localhost:27017",
    "ADMINS": "123456789",
}.items():
    os.environ.setdefault(name, value)

from database.search_repository import _compile_search_regex


def matches(query, file_name):
    return bool(_compile_search_regex(query).search(file_name))


class SearchRegexTests(unittest.TestCase):
    def test_spaced_query_matches_joined_name(self):
        self.assertTrue(matches("little stranger", "LittleStranger ep7 m4b"))

    def test_joined_query_matches_spaced_name(self):
        self.assertTrue(matches("littlestranger", "Leigh Rivers Little Stranger mp3"))
        self.assertTrue(matches("littlestranger", "LittleStranger ep7 m4b"))

    def test_words_may_have_text_between_them(self):
        self.assertTrue(matches("little stranger", "The Little Big Stranger epub"))

    def test_single_word_still_needs_word_boundaries(self):
        self.assertFalse(matches("stranger", "LittleStranger ep7 m4b"))
        self.assertTrue(matches("stranger", "The Stranger epub"))

    def test_regex_characters_are_literal(self):
        self.assertTrue(matches("c++ primer", "C++ Primer pdf"))
        self.assertFalse(matches("a*c", "aac pdf"))
        self.assertFalse(matches("(", "Notes draft pdf"))

    def test_empty_query_matches_everything(self):
        self.assertTrue(matches("  ", "anything"))


if __name__ == "__main__":
    unittest.main()
