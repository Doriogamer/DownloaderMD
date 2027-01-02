# -*- coding: utf-8 -*-
"""DownloaderMD v1.96.0 — Motor completo (GUI + CLI + yt-dlp + descargas directas)."""

import os
import sys
import json
import time
import argparse
import threading
import urllib.parse
from pathlib import Path
from datetime import datetime

import requests
import customtkinter as ctk
from PIL import Image
import yt_dlp

APP_VERSION = "1.96.0"
DEFAULT_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/161.0.0.0 Safari/537.36"

SETTINGS_DIR = Path.home() / ".downloadermd"
SETTINGS_DIR.mkdir(exist_ok=True)
HISTORY_FILE = SETTINGS_DIR / "history.json"
SETTINGS_FILE = SETTINGS_DIR / "settings.json"

CHUNK_SIZE = 32 * 1024 * 1024  # 32 MB

def load_json(path, default):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return default

def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def sanitize_filename(name: str) -> str:
    invalid = '<>:"/\\|?*'
    for c in invalid:
        name = name.replace(c, "_")
    return name.strip() or "download"

def add_to_history(url, title, path, status="ok"):
    hist = load_json(HISTORY_FILE, [])
    hist.insert(0, {
        "time": datetime.now().isoformat(timespec="seconds"),
        "url": url,
        "title": title,
        "path": str(path),
        "status": status
    })
    hist = hist[:100]
    save_json(HISTORY_FILE, hist)

