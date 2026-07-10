from pathlib import Path


VIDEO_EXTENSIONS = {
    ".avi",
    ".flv",
    ".m4v",
    ".mkv",
    ".mov",
    ".mp4",
    ".mpeg",
    ".mpg",
    ".webm",
    ".wmv",
}

AUDIO_EXTENSIONS = {
    ".aac",
    ".aiff",
    ".alac",
    ".flac",
    ".m4a",
    ".mp3",
    ".ogg",
    ".opus",
    ".wav",
    ".wma",
}

IMAGE_EXTENSIONS = {
    ".bmp",
    ".gif",
    ".jpeg",
    ".jpg",
    ".png",
    ".tiff",
    ".webp",
}

VIDEO_TARGETS = ("mp4", "mkv", "mov", "webm", "avi")
IMAGE_TARGETS = ("png", "jpg", "webp", "bmp", "tiff", "png-cutout")
AUDIO_TARGETS = ("wav", "mp3", "flac", "ogg", "m4a")
AUDIO_TARGET = "wav"

FORMAT_LABELS = {
    "mp4": "MP4 video",
    "mkv": "MKV video",
    "mov": "MOV video",
    "webm": "WEBM video",
    "avi": "AVI video",
    "png": "PNG image",
    "jpg": "JPG image",
    "webp": "WEBP image",
    "bmp": "BMP image",
    "tiff": "TIFF image",
    "png-cutout": "PNG cutout, transparent background",
    "wav": "WAV audio",
    "mp3": "MP3 audio",
    "flac": "FLAC audio",
    "ogg": "OGG audio",
    "m4a": "M4A audio",
}


def get_extension(file_path: str) -> str:
    return Path(file_path).suffix.lower()


def get_media_type(file_path: str) -> str | None:
    extension = get_extension(file_path)

    if extension in VIDEO_EXTENSIONS:
        return "video"

    if extension in AUDIO_EXTENSIONS:
        return "audio"

    if extension in IMAGE_EXTENSIONS:
        return "image"

    return None


def get_target_formats(media_type: str | None) -> tuple[str, ...]:
    if media_type == "video":
        return VIDEO_TARGETS + AUDIO_TARGETS

    if media_type == "image":
        return IMAGE_TARGETS

    if media_type == "audio":
        return AUDIO_TARGETS

    return ()


def get_format_label(target_format: str) -> str:
    return FORMAT_LABELS.get(target_format, target_format.upper())
