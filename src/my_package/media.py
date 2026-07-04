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
IMAGE_TARGETS = ("png", "jpg", "webp", "bmp", "tiff")
AUDIO_TARGET = "wav"


def get_extension(file_path: str) -> str:
    return Path(file_path).suffix.lower()


def get_media_type(file_path: str) -> str | None:
    extension = get_extension(file_path)

    if extension in VIDEO_EXTENSIONS:
        return "video"

    if extension in IMAGE_EXTENSIONS:
        return "image"

    return None


def get_target_formats(media_type: str | None) -> tuple[str, ...]:
    if media_type == "video":
        return VIDEO_TARGETS + (AUDIO_TARGET,)

    if media_type == "image":
        return IMAGE_TARGETS

    return ()