class Downloader:
    def __init__(self, progress_cb=None, cancel_event=None):
        self.progress_cb = progress_cb or (lambda *a, **k: None)
        self.cancel_event = cancel_event or threading.Event()

    def download_direct(self, url, dest_dir, filename=None, cookies=None, proxy=None):
        dest_dir = Path(dest_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)

        headers = {"User-Agent": DEFAULT_UA}
        session = requests.Session()
        if proxy:
            session.proxies = {"http": proxy, "https": proxy}

        try:
            r = session.head(url, headers=headers, allow_redirects=True, timeout=30)
            total = int(r.headers.get("content-length", 0))
            cd = r.headers.get("content-disposition", "")
            if "filename=" in cd and not filename:
                filename = cd.split("filename=")[-1].strip('"\'')
        except Exception:
            total = 0

        if not filename:
            filename = Path(urllib.parse.urlparse(url).path).name or "download.bin"
        filename = sanitize_filename(filename)
        filepath = dest_dir / filename

        mode = "ab" if filepath.exists() else "wb"
        downloaded = filepath.stat().st_size if filepath.exists() else 0
        if downloaded >= total and total > 0:
            self.progress_cb(100, 0, "Ya existe completo")
            return filepath

        headers["Range"] = f"bytes={downloaded}-"
        start = time.time()
        try:
            with session.get(url, headers=headers, stream=True, timeout=60) as r:
                r.raise_for_status()
                with open(filepath, mode) as f:
                    for chunk in r.iter_content(chunk_size=CHUNK_SIZE):
                        if self.cancel_event.is_set():
                            raise InterruptedError("Cancelado")
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            elapsed = time.time() - start
                            speed = downloaded / elapsed if elapsed > 0 else 0
                            pct = (downloaded / total * 100) if total else 0
                            self.progress_cb(pct, speed, f"{downloaded//1024//1024} MB")
            add_to_history(url, filename, filepath)
            return filepath
        except Exception as e:
            add_to_history(url, filename, filepath, status=str(e))
            raise

    def download_ytdlp(self, url, dest_dir, fmt="video", quality="best", audio_format="mp3",
                       subtitles=False, thumbnail=False, cookies=None, proxy=None,
                       playlist_limit=None):
        dest_dir = Path(dest_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)

        ydl_opts = {
            "outtmpl": str(dest_dir / "%(title)s.%(ext)s"),
            "restrictfilenames": True,
            "noplaylist": playlist_limit is None,
            "playlistend": playlist_limit,
            "quiet": True,
            "no_warnings": True,
            "progress_hooks": [self._ydl_hook],
            "concurrent_fragment_downloads": 32,
            "http_headers": {"User-Agent": DEFAULT_UA},
        }
        if proxy:
            ydl_opts["proxy"] = proxy
        if cookies and Path(cookies).exists():
            ydl_opts["cookiefile"] = cookies

        if fmt == "audio":
            ydl_opts["format"] = "bestaudio/best"
            ydl_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": audio_format,
                "preferredquality": "0",
            }]
        else:
            if quality == "best":
                ydl_opts["format"] = "bv*+ba/b"
            else:
                h = quality.replace("p", "")
                ydl_opts["format"] = f"bv*[height<={h}]+ba/b[height<={h}]"

        if subtitles:
            ydl_opts["writesubtitles"] = True
            ydl_opts["subtitleslangs"] = ["es", "en", "all"]
            ydl_opts["writeautomaticsub"] = True
        if thumbnail:
            ydl_opts["writethumbnail"] = True

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get("title", "video") if info else "video"
                add_to_history(url, title, dest_dir)
                return dest_dir
        except Exception as e:
            add_to_history(url, "error", dest_dir, status=str(e))
            raise

    def _ydl_hook(self, d):
        if self.cancel_event.is_set():
            raise yt_dlp.utils.DownloadError("Cancelado por el usuario")
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            speed = d.get("speed") or 0
            pct = (downloaded / total * 100) if total else 0
            self.progress_cb(pct, speed, d.get("_percent_str", ""))
        elif d["status"] == "finished":
            self.progress_cb(100, 0, "Finalizado")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"DownloaderMD v{APP_VERSION}")
        self.geometry("780x560")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.cancel_event = threading.Event()
        self.downloader = Downloader(self.on_progress, self.cancel_event)
        self.thread = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        ctk.CTkLabel(self, text="DownloaderMD", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, pady=(12, 4))

        self.url_entry = ctk.CTkEntry(self, placeholder_text="Pega el enlace aquí (YouTube, TikTok, link directo...)")
        self.url_entry.grid(row=1, column=0, padx=20, pady=8, sticky="ew")

        opts = ctk.CTkFrame(self)
        opts.grid(row=2, column=0, padx=20, pady=4, sticky="ew")
        opts.grid_columnconfigure((0,1,2,3), weight=1)

        self.format_var = ctk.StringVar(value="video")
        ctk.CTkOptionMenu(opts, values=["video", "audio"], variable=self.format_var).grid(row=0, column=0, padx=4, pady=4)
        self.quality_var = ctk.StringVar(value="best")
        ctk.CTkOptionMenu(opts, values=["best", "2160p", "1440p", "1080p", "720p", "480p"], variable=self.quality_var).grid(row=0, column=1, padx=4)
        self.audio_fmt = ctk.StringVar(value="mp3")
        ctk.CTkOptionMenu(opts, values=["mp3", "m4a", "opus", "wav", "flac"], variable=self.audio_fmt).grid(row=0, column=2, padx=4)

        self.subs_var = ctk.BooleanVar()
        ctk.CTkCheckBox(opts, text="Subs", variable=self.subs_var).grid(row=0, column=3, padx=4)
        self.thumb_var = ctk.BooleanVar()
        ctk.CTkCheckBox(opts, text="Miniatura", variable=self.thumb_var).grid(row=1, column=3, padx=4)

        self.dest_entry = ctk.CTkEntry(self, placeholder_text="Carpeta destino")
        self.dest_entry.insert(0, str(Path.home() / "Downloads"))
        self.dest_entry.grid(row=3, column=0, padx=20, pady=4, sticky="ew")

        btns = ctk.CTkFrame(self)
        btns.grid(row=4, column=0, padx=20, pady=8, sticky="ew")
        self.dl_btn = ctk.CTkButton(btns, text="DESCARGAR", command=self.start_download)
        self.dl_btn.pack(side="left", padx=4)
        self.cancel_btn = ctk.CTkButton(btns, text="CANCELAR", command=self.cancel, fg_color="red", state="disabled")
        self.cancel_btn.pack(side="left", padx=4)
        ctk.CTkButton(btns, text="Abrir carpeta", command=self.open_folder).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="Limpiar", command=self.clear).pack(side="left", padx=4)

        self.progress = ctk.CTkProgressBar(self)
        self.progress.grid(row=5, column=0, padx=20, pady=4, sticky="ew")
        self.progress.set(0)
        self.status = ctk.CTkLabel(self, text="Listo")
        self.status.grid(row=6, column=0, pady=4)

        self.history_box = ctk.CTkTextbox(self, height=140)
        self.history_box.grid(row=7, column=0, padx=20, pady=8, sticky="nsew")
        self.load_history()

    def on_progress(self, pct, speed, extra=""):
        def upd():
            self.progress.set(pct / 100)
            spd = f"{speed/1024/1024:.1f} MB/s" if speed else ""
            self.status.configure(text=f"{pct:.1f}%  {spd}  {extra}")
        self.after(0, upd)

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            return
        self.cancel_event.clear()
        self.dl_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.progress.set(0)
        self.status.configure(text="Iniciando...")

        def worker():
            try:
                dest = self.dest_entry.get() or str(Path.home() / "Downloads")
                if any(x in url for x in ("youtube.com", "youtu.be", "tiktok", "instagram", "twitter", "x.com", "facebook", "vimeo", "twitch", "soundcloud")) or "playlist" in url:
                    self.downloader.download_ytdlp(
                        url, dest,
                        fmt=self.format_var.get(),
                        quality=self.quality_var.get(),
                        audio_format=self.audio_fmt.get(),
                        subtitles=self.subs_var.get(),
                        thumbnail=self.thumb_var.get(),
                    )
                else:
                    self.downloader.download_direct(url, dest)
                self.after(0, lambda: self.status.configure(text="Completado"))
                self.after(0, self.load_history)
            except Exception as e:
                self.after(0, lambda: self.status.configure(text=f"Error: {e}"))
            finally:
                self.after(0, lambda: self.dl_btn.configure(state="normal"))
                self.after(0, lambda: self.cancel_btn.configure(state="disabled"))

        self.thread = threading.Thread(target=worker, daemon=True)
        self.thread.start()

    def cancel(self):
        self.cancel_event.set()
        self.status.configure(text="Cancelando...")

    def open_folder(self):
        path = self.dest_entry.get() or str(Path.home() / "Downloads")
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            os.system(f'open "{path}"')
        else:
            os.system(f'xdg-open "{path}"')

    def clear(self):
        self.url_entry.delete(0, "end")
        self.progress.set(0)
        self.status.configure(text="Listo")

    def load_history(self):
        hist = load_json(HISTORY_FILE, [])
        self.history_box.delete("1.0", "end")
        for h in hist[:15]:
            self.history_box.insert("end", f"{h.get('time','')} | {h.get('title','')} | {h.get('status','')}\n")

