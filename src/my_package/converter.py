import os
from pathlib import Path
import shutil
import subprocess
import sys

from .media import AUDIO_TARGETS


class ConversionError(RuntimeError):
    pass


def get_ffmpeg_executable() -> str:
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        executable = shutil.which("ffmpeg")

        if executable:
            return executable

        raise ConversionError(
            "FFmpeg library is not installed. Install dependencies with: pip install -r requirements.txt"
        )


def build_output_path(input_file: str, output_folder: str, target_format: str) -> Path:
    source = Path(input_file)
    folder = Path(output_folder)
    extension = "png" if target_format == "png-cutout" else target_format
    suffix = "_no_bg" if target_format == "png-cutout" else ""
    return folder / f"{source.stem}{suffix}.{extension}"


def remove_image_background(input_file: str, output_file: Path) -> None:
    if getattr(sys, "frozen", False):
        os.environ.setdefault("NUMBA_DISABLE_JIT", "1")

    try:
        from rembg import remove
    except ImportError as exc:
        raise ConversionError(
            "Background removal components could not be loaded. "
            f"Details: {exc}"
        ) from exc

    try:
        source_data = Path(input_file).read_bytes()
        result_data = remove(source_data, force_return_bytes=True)
        output_file.write_bytes(result_data)
    except Exception as exc:
        raise ConversionError(f"Could not remove image background: {exc}") from exc


def convert_media(input_file: str, output_folder: str, target_format: str) -> Path:
    output_file = build_output_path(input_file, output_folder, target_format)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if target_format == "png-cutout":
        remove_image_background(input_file, output_file)
        return output_file

    command = [get_ffmpeg_executable(), "-y", "-i", input_file]

    if target_format in AUDIO_TARGETS:
        command += ["-vn"]

        if target_format == "wav":
            command += ["-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2"]
        elif target_format == "mp3":
            command += ["-codec:a", "libmp3lame", "-q:a", "2"]
        elif target_format == "flac":
            command += ["-codec:a", "flac"]
        elif target_format == "ogg":
            command += ["-codec:a", "libvorbis", "-q:a", "5"]
        elif target_format == "m4a":
            command += ["-codec:a", "aac", "-b:a", "192k"]

    command.append(str(output_file))

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            check=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            text=True,
        )
    except FileNotFoundError as exc:
        raise ConversionError("FFmpeg executable was not found.") from exc
    except subprocess.CalledProcessError as exc:
        message = exc.stderr.strip() or exc.stdout.strip() or "FFmpeg conversion failed."
        raise ConversionError(message) from exc

    if result.returncode != 0:
        raise ConversionError(result.stderr.strip() or "FFmpeg conversion failed.")

    return output_file
