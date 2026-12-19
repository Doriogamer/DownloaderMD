#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DownloaderMD engine - GUI + CLI downloader based on yt-dlp."""

import argparse
import json
import os
import re
import sys
import threading
import time
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

try:
    import customtkinter as ctk
    from tkinter import filedialog, messagebox
    HAS_GUI = True
except ImportError:
    HAS_GUI = False

import requests
import yt_dlp

APP_VERSION = "1.84.0"
SETTINGS_DIR = Path.home() / ".downloadermd"
SETTINGS_DIR.mkdir(exist_ok=True)
HISTORY_FILE = SETTINGS_DIR / "history.json"
CONFIG_FILE = SETTINGS_DIR / "config.json"

DEFAULT_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/166.0.0.0 Safari/537.36"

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
        "proxy": ""
    }

def save_config(cfg):
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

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
    HISTORY_FILE.write_text(json.dumps(hist, indent=2), encoding="utf-8")

def clear_history():
    HISTORY_FILE.write_text("[]", encoding="utf-8")

def _filename_from_cd(cd_header: str) -> str | None:
    if not cd_header:
        return None
    m = re.search(r"filename\*\s*=\s*([^;]+)", cd_header, re.IGNORECASE)
    if m:
        val = m.group(1).strip().strip('"')
        if val.lower().startswith("utf-8''"):
            val = unquote(val[7:])
        return val
    m = re.search(r"filename\s*=\s*([^;]+)", cd_header, re.IGNORECASE)
    if m:
        return m.group(1).strip().strip('"')
    return None

def sanitize_filename(name: str) -> str:
    """Remove characters invalid on Windows and other systems."""
    invalid = '<>:"/\\|?*'
    for c in invalid:
        name = name.replace(c, "_")
    name = name.strip(". ")
    return name or "download"

