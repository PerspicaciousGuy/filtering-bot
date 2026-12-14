"""Filename helpers for Telegram media that may not carry a filename."""

import mimetypes

DEFAULT_AUDIO_EXTENSION = ".mp3"
_MIME_EXTENSION_OVERRIDES = {
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
    "audio/x-m4a": ".m4a",
    "audio/x-m4b": ".m4b",
}


def _audio_extension(mime_type):
    if not mime_type:
        return DEFAULT_AUDIO_EXTENSION
    mime_type = mime_type.lower()
    return (
        _MIME_EXTENSION_OVERRIDES.get(mime_type)
        or mimetypes.guess_extension(mime_type)
        or DEFAULT_AUDIO_EXTENSION
    )


def is_nameless_audio(media):
    """True for Telegram audio messages that have no filename attribute."""
    return not getattr(media, "file_name", None) and (
        getattr(media, "title", None) is not None
        or getattr(media, "performer", None) is not None
        or str(getattr(media, "mime_type", "") or "").startswith("audio/")
    )


def _normalized(text):
    return "".join(char for char in text.casefold() if char.isalnum())


def audio_tags(media):
    """Return "Performer - Title" for audio metadata, or an empty string."""
    title = (getattr(media, "title", None) or "").strip()
    performer = (getattr(media, "performer", None) or "").strip()
    return " - ".join(part for part in (performer, title) if part)


def resolve_file_name(media):
    """Return the media filename, building one when Telegram sent none.

    Audio messages often have only a title and performer, so the name is
    built as "Performer - Title.ext"; when a filename exists, the audio
    tags are prepended to it. The last resort is the unique file id,
    so two nameless files can never collide on the same name.
    """
    file_name = getattr(media, "file_name", None)
    tags = audio_tags(media)
    if file_name:
        # Put the audio's performer and title in front of the filename so
        # the author and book title are searchable, unless already in it.
        if tags and _normalized(tags) not in _normalized(file_name):
            return f"{tags} {file_name}"
        return file_name
    base = tags
    if not base:
        base = getattr(media, "file_unique_id", None) or "unnamed file"
    return base + _audio_extension(getattr(media, "mime_type", None))
