# Video Format Converter

Simple desktop app for converting video, image and audio files with FFmpeg.

The app detects the selected file type by extension:

- video files can be converted to `mp4`, `mkv`, `mov`, `webm`, `avi`
- video audio can be extracted to `wav`, `mp3`, `flac`, `ogg`, `m4a`
- image files can be converted to `png`, `jpg`, `webp`, `bmp`, `tiff`
- image files can be cut out automatically and exported as PNG with a transparent background
- audio files can be converted to `wav`, `mp3`, `flac`, `ogg`, `m4a`
- files can be selected manually or dropped into the app window

FFmpeg is provided by the `imageio-ffmpeg` Python package, so a separate system FFmpeg installation is not required. Object cutout uses the `rembg` library. Its AI model is downloaded automatically on the first background-removal run and then stored locally.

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

If you use drag and drop in the built app, collect `tkinterdnd2` too:

```powershell
pyinstaller --onefile --windowed --name VideoFormatConverter --collect-all imageio_ffmpeg --collect-all tkinterdnd2 --collect-all rembg --copy-metadata pymatting src\my_package\main.py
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