class Downloader:
    def __init__(self, url, output_dir, format_="video", quality="720", audio_format="mp3", audio_quality="320",
                 cookies=None, proxy=None, extra_opts=None, subtitles=False, thumbnail=False):
        self.url = url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.format = format_
        self.quality = quality
        self.audio_format = audio_format
        self.audio_quality = audio_quality
        self.cookies = cookies
        self.proxy = proxy
        self.extra_opts = extra_opts or {}
        self.subtitles = subtitles
        self.thumbnail = thumbnail
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def is_direct_link(self):
        video_sites = ("youtube", "youtu.be", "tiktok", "instagram", "twitter", "x.com", "facebook", "vimeo", "twitch", "soundcloud", "reddit", "dailymotion", "bilibili", "threads", "rumble", "odysee", "kick.com", "twitch.tv", "nicovideo", "bitchute", "streamable", "imgur", "patreon")
        lower = self.url.lower()
        if any(s in lower for s in video_sites):
            return False
        extensions = (".mp4", ".mkv", ".webm", ".mp3", ".m4a", ".zip", ".rar", ".pdf", ".exe", ".iso", ".7z", ".flac", ".wav", ".ogg", ".aac", ".jpg", ".png", ".gif", ".tar", ".gz", ".webp", ".avif", ".mov", ".avi", ".epub", ".cbz", ".cbr", ".srt", ".vtt", ".ass", ".m3u8", ".ts")
        return any(lower.endswith(ext) for ext in extensions) or any(f".{ext}?" in lower for ext in [e[1:] for e in extensions])

    def download(self, progress_callback=None):
        if self.is_direct_link():
            return self._download_direct(progress_callback)
        else:
            return self._download_ytdlp(progress_callback)

    def _download_direct(self, progress_callback):
        headers = {"User-Agent": DEFAULT_UA}
        raw_name = self.url.split("/")[-1].split("?")[0]
        filename = sanitize_filename(unquote(raw_name) or "download")
        local_filename = self.output_dir / filename
        resume_pos = local_filename.stat().st_size if local_filename.exists() else 0
        if resume_pos:
            headers["Range"] = f"bytes={resume_pos}-"

        session = requests.Session()
        if self.proxy:
            session.proxies = {"http": self.proxy, "https": self.proxy}

        for attempt in range(10):
            if self._cancel:
                raise RuntimeError("Descarga cancelada")
            try:
                with session.get(self.url, headers=headers, stream=True, timeout=300, allow_redirects=True) as r:
                    r.raise_for_status()
                    cd = r.headers.get("content-disposition") or r.headers.get("Content-Disposition")
                    better = _filename_from_cd(cd)
                    if better:
                        better = sanitize_filename(better)
                        if better != filename:
                            filename = better
                            local_filename = self.output_dir / filename
                            if local_filename.exists():
                                resume_pos = local_filename.stat().st_size
                                if resume_pos and r.status_code != 206:
                                    headers["Range"] = f"bytes={resume_pos}-"

                    total = int(r.headers.get("content-length", 0))
                    if r.status_code == 206:
                        total += resume_pos
                    else:
                        resume_pos = 0

                    downloaded = resume_pos
                    mode = "ab" if resume_pos else "wb"
                    start_time = time.time()
                    with open(local_filename, mode) as f:
                        for chunk in r.iter_content(chunk_size=8 * 1024 * 1024):
                            if self._cancel:
                                raise RuntimeError("Descarga cancelada")
                            if chunk:
                                f.write(chunk)
                                downloaded += len(chunk)
                                elapsed = time.time() - start_time
                                speed = downloaded / elapsed if elapsed > 0 else 0
                                if progress_callback and total:
                                    progress_callback(min(100.0, downloaded / total * 100), speed)
                                elif progress_callback and not total:
                                    progress_callback(-1, speed)
                    return str(local_filename)
            except Exception as e:
                if self._cancel or attempt == 9:
                    raise RuntimeError(f"Descarga directa falló después de 10 intentos: {e}")
                time.sleep(min(2 ** attempt, 30))
        return str(local_filename)

    def _download_ytdlp(self, progress_callback):
        ydl_opts = {
            "outtmpl": str(self.output_dir / "%(title)s.%(ext)s"),
            "quiet": True,
            "no_warnings": True,
            "http_headers": {"User-Agent": DEFAULT_UA},
            "concurrent_fragment_downloads": 16,
            "retries": 20,
            "fragment_retries": 20,
            "socket_timeout": 60,
        }
        if self.proxy:
            ydl_opts["proxy"] = self.proxy
        if self.cookies:
            ydl_opts["cookiefile"] = self.cookies

        if self.format == "audio":
            ydl_opts["format"] = "bestaudio/best"
            ydl_opts["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": self.audio_format,
                    "preferredquality": self.audio_quality,
                },
                {"key": "FFmpegMetadata"},
                {"key": "EmbedThumbnail"} if self.thumbnail else None,
            ]
            ydl_opts["postprocessors"] = [pp for pp in ydl_opts["postprocessors"] if pp]
        else:
            if self.quality.isdigit():
                ydl_opts["format"] = f"bestvideo[height<={self.quality}]+bestaudio/best[height<={self.quality}]/best"
            else:
                ydl_opts["format"] = "best"

        if self.subtitles:
            ydl_opts["writesubtitles"] = True
            ydl_opts["writeautomaticsub"] = True
            ydl_opts["subtitleslangs"] = ["es", "en", "all"]

        if self.thumbnail:
            ydl_opts["writethumbnail"] = True

        ydl_opts.update(self.extra_opts)

        def hook(d):
            if self._cancel:
                raise yt_dlp.utils.DownloadError("Descarga cancelada por el usuario")
            if d["status"] == "downloading" and progress_callback:
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                downloaded = d.get("downloaded_bytes", 0)
                speed = d.get("speed") or 0
                if total:
                    progress_callback(downloaded / total * 100, speed)
                else:
                    progress_callback(-1, speed)

        ydl_opts["progress_hooks"] = [hook]

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(self.url, download=True)
            return ydl.prepare_filename(info)

