import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .converter import ConversionError, convert_media
from .media import get_extension, get_media_type, get_target_formats


class ConverterApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        self.title("Format Converter")
        self.geometry("640x360")
        self.minsize(600, 340)
        self.configure(bg="#f4f6f8")

        self.input_file = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.detected_type = tk.StringVar(value="Choose a media file")
        self.target_format = tk.StringVar()
        self.status = tk.StringVar(value="Ready")

        self._build_styles()
        self._build_layout()

    def _build_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Root.TFrame", background="#f4f6f8")
        style.configure("Panel.TFrame", background="#ffffff", relief="flat")
        style.configure("Title.TLabel", background="#f4f6f8", foreground="#17202a", font=("Segoe UI", 18, "bold"))
        style.configure("Text.TLabel", background="#ffffff", foreground="#243447", font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background="#ffffff", foreground="#6b7785", font=("Segoe UI", 9))
        style.configure("Status.TLabel", background="#f4f6f8", foreground="#52616f", font=("Segoe UI", 9))
        style.configure("TButton", font=("Segoe UI", 10), padding=(12, 8))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 9))
        style.configure("TCombobox", padding=(8, 6))

    def _build_layout(self) -> None:
        root = ttk.Frame(self, style="Root.TFrame", padding=24)
        root.pack(fill="both", expand=True)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        ttk.Label(root, text="Media Format Converter", style="Title.TLabel").grid(
            column=0,
            row=0,
            sticky="w",
            pady=(0, 18),
        )

        panel = ttk.Frame(root, style="Panel.TFrame", padding=22)
        panel.grid(column=0, row=1, sticky="nsew")
        panel.columnconfigure(1, weight=1)

        ttk.Label(panel, text="Input file", style="Text.TLabel").grid(column=0, row=0, sticky="w")
        ttk.Entry(panel, textvariable=self.input_file, state="readonly").grid(
            column=1,
            row=0,
            sticky="ew",
            padx=12,
        )
        ttk.Button(panel, text="Browse", command=self.choose_file).grid(column=2, row=0)

        ttk.Label(panel, text="Detected", style="Text.TLabel").grid(column=0, row=1, sticky="w", pady=(18, 0))
        ttk.Label(panel, textvariable=self.detected_type, style="Muted.TLabel").grid(
            column=1,
            row=1,
            columnspan=2,
            sticky="w",
            pady=(18, 0),
        )

        ttk.Label(panel, text="Output folder", style="Text.TLabel").grid(column=0, row=2, sticky="w", pady=(18, 0))
        ttk.Entry(panel, textvariable=self.output_folder, state="readonly").grid(
            column=1,
            row=2,
            sticky="ew",
            padx=12,
            pady=(18, 0),
        )
        ttk.Button(panel, text="Browse", command=self.choose_output_folder).grid(column=2, row=2, pady=(18, 0))

        ttk.Label(panel, text="Convert to", style="Text.TLabel").grid(column=0, row=3, sticky="w", pady=(18, 0))
        self.format_box = ttk.Combobox(
            panel,
            textvariable=self.target_format,
            state="readonly",
            values=(),
        )
        self.format_box.grid(column=1, row=3, sticky="ew", padx=12, pady=(18, 0))

        self.convert_button = ttk.Button(
            panel,
            text="Convert",
            style="Primary.TButton",
            command=self.start_conversion,
            state="disabled",
        )
        self.convert_button.grid(column=2, row=3, sticky="ew", pady=(18, 0))

        ttk.Label(root, textvariable=self.status, style="Status.TLabel").grid(
            column=0,
            row=2,
            sticky="w",
            pady=(14, 0),
        )

    def choose_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Choose a video or image",
            filetypes=[
                ("Media files", "*.mp4 *.mkv *.mov *.webm *.avi *.wmv *.flv *.jpg *.jpeg *.png *.webp *.gif *.bmp *.tiff"),
                ("All files", "*.*"),
            ],
        )

        if not file_path:
            return

        self.input_file.set(file_path)
        if not self.output_folder.get():
            self.output_folder.set(str(Path(file_path).parent))

        self._refresh_formats(file_path)

    def choose_output_folder(self) -> None:
        folder_path = filedialog.askdirectory(title="Choose output folder")

        if folder_path:
            self.output_folder.set(folder_path)
            self._refresh_button_state()

    def _refresh_formats(self, file_path: str) -> None:
        media_type = get_media_type(file_path)
        extension = get_extension(file_path) or "no extension"
        formats = get_target_formats(media_type)

        if media_type == "video":
            self.detected_type.set(f"Video file, {extension}. Audio extraction is available as WAV.")
        elif media_type == "image":
            self.detected_type.set(f"Image file, {extension}.")
        else:
            self.detected_type.set(f"Unsupported file type, {extension}.")

        self.format_box.configure(values=formats)
        self.target_format.set(formats[0] if formats else "")
        self._refresh_button_state()

    def _refresh_button_state(self) -> None:
        is_ready = bool(self.input_file.get() and self.output_folder.get() and self.target_format.get())
        self.convert_button.configure(state="normal" if is_ready else "disabled")

    def start_conversion(self) -> None:
        self.convert_button.configure(state="disabled")
        self.status.set("Converting...")

        thread = threading.Thread(target=self._convert_in_background, daemon=True)
        thread.start()

    def _convert_in_background(self) -> None:
        try:
            output_file = convert_media(
                self.input_file.get(),
                self.output_folder.get(),
                self.target_format.get(),
            )
        except ConversionError as exc:
            self.after(0, self._show_error, str(exc))
            return

        self.after(0, self._show_success, output_file)

    def _show_success(self, output_file: Path) -> None:
        self.status.set(f"Saved: {output_file}")
        self._refresh_button_state()
        messagebox.showinfo("Done", f"File saved:\n{output_file}")

    def _show_error(self, error: str) -> None:
        self.status.set("Conversion failed")
        self._refresh_button_state()
        messagebox.showerror("FFmpeg error", error)


def run() -> None:
    app = ConverterApp()
    app.mainloop()
