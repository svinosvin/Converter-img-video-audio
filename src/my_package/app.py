import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD

    BaseWindow = TkinterDnD.Tk
    HAS_DND = True
except ImportError:
    BaseWindow = tk.Tk
    DND_FILES = None
    HAS_DND = False

from .converter import ConversionError, convert_media
from .media import get_extension, get_format_label, get_media_type, get_target_formats


class ConverterApp(BaseWindow):
    def __init__(self) -> None:
        super().__init__()

        self.title("Format Converter")
        self.geometry("780x500")
        self.minsize(720, 460)
        self.configure(bg="#eef2f6")

        self.input_file = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.detected_type = tk.StringVar(value="Choose or drop a file")
        self.target_format = tk.StringVar()
        self.status = tk.StringVar(value="Ready")
        self._format_by_label: dict[str, str] = {}

        self._build_styles()
        self._build_layout()
        self._setup_drag_and_drop()

    def _build_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("Root.TFrame", background="#eef2f6")
        style.configure("Header.TFrame", background="#eef2f6")
        style.configure("Panel.TFrame", background="#ffffff")
        style.configure("Drop.TFrame", background="#f8fafc", relief="solid", borderwidth=1)

        style.configure("Title.TLabel", background="#eef2f6", foreground="#111827", font=("Segoe UI", 20, "bold"))
        style.configure("Subtitle.TLabel", background="#eef2f6", foreground="#64748b", font=("Segoe UI", 10))
        style.configure("Text.TLabel", background="#ffffff", foreground="#1f2937", font=("Segoe UI", 10, "bold"))
        style.configure("Muted.TLabel", background="#ffffff", foreground="#64748b", font=("Segoe UI", 9))
        style.configure("DropTitle.TLabel", background="#f8fafc", foreground="#0f172a", font=("Segoe UI", 13, "bold"))
        style.configure("DropText.TLabel", background="#f8fafc", foreground="#64748b", font=("Segoe UI", 10))
        style.configure("Status.TLabel", background="#eef2f6", foreground="#475569", font=("Segoe UI", 9))

        style.configure("TButton", font=("Segoe UI", 10), padding=(12, 8), background="#e5e7eb")
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(16, 10), background="#2563eb", foreground="#ffffff")
        style.map("Primary.TButton", background=[("active", "#1d4ed8"), ("disabled", "#94a3b8")])
        style.configure("TCombobox", padding=(8, 6), arrowsize=14)

    def _build_layout(self) -> None:
        root = ttk.Frame(self, style="Root.TFrame", padding=26)
        root.pack(fill="both", expand=True)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        header = ttk.Frame(root, style="Header.TFrame")
        header.grid(column=0, row=0, sticky="ew", pady=(0, 18))
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="Media Format Converter", style="Title.TLabel").grid(column=0, row=0, sticky="w")
        ttk.Label(
            header,
            text="Video, image and audio conversion with bundled FFmpeg",
            style="Subtitle.TLabel",
        ).grid(column=0, row=1, sticky="w", pady=(4, 0))

        panel = ttk.Frame(root, style="Panel.TFrame", padding=22)
        panel.grid(column=0, row=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)

        self.drop_zone = ttk.Frame(panel, style="Drop.TFrame", padding=24)
        self.drop_zone.grid(column=0, row=0, sticky="nsew")
        self.drop_zone.columnconfigure(0, weight=1)

        ttk.Label(self.drop_zone, text="Drop file here", style="DropTitle.TLabel").grid(column=0, row=0)
        ttk.Label(
            self.drop_zone,
            text="Video, image or audio. You can also choose a file manually.",
            style="DropText.TLabel",
        ).grid(column=0, row=1, pady=(6, 14))
        ttk.Button(self.drop_zone, text="Choose file", command=self.choose_file).grid(column=0, row=2)

        form = ttk.Frame(panel, style="Panel.TFrame")
        form.grid(column=0, row=1, sticky="ew", pady=(22, 0))
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Selected file", style="Text.TLabel").grid(column=0, row=0, sticky="w")
        ttk.Entry(form, textvariable=self.input_file, state="readonly").grid(column=1, row=0, sticky="ew", padx=12)
        ttk.Button(form, text="Browse", command=self.choose_file).grid(column=2, row=0)

        ttk.Label(form, text="Detected", style="Text.TLabel").grid(column=0, row=1, sticky="w", pady=(16, 0))
        ttk.Label(form, textvariable=self.detected_type, style="Muted.TLabel").grid(
            column=1,
            row=1,
            columnspan=2,
            sticky="w",
            pady=(16, 0),
        )

        ttk.Label(form, text="Output folder", style="Text.TLabel").grid(column=0, row=2, sticky="w", pady=(16, 0))
        ttk.Entry(form, textvariable=self.output_folder, state="readonly").grid(
            column=1,
            row=2,
            sticky="ew",
            padx=12,
            pady=(16, 0),
        )
        ttk.Button(form, text="Browse", command=self.choose_output_folder).grid(column=2, row=2, pady=(16, 0))

        ttk.Label(form, text="Action", style="Text.TLabel").grid(column=0, row=3, sticky="w", pady=(16, 0))
        self.format_box = ttk.Combobox(form, textvariable=self.target_format, state="readonly", values=())
        self.format_box.grid(column=1, row=3, sticky="ew", padx=12, pady=(16, 0))
        self.format_box.bind("<<ComboboxSelected>>", lambda _event: self._refresh_button_state())

        self.convert_button = ttk.Button(
            form,
            text="Convert",
            style="Primary.TButton",
            command=self.start_conversion,
            state="disabled",
        )
        self.convert_button.grid(column=2, row=3, sticky="ew", pady=(16, 0))

        ttk.Label(root, textvariable=self.status, style="Status.TLabel").grid(column=0, row=2, sticky="w", pady=(14, 0))

    def _setup_drag_and_drop(self) -> None:
        if not HAS_DND:
            self.status.set("Ready. Install tkinterdnd2 to enable drag and drop.")
            return

        for widget in (self, self.drop_zone):
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", self._handle_drop)

    def _handle_drop(self, event: tk.Event) -> None:
        file_paths = self.tk.splitlist(event.data)

        if file_paths:
            self.set_input_file(file_paths[0])

    def choose_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Choose a media file",
            filetypes=[
                (
                    "Media files",
                    "*.mp4 *.mkv *.mov *.webm *.avi *.wmv *.flv *.mp3 *.wav *.flac *.ogg *.m4a *.aac *.jpg *.jpeg *.png *.webp *.gif *.bmp *.tiff",
                ),
                ("All files", "*.*"),
            ],
        )

        if file_path:
            self.set_input_file(file_path)

    def set_input_file(self, file_path: str) -> None:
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
        labels = [get_format_label(value) for value in formats]
        self._format_by_label = dict(zip(labels, formats, strict=False))

        if media_type == "video":
            self.detected_type.set(f"Video file, {extension}. Convert video or extract audio.")
        elif media_type == "image":
            self.detected_type.set(
                f"Image file, {extension}. Convert image or remove its background."
            )
        elif media_type == "audio":
            self.detected_type.set(f"Audio file, {extension}. Convert between audio formats.")
        else:
            self.detected_type.set(f"Unsupported file type, {extension}.")

        self.format_box.configure(values=labels)
        self.target_format.set(labels[0] if labels else "")
        self._refresh_button_state()

    def _get_selected_format(self) -> str:
        return self._format_by_label.get(self.target_format.get(), "")

    def _refresh_button_state(self) -> None:
        is_ready = bool(self.input_file.get() and self.output_folder.get() and self._get_selected_format())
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
                self._get_selected_format(),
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
        messagebox.showerror("Conversion error", error)


def run() -> None:
    app = ConverterApp()
    app.mainloop()