class DownloaderGUI(ctk.CTk if HAS_GUI else object):
    def __init__(self):
        if not HAS_GUI:
            print("customtkinter no instalado. Usa la CLI.")
            return
        super().__init__()
        self.title(f"DownloaderMD v{APP_VERSION}")
        self.geometry("860x720")
        mode = self.cfg.get("theme", "dark")
        ctk.set_appearance_mode(mode)
        ctk.set_default_color_theme("blue")

        self.cfg = load_config()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.current_dl = None

        self.url_entry = ctk.CTkEntry(self, placeholder_text="Pega el link aquí (YouTube, TikTok, link directo...)", width=680)
        self.url_entry.pack(pady=10, padx=20)

        opts = ctk.CTkFrame(self)
        opts.pack(pady=5, fill="x", padx=20)

        self.format_var = ctk.StringVar(value=self.cfg.get("format", "video"))
        ctk.CTkRadioButton(opts, text="Video", variable=self.format_var, value="video").pack(side="left", padx=10)
        ctk.CTkRadioButton(opts, text="Audio", variable=self.format_var, value="audio").pack(side="left", padx=10)

        self.quality_var = ctk.StringVar(value=self.cfg.get("quality", "720"))
        ctk.CTkComboBox(opts, values=["360", "480", "720", "1080", "1440", "2160", "best"], variable=self.quality_var, width=90).pack(side="left", padx=5)

        self.audio_format_var = ctk.StringVar(value=self.cfg.get("audio_format", "mp3"))
        ctk.CTkComboBox(opts, values=["mp3", "m4a", "opus", "wav", "flac"], variable=self.audio_format_var, width=80).pack(side="left", padx=5)

        self.subtitles_var = ctk.BooleanVar(value=self.cfg.get("subtitles", False))
        ctk.CTkCheckBox(opts, text="Subs", variable=self.subtitles_var).pack(side="left", padx=5)

        self.thumbnail_var = ctk.BooleanVar(value=self.cfg.get("thumbnail", False))
        ctk.CTkCheckBox(opts, text="Thumb", variable=self.thumbnail_var).pack(side="left", padx=5)

        self.folder_btn = ctk.CTkButton(opts, text="Carpeta", command=self.choose_folder, width=70)
        self.folder_btn.pack(side="left", padx=5)
        self.folder_label = ctk.CTkLabel(opts, text=self.cfg.get("output_dir", "Downloads")[-30:])
        self.folder_label.pack(side="left", padx=5)
        self.open_btn = ctk.CTkButton(opts, text="Abrir", command=self.open_folder, width=50)
        self.open_btn.pack(side="left", padx=5)
        self.theme_btn = ctk.CTkButton(opts, text="Tema", command=self.toggle_theme, width=50)
        self.theme_btn.pack(side="left", padx=5)

        adv = ctk.CTkFrame(self)
        adv.pack(pady=5, fill="x", padx=20)
        ctk.CTkLabel(adv, text="Cookies:").pack(side="left", padx=5)
        self.cookies_entry = ctk.CTkEntry(adv, placeholder_text="archivo cookies.txt (opcional)", width=200)
        self.cookies_entry.insert(0, self.cfg.get("cookies", ""))
        self.cookies_entry.pack(side="left", padx=5)
        ctk.CTkButton(adv, text="...", width=30, command=self.choose_cookies).pack(side="left")

        ctk.CTkLabel(adv, text="Proxy:").pack(side="left", padx=(15,5))
        self.proxy_entry = ctk.CTkEntry(adv, placeholder_text="http://proxy:puerto", width=160)
        self.proxy_entry.insert(0, self.cfg.get("proxy", ""))
        self.proxy_entry.pack(side="left", padx=5)

        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=8)
        self.dl_btn = ctk.CTkButton(btn_frame, text="DESCARGAR", command=self.start_download, height=40, width=160)
        self.dl_btn.pack(side="left", padx=5)
        self.cancel_btn = ctk.CTkButton(btn_frame, text="CANCELAR", command=self.cancel_download, height=40, width=120, fg_color="#c0392b")
        self.cancel_btn.pack(side="left", padx=5)
        self.clear_btn = ctk.CTkButton(btn_frame, text="Limpiar historial", command=self.clear_hist, width=130, fg_color="gray")
        self.clear_btn.pack(side="left", padx=5)

        self.progress = ctk.CTkProgressBar(self)
        self.progress.pack(pady=5, padx=20, fill="x")
        self.progress.set(0)
        self.status = ctk.CTkLabel(self, text="Listo")
        self.status.pack(pady=5)

        self.history_box = ctk.CTkTextbox(self, height=220)
        self.history_box.pack(pady=10, padx=20, fill="both", expand=True)
        self.refresh_history()

    def toggle_theme(self):
        current = ctk.get_appearance_mode().lower()
        new_mode = "light" if current == "dark" else "dark"
        ctk.set_appearance_mode(new_mode)
        self.cfg["theme"] = new_mode
        save_config(self.cfg)

    def open_folder(self):
        folder = self.cfg.get("output_dir", str(Path.home() / "Downloads"))
        if Path(folder).exists():
            if sys.platform == "win32":
                os.startfile(folder)
            elif sys.platform == "darwin":
                subprocess.call(["open", folder])
            else:
                subprocess.call(["xdg-open", folder])
        else:
            messagebox.showwarning("Error", "La carpeta no existe")

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.cfg.get("output_dir"))
        if folder:
            self.cfg["output_dir"] = folder
            self.folder_label.configure(text=folder[-40:])
            save_config(self.cfg)

    def choose_cookies(self):
        f = filedialog.askopenfilename(filetypes=[("Cookies", "*.txt"), ("Todos", "*.*")])
        if f:
            self.cookies_entry.delete(0, "end")
            self.cookies_entry.insert(0, f)

    def refresh_history(self):
        hist = load_history()
        self.history_box.delete("1.0", "end")
        for h in hist[:20]:
            self.history_box.insert("end", f"{h.get('time', '')} - {h.get('title', h.get('url', ''))[:90]}\n")

    def clear_hist(self):
        clear_history()
        self.refresh_history()
        self.status.configure(text="Historial limpiado")

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Error", "Pega un link primero")
            return
        self.dl_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.status.configure(text="Descargando...")
        self.progress.set(0)
        threading.Thread(target=self._do_download, args=(url,), daemon=True).start()

    def cancel_download(self):
        if self.current_dl:
            self.current_dl.cancel()
            self.status.configure(text="Cancelando...")

    def _do_download(self, url):
        try:
            cookies = self.cookies_entry.get().strip() or None
            proxy = self.proxy_entry.get().strip() or None
            self.current_dl = Downloader(
                url=url,
                output_dir=self.cfg.get("output_dir", str(Path.home() / "Downloads")),
                format_=self.format_var.get(),
                quality=self.quality_var.get(),
                audio_format=self.audio_format_var.get(),
                cookies=cookies,
                proxy=proxy,
                subtitles=self.subtitles_var.get(),
                thumbnail=self.thumbnail_var.get(),
            )
            def cb(p, speed=0):
                if p < 0:
                    self.after(0, lambda: self.progress.configure(mode="indeterminate"))
                    self.after(0, lambda: self.progress.start())
                    spd = f" | {speed/1024/1024:.1f} MB/s" if speed else ""
                    self.after(0, lambda: self.status.configure(text=f"Descargando...{spd}"))
                else:
                    self.after(0, lambda: self.progress.stop())
                    self.after(0, lambda: self.progress.configure(mode="determinate"))
                    self.after(0, lambda: self.progress.set(p / 100))
                    spd = f" | {speed/1024/1024:.1f} MB/s" if speed else ""
                    self.after(0, lambda: self.status.configure(text=f"Descargando {p:.1f}%{spd}"))
            result = self.current_dl.download(cb)
            entry = {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "url": url,
                "title": Path(result).stem if result else url,
                "path": result
            }
            save_history(entry)
            self.after(0, lambda: self.status.configure(text=f"Completado: {Path(result).name}"))
            self.after(0, self.refresh_history)
        except Exception as e:
            err = str(e)
            if "cancel" in err.lower():
                self.after(0, lambda: self.status.configure(text="Cancelado"))
            else:
                self.after(0, lambda: messagebox.showerror("Error", err))
                self.after(0, lambda: self.status.configure(text="Error"))
        finally:
            self.current_dl = None
            self.after(0, lambda: self.dl_btn.configure(state="normal"))
            self.after(0, lambda: self.cancel_btn.configure(state="disabled"))
            self.after(0, lambda: self.progress.stop())

    def on_close(self):
        self.cfg["format"] = self.format_var.get()
        self.cfg["quality"] = self.quality_var.get()
        self.cfg["audio_format"] = self.audio_format_var.get()
        self.cfg["subtitles"] = self.subtitles_var.get()
        self.cfg["thumbnail"] = self.thumbnail_var.get()
        self.cfg["cookies"] = self.cookies_entry.get().strip()
        self.cfg["proxy"] = self.proxy_entry.get().strip()
        self.cfg["theme"] = ctk.get_appearance_mode().lower()
        save_config(self.cfg)
        self.destroy()

