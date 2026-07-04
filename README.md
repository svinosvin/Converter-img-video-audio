# Video Format Converter

Simple desktop app for converting video and image files with FFmpeg.

The app detects the selected file type by extension:

- video files can be converted to `mp4`, `mkv`, `mov`, `webm`, `avi`
- video audio can be extracted to `wav`
- image files can be converted to `png`, `jpg`, `webp`, `bmp`, `tiff`

FFmpeg is provided by the `imageio-ffmpeg` Python package, so a separate system FFmpeg installation is not required.

## Project Structure

```text
video-format-converter/
  src/
    my_package/
      main.py
      app.py
      converter.py
      media.py
  requirements.txt
  README.md
  .gitignore
```

## Setup

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run

From the project root:

```powershell
python src\my_package\main.py
```

## Build EXE

Install PyInstaller:

```powershell
pip install pyinstaller
```

Build the app:

```powershell
pyinstaller --onefile --windowed --name VideoFormatConverter --collect-all imageio_ffmpeg src\my_package\main.py
```

The ready app will be created here:

```text
dist/VideoFormatConverter.exe
```

## Notes

- Do not commit `.venv/`, `build/`, or `dist/`.
- If you install new packages, update `requirements.txt`:

```powershell
pip freeze > requirements.txt
```