def main():
    parser = argparse.ArgumentParser(description=f"DownloaderMD v{APP_VERSION}")
    parser.add_argument("url", nargs="?", help="URL a descargar")
    parser.add_argument("-o", "--output", default=str(Path.home() / "Downloads"), help="Carpeta destino")
    parser.add_argument("--format", choices=["video", "audio"], default="video")
    parser.add_argument("--quality", default="best")
    parser.add_argument("--audio-format", default="mp3")
    parser.add_argument("--subtitles", action="store_true")
    parser.add_argument("--thumbnail", action="store_true")
    parser.add_argument("--cookies", help="Ruta a cookies.txt")
    parser.add_argument("--proxy", help="Proxy http/https")
    parser.add_argument("--version", action="version", version=APP_VERSION)
    args = parser.parse_args()

    if args.url:
        dl = Downloader()
        try:
            if any(x in args.url for x in ("youtube", "youtu.be", "tiktok", "instagram", "twitter", "x.com")):
                dl.download_ytdlp(args.url, args.output, args.format, args.quality, args.audio_format,
                                  args.subtitles, args.thumbnail, args.cookies, args.proxy)
            else:
                dl.download_direct(args.url, args.output, cookies=args.cookies, proxy=args.proxy)
            print("Descarga completada")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        app = App()
        app.mainloop()

if __name__ == "__main__":
    main()