def main():
    parser = argparse.ArgumentParser(description=f"DownloaderMD v{APP_VERSION}")
    parser.add_argument("url", nargs="?", help="URL a descargar")
    parser.add_argument("-o", "--output", default=None, help="Carpeta de salida")
    parser.add_argument("--format", choices=["video", "audio", "mp3"], default="video")
    parser.add_argument("--quality", default="720")
    parser.add_argument("--audio-format", default="mp3")
    parser.add_argument("--audio-quality", default="320")
    parser.add_argument("--cookies", default=None)
    parser.add_argument("--proxy", default=None)
    parser.add_argument("--subtitles", action="store_true", help="Descargar subtítulos")
    parser.add_argument("--thumbnail", action="store_true", help="Descargar miniatura")
    parser.add_argument("--show-history", action="store_true")
    args = parser.parse_args()

    if args.show_history:
        for h in load_history():
            print(h)
        return

    if not args.url:
        if HAS_GUI:
            app = DownloaderGUI()
            app.mainloop()
        else:
            parser.print_help()
        return

    cfg = load_config()
    out = args.output or cfg.get("output_dir")
    dl = Downloader(
        url=args.url,
        output_dir=out,
        format_="audio" if args.format in ("audio", "mp3") else "video",
        quality=args.quality,
        audio_format=args.audio_format if args.format in ("audio", "mp3") else "mp3",
        audio_quality=args.audio_quality,
        cookies=args.cookies or cfg.get("cookies") or None,
        proxy=args.proxy or cfg.get("proxy") or None,
        subtitles=args.subtitles or cfg.get("subtitles", False),
        thumbnail=args.thumbnail or cfg.get("thumbnail", False),
    )
    print(f"Descargando {args.url} ...")
    try:
        result = dl.download()
        print(f"Completado: {result}")
        save_history({
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "url": args.url,
            "title": Path(result).stem if result else args.url,
            "path": result
        })
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
