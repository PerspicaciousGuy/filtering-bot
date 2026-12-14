import asyncio
import os
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

for name, value in {
    "API_ID": "123456",
    "API_HASH": "test-api-hash",
    "BOT_TOKEN": "123456:test-bot-token",
    "DATABASE_URI": "mongodb://localhost:27017",
    "ADMINS": "123456789",
}.items():
    os.environ.setdefault(name, value)

from database import ia_filterdb


def audio_media():
    return SimpleNamespace(
        file_id="ignored",
        file_name="LittleStranger_ep7.m4b",
        title="Little Stranger",
        performer="Leigh Rivers",
        mime_type="audio/mp4",
        file_size=1,
        caption=None,
    )


class SaveFileRenameTests(unittest.TestCase):
    def run_save(self, existing):
        collection = MagicMock()
        collection.find_one = AsyncMock(return_value=existing)
        collection.update_one = AsyncMock()
        collection.insert_one = AsyncMock()
        with patch.object(ia_filterdb, "unpack_new_file_id", return_value="FID"), \
             patch.object(ia_filterdb, "active_file_collections", return_value=[collection]), \
             patch.object(ia_filterdb, "col", collection):
            result = asyncio.run(ia_filterdb.save_file(audio_media()))
        return result, collection

    def test_reindex_renames_saved_audio_with_tags(self):
        result, collection = self.run_save(
            {"_id": 1, "file_id": "FID", "file_name": "LittleStranger ep7 m4b"}
        )
        self.assertEqual(result, (False, 0))
        collection.update_one.assert_awaited_once_with(
            {"_id": 1},
            {"$set": {"file_name": "Leigh Rivers Little Stranger LittleStranger ep7 m4b"}},
        )
        collection.insert_one.assert_not_awaited()

    def test_new_audio_is_saved_with_tags(self):
        result, collection = self.run_save(None)
        self.assertEqual(result, (True, 1))
        saved = collection.insert_one.await_args.args[0]
        self.assertEqual(
            saved["file_name"], "Leigh Rivers Little Stranger LittleStranger ep7 m4b"
        )


if __name__ == "__main__":
    unittest.main()
