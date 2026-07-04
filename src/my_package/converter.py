from pathlib import Path
import shutil
import subprocess

from .media import AUDIO_TARGET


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
    return folder / f"{source.stem}.{target_format}"


def convert_media(input_file: str, output_folder: str, target_format: str) -> Path:
    output_file = build_output_path(input_file, output_folder, target_format)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    command = [get_ffmpeg_executable(), "-y", "-i", input_file]

    if target_format == AUDIO_TARGET:
        command += ["-vn", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2"]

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
