#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DownloaderMD engine - GUI + CLI downloader based on yt-dlp."""

import argparse
import json
import os
import re
import sys
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urlparse

try:
    import customtkinter as ctk
    from tkinter import filedialog, messagebox
    HAS_GUI = True
except ImportError:
    HAS_GUI = False

import requests
import yt_dlp

APP_VERSION = "1.89.0"
SETTINGS_DIR = Path.home() / ".downloadermd"
SETTINGS_DIR.mkdir(exist_ok=True)
HISTORY_FILE = SETTINGS_DIR / "history.json"
CONFIG_FILE = SETTINGS_DIR / "config.json"

DEFAULT_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/160.0.0.0 Safari/537.36"

def load_config():
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "output_dir": str(Path.home() / "Downloads"),
        "format": "video",
        "quality": "720",
        "audio_format": "mp3",
        "subtitles": False,
        "thumbnail": False,
        "cookies": "",
        "proxy": "",
        "playlist_limit": 0,
        "embed_metadata": True,
        "theme": "dark"
    }

def save_config(cfg):
    try:
        CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass

def load_history():
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []

def save_history(entry):
    hist = load_history()
    hist.insert(0, entry)
    hist = hist[:50]
    try:
        HISTORY_FILE.write_text(json.dumps(hist, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass

def sanitize_filename(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    return name.strip() or "download"

def is_direct_link(url: str) -> bool:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return False
    path = parsed.path.lower()
    video_exts = ('.mp4', '.mkv', '.webm', '.avi', '.mov', '.mp3', '.m4a', '.flac', '.zip', '.rar', '.7z', '.pdf', '.exe', '.iso')
    if any(path.endswith(ext) for ext in video_exts):
        return True
    return False

class Downloader:
    def __init__(self, config):
        self.config = config
        self.cancel_event = threading.Event()
        self.progress_callback = None

    def set_progress_callback(self, cb):
        self.progress_callback = cb

    def cancel(self):
        self.cancel_event.set()

    def download(self, url: str, options: dict = None):
        opts = {**self.config, **(options or {})}
        if is_direct_link(url):
            return self._download_direct(url, opts)
        else:
            return self._download_ytdlp(url, opts)

    def _download_direct(self, url: str, opts: dict):
        out_dir = Path(opts.get("output_dir", str(Path.home() / "Downloads")))
        out_dir.mkdir(parents=True, exist_ok=True)

        headers = {"User-Agent": DEFAULT_UA}
        if opts.get("cookies"):
            cookies_path = Path(opts["cookies"])
            if cookies_path.exists():
                headers["Cookie"] = cookies_path.read_text(encoding="utf-8")
            else:
                headers["Cookie"] = opts["cookies"]

        proxies = None
        if opts.get("proxy"):
            proxies = {"http": opts["proxy"], "https": opts["proxy"]}

        try:
            r = requests.get(url, headers=headers, proxies=proxies, stream=True, timeout=30, allow_redirects=True)
            r.raise_for_status()
            total = int(r.headers.get("content-length", 0))
            filename = self._get_filename_from_response(r, url)
            filepath = out_dir / sanitize_filename(filename)

            mode = "wb"
            existing = 0
            if filepath.exists() and total > 0:
                existing = filepath.stat().st_size
                if existing < total:
                    headers["Range"] = f"bytes={existing}-"
                    r.close()
                    r = requests.get(url, headers=headers, proxies=proxies, stream=True, timeout=30)
                    r.raise_for_status()
                    mode = "ab"
                else:
                    return str(filepath)

            downloaded = existing
            start_time = time.time()
            with open(filepath, mode) as f:
                for chunk in r.iter_content(chunk_size=16 * 1024 * 1024):
                    if self.cancel_event.is_set():
                        return None
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if self.progress_callback and total > 0:
                            elapsed = time.time() - start_time
                            speed = downloaded / elapsed if elapsed > 0 else 0
                            self.progress_callback(downloaded, total, speed, filename)
            return str(filepath)
        except Exception as e:
            raise RuntimeError(f"Direct download failed: {e}")

    def _get_filename_from_response(self, r, url):
        cd = r.headers.get("content-disposition", "")
        if "filename=" in cd:
            match = re.search(r'filename[*]?=(?:UTF-8\'\')?"?([^\";]+)"?', cd)
            if match:
                return unquote(match.group(1))
        path = urlparse(url).path
        name = Path(path).name
        return name or "download"

    def _download_ytdlp(self, url: str, opts: dict):
        out_dir = Path(opts.get("output_dir", str(Path.home() / "Downloads")))
        out_dir.mkdir(parents=True, exist_ok=True)

        ydl_opts = {
            "outtmpl": str(out_dir / "%(title)s.%(ext)s"),
            "restrictfilenames": True,
            "noplaylist": False,
            "ignoreerrors": False,
            "no_warnings": False,
            "quiet": False,
            "http_headers": {"User-Agent": DEFAULT_UA},
            "concurrent_fragment_downloads": 16,
        }

        if opts.get("proxy"):
            ydl_opts["proxy"] = opts["proxy"]
        if opts.get("cookies") and Path(opts["cookies"]).exists():
            ydl_opts["cookiefile"] = opts["cookies"]

        fmt = opts.get("format", "video")
        quality = opts.get("quality", "720")
        audio_fmt = opts.get("audio_format", "mp3")

        if fmt in ("audio", "mp3"):
            ydl_opts["format"] = "bestaudio/best"
            ydl_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": audio_fmt if audio_fmt != "mp3" else "mp3",
                "preferredquality": "192",
            }]
            if opts.get("embed_metadata", True):
                ydl_opts["postprocessors"].append({"key": "FFmpegMetadata"})
            if opts.get("thumbnail"):
                ydl_opts["writethumbnail"] = True
                ydl_opts["postprocessors"].append({"key": "EmbedThumbnail"})
        else:
            height = quality if quality.isdigit() else "720"
            ydl_opts["format"] = f"bestvideo[height<={height}]+bestaudio/best[height<={height}]/best"

        if opts.get("subtitles"):
            ydl_opts["writesubtitles"] = True
            ydl_opts["writeautomaticsub"] = True
            ydl_opts["subtitleslangs"] = ["es", "en", "all"]

        if opts.get("playlist_limit", 0) > 0:
            ydl_opts["playlistend"] = int(opts["playlist_limit"])

        def progress_hook(d):
            if self.cancel_event.is_set():
                raise yt_dlp.utils.DownloadError("Cancelled by user")
            if d["status"] == "downloading":
                downloaded = d.get("downloaded_bytes", 0)
                total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
                speed = d.get("speed") or 0
                filename = d.get("filename", "")
                if self.progress_callback:
                    self.progress_callback(downloaded, total, speed, Path(filename).name)
            elif d["status"] == "finished":
                if self.progress_callback:
                    self.progress_callback(1, 1, 0, "Finished")

        ydl_opts["progress_hooks"] = [progress_hook]

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    filename = ydl.prepare_filename(info)
                    return filename
                return None
        except Exception as e:
            if "Cancelled" in str(e):
                return None
            raise RuntimeError(f"yt-dlp download failed: {e}")

class App(ctk.CTk if HAS_GUI else object):
    def __init__(self):
        if not HAS_GUI:
            print("CustomTkinter not installed. Run in CLI mode or install it.")
            sys.exit(1)
        super().__init__()
        self.title(f"DownloaderMD v{APP_VERSION}")
        self.geometry("900x700")
        self.minsize(700, 500)

        self.config = load_config()
        ctk.set_appearance_mode(self.config.get("theme", "dark"))
        ctk.set_default_color_theme("blue")

        self.downloader = Downloader(self.config)
        self.downloader.set_progress_callback(self.on_progress)
        self.current_thread = None

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self):
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(top, text="URL:", font=("Arial", 14)).pack(side="left", padx=5)
        self.url_entry = ctk.CTkEntry(top, placeholder_text="Pega el link aquí...", height=36)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=5)

        self.dl_btn = ctk.CTkButton(top, text="DESCARGAR", command=self.start_download, width=120, height=36)
        self.dl_btn.pack(side="left", padx=5)

        self.cancel_btn = ctk.CTkButton(top, text="CANCELAR", command=self.cancel_download, width=100, height=36, fg_color="red", state="disabled")
        self.cancel_btn.pack(side="left", padx=5)

        opts = ctk.CTkFrame(self)
        opts.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(opts, text="Formato:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.format_var = ctk.StringVar(value=self.config.get("format", "video"))
        ctk.CTkOptionMenu(opts, variable=self.format_var, values=["video", "audio"], width=100).grid(row=0, column=1, padx=5)

        ctk.CTkLabel(opts, text="Calidad:").grid(row=0, column=2, padx=5, sticky="w")
        self.quality_var = ctk.StringVar(value=self.config.get("quality", "720"))
        ctk.CTkOptionMenu(opts, variable=self.quality_var, values=["best", "2160", "1440", "1080", "720", "480", "360"], width=80).grid(row=0, column=3, padx=5)

        ctk.CTkLabel(opts, text="Audio:").grid(row=0, column=4, padx=5, sticky="w")
        self.audio_var = ctk.StringVar(value=self.config.get("audio_format", "mp3"))
        ctk.CTkOptionMenu(opts, variable=self.audio_var, values=["mp3", "m4a", "opus", "wav", "flac"], width=80).grid(row=0, column=5, padx=5)

        self.subs_var = ctk.BooleanVar(value=self.config.get("subtitles", False))
        ctk.CTkCheckBox(opts, text="Subs", variable=self.subs_var).grid(row=1, column=0, columnspan=2, padx=5, sticky="w")

        self.thumb_var = ctk.BooleanVar(value=self.config.get("thumbnail", False))
        ctk.CTkCheckBox(opts, text="Miniatura", variable=self.thumb_var).grid(row=1, column=2, columnspan=2, padx=5, sticky="w")

        dir_frame = ctk.CTkFrame(self)
        dir_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(dir_frame, text="Carpeta:").pack(side="left", padx=5)
        self.dir_entry = ctk.CTkEntry(dir_frame)
        self.dir_entry.insert(0, self.config.get("output_dir", ""))
        self.dir_entry.pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(dir_frame, text="Elegir", command=self.choose_dir, width=80).pack(side="left", padx=5)
        ctk.CTkButton(dir_frame, text="Abrir", command=self.open_folder, width=80).pack(side="left", padx=5)

        adv = ctk.CTkFrame(self)
        adv.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(adv, text="Cookies:").grid(row=0, column=0, padx=5, sticky="w")
        self.cookies_entry = ctk.CTkEntry(adv, width=200)
        self.cookies_entry.insert(0, self.config.get("cookies", ""))
        self.cookies_entry.grid(row=0, column=1, padx=5)
        ctk.CTkButton(adv, text="...", command=self.choose_cookies, width=40).grid(row=0, column=2)

        ctk.CTkLabel(adv, text="Proxy:").grid(row=0, column=3, padx=5, sticky="w")
        self.proxy_entry = ctk.CTkEntry(adv, width=200)
        self.proxy_entry.insert(0, self.config.get("proxy", ""))
        self.proxy_entry.grid(row=0, column=4, padx=5)

        prog_frame = ctk.CTkFrame(self)
        prog_frame.pack(fill="x", padx=10, pady=10)
        self.progress = ctk.CTkProgressBar(prog_frame)
        self.progress.pack(fill="x", padx=10, pady=5)
        self.progress.set(0)
        self.status_label = ctk.CTkLabel(prog_frame, text="Listo", font=("Arial", 12))
        self.status_label.pack(pady=5)

        hist_frame = ctk.CTkFrame(self)
        hist_frame.pack(fill="both", expand=True, padx=10, pady=5)
        ctk.CTkLabel(hist_frame, text="Historial reciente:", font=("Arial", 14, "bold")).pack(anchor="w", padx=5)
        self.history_box = ctk.CTkTextbox(hist_frame, height=150)
        self.history_box.pack(fill="both", expand=True, padx=5, pady=5)
        self.refresh_history()

        ctk.CTkButton(self, text="Cambiar tema", command=self.toggle_theme, width=120).pack(pady=5)

    def choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.dir_entry.get())
        if d:
            self.dir_entry.delete(0, "end")
            self.dir_entry.insert(0, d)

    def choose_cookies(self):
        f = filedialog.askopenfilename(filetypes=[("Cookies", "*.txt"), ("All", "*.*")])
        if f:
            self.cookies_entry.delete(0, "end")
            self.cookies_entry.insert(0, f)

    def open_folder(self):
        path = self.dir_entry.get()
        if path and Path(path).exists():
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform.startswith("linux"):
                subprocess.call(["xdg-open", path])
            else:
                subprocess.call(["open", path])

    def toggle_theme(self):
        current = ctk.get_appearance_mode()
        new = "light" if current == "Dark" else "dark"
        ctk.set_appearance_mode(new)
        self.config["theme"] = new
        save_config(self.config)

    def refresh_history(self):
        self.history_box.delete("1.0", "end")
        hist = load_history()
        for h in hist[:20]:
            self.history_box.insert("end", f"{h.get('time', '')} | {h.get('title', h.get('url', ''))[:80]}\n")

    def on_progress(self, downloaded, total, speed, name):
        if total > 0:
            pct = downloaded / total
            self.progress.set(pct)
            speed_mb = speed / (1024 * 1024) if speed else 0
            self.status_label.configure(text=f"{name} — {pct*100:.1f}% — {speed_mb:.2f} MB/s")
        else:
            self.status_label.configure(text=f"Descargando {name}...")

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Error", "Pega un URL primero")
            return

        opts = {
            "output_dir": self.dir_entry.get() or str(Path.home() / "Downloads"),
            "format": self.format_var.get(),
            "quality": self.quality_var.get(),
            "audio_format": self.audio_var.get(),
            "subtitles": self.subs_var.get(),
            "thumbnail": self.thumb_var.get(),
            "cookies": self.cookies_entry.get(),
            "proxy": self.proxy_entry.get(),
        }
        self.config.update(opts)
        save_config(self.config)

        self.dl_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.progress.set(0)
        self.status_label.configure(text="Iniciando...")

        self.downloader.cancel_event.clear()
        self.current_thread = threading.Thread(target=self._download_thread, args=(url, opts), daemon=True)
        self.current_thread.start()

    def _download_thread(self, url, opts):
        try:
            result = self.downloader.download(url, opts)
            if result:
                save_history({
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "url": url,
                    "title": Path(result).name,
                    "path": result
                })
                self.after(0, lambda: self.status_label.configure(text=f"¡Listo! {Path(result).name}"))
                self.after(0, self.refresh_history)
            else:
                self.after(0, lambda: self.status_label.configure(text="Cancelado"))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.after(0, lambda: self.status_label.configure(text="Error"))
        finally:
            self.after(0, lambda: self.dl_btn.configure(state="normal"))
            self.after(0, lambda: self.cancel_btn.configure(state="disabled"))

    def cancel_download(self):
        self.downloader.cancel()
        self.status_label.configure(text="Cancelando...")

    def on_close(self):
        if self.current_thread and self.current_thread.is_alive():
            self.downloader.cancel()
        self.destroy()

def main():
    parser = argparse.ArgumentParser(description=f"DownloaderMD v{APP_VERSION}")
    parser.add_argument("url", nargs="?", help="URL a descargar")
    parser.add_argument("--format", choices=["video", "audio", "mp3"], default="video")
    parser.add_argument("--quality", default="720")
    parser.add_argument("--audio-format", default="mp3")
    parser.add_argument("-o", "--output", default=None)
    parser.add_argument("--cookies", default="")
    parser.add_argument("--proxy", default="")
    parser.add_argument("--subtitles", action="store_true")
    parser.add_argument("--thumbnail", action="store_true")
    parser.add_argument("--playlist-limit", type=int, default=0)
    args = parser.parse_args()

    if args.url:
        cfg = load_config()
        if args.output:
            cfg["output_dir"] = args.output
        cfg.update({
            "format": args.format,
            "quality": args.quality,
            "audio_format": args.audio_format,
            "cookies": args.cookies,
            "proxy": args.proxy,
            "subtitles": args.subtitles,
            "thumbnail": args.thumbnail,
            "playlist_limit": args.playlist_limit,
        })
        dl = Downloader(cfg)
        def cli_progress(downloaded, total, speed, name):
            if total > 0:
                pct = downloaded / total * 100
                print(f"\r{pct:.1f}% - {name} - {speed/(1024*1024):.2f} MB/s", end="", flush=True)
        dl.set_progress_callback(cli_progress)
        try:
            result = dl.download(args.url)
            print(f"\nDescargado: {result}")
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        if not HAS_GUI:
            print("Instala customtkinter para la GUI: pip install customtkinter")
            sys.exit(1)
        app = App()
        app.mainloop()

if __name__ == "__main__":
    main()
