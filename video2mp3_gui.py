import os
import threading
import tkinter as tk
from tkinter import messagebox, filedialog, Toplevel, Listbox, Scrollbar, END
import subprocess
import json
import sys

YTDLP_PATH = os.path.join(os.path.dirname(sys.argv[0]), "yt-dlp_macos")

def format_duration(seconds):
    try:
        seconds = int(seconds)
        m, s = divmod(seconds, 60)
        h, m = divmod(m, 60)
        if h:
            return f"{h}:{m:02}:{s:02}"
        else:
            return f"{m}:{s:02}"
    except Exception:
        return "?"

def yt_search(query):
    try:
        result = subprocess.run(
            [YTDLP_PATH, f"ytsearch5:{query}", "-J"],
            capture_output=True, text=True, check=True
        )
        data = json.loads(result.stdout)
        entries = data.get("entries", [])
        return [
            {
                "title": e.get("title", "???"),
                "url": e.get("webpage_url", ""),
                "channel": e.get("channel", ""),
                "duration": format_duration(e.get("duration", 0))
            }
            for e in entries if e.get("webpage_url")
        ]
    except Exception as e:
        messagebox.showerror("Fehler", f"Suche fehlgeschlagen: {e}")
        return []

def open_search_dialog():
    search_term = search_entry.get().strip()
    if not search_term:
        messagebox.showwarning("Fehlender Suchbegriff", "Bitte gib einen Songtitel oder Künstler ein.")
        return

    # Ergebnisse holen (blockiert kurz die GUI)
    status_label.config(text="🔎 Suche läuft...")
    results = yt_search(search_term)
    status_label.config(text="")

    if not results:
        messagebox.showinfo("Keine Treffer", "Keine passenden Videos gefunden.")
        return

    # Dialogfenster für Auswahl
    def select_result(event=None):
        idx = result_listbox.curselection()
        if idx:
            entry = results[idx[0]]
            url_entry.delete(0, tk.END)
            url_entry.insert(0, entry["url"])
            dlg.destroy()

    dlg = Toplevel(root)
    dlg.title("Suchergebnisse")
    dlg.geometry("600x250")
    tk.Label(dlg, text=f"Top 5 Suchergebnisse für: {search_term}", font=("Arial", 12, "bold")).pack(pady=(8,2))
    
    scrollbar = Scrollbar(dlg)
    scrollbar.pack(side="right", fill="y")

    result_listbox = Listbox(dlg, width=80, height=7, font=("Arial", 12))
    for i, e in enumerate(results):
        txt = f'{i+1}. {e["title"]}  [{e["duration"]}]  — {e["channel"]}'
        result_listbox.insert(END, txt)
    result_listbox.pack(padx=12, pady=10, fill="both", expand=True)
    result_listbox.config(yscrollcommand=scrollbar.set)
    scrollbar.config(command=result_listbox.yview)
    result_listbox.bind("<Double-Button-1>", select_result)
    result_listbox.bind("<Return>", select_result)

    tk.Button(dlg, text="Auswahl übernehmen", font=("Arial", 12), command=select_result).pack(pady=(0,12))

def check_for_min_720p(url):
    try:
        result = subprocess.run(
            [YTDLP_PATH, "-J", url],
            capture_output=True, text=True, check=True
        )
        info = json.loads(result.stdout)
        formats = info.get("formats", [])
        has_720p = any(f.get("height", 0) >= 720 for f in formats if f.get("vcodec") != "none")
        return has_720p
    except Exception as e:
        print("Fehler beim Prüfen auf 720p:", e)
        return False

def download_audio(url, output_dir, force_any_quality=False):
    if not force_any_quality:
        if not check_for_min_720p(url):
            answer = messagebox.askyesno(
                "Qualität nicht verfügbar",
                "Es konnte kein Video mit mindestens 720p gefunden werden.\n"
                "Möchtest du dennoch die beste verfügbare Qualität laden?\n"
                "Ja = Dennoch laden  •  Nein = Abbrechen"
            )
            if not answer:
                return False, "Download abgebrochen (keine 720p-Qualität verfügbar)."
            force_any_quality = True

    if force_any_quality:
        ytdlp_format = "bestvideo+bestaudio/best"
    else:
        ytdlp_format = "bestvideo[height>=720]+bestaudio/best[height>=720]/best"

    cmd = [
        YTDLP_PATH, url,
        "-f", ytdlp_format,
        "-x", "--audio-format", "mp3",
        "-o", os.path.join(output_dir, "%(title)s.%(ext)s")
    ]
    try:
        subprocess.run(cmd, check=True)
        return True, "Download erfolgreich abgeschlossen."
    except subprocess.CalledProcessError as e:
        return False, f"Fehler beim Download: {e}"

def start_download():
    url = url_entry.get().strip()
    if not url:
        messagebox.showwarning("Fehlende URL", "Bitte gib eine gültige Video-URL ein.")
        return

    output_dir = output_dir_var.get()
    if not output_dir:
        messagebox.showwarning("Kein Zielordner", "Bitte wähle einen Zielordner aus.")
        return

    download_button.config(state="disabled")
    status_label.config(text="⏳ Download läuft...")

    def thread_target():
        success, message = download_audio(url, output_dir)
        download_button.config(state="normal")
        status_label.config(text="✅ Erfolgreich" if success else "❌ Fehler")
        if success:
            messagebox.showinfo("Fertig", message)
        else:
            messagebox.showerror("Fehler", message)

    threading.Thread(target=thread_target).start()

def choose_output_dir():
    directory = filedialog.askdirectory()
    if directory:
        output_dir_var.set(directory)

root = tk.Tk()
root.title("Video zu MP3 Konverter")
root.geometry("750x350")
root.resizable(False, False)

FONT_L = ("Arial", 14)
FONT_M = ("Arial", 12)

# --- Suchfeld + Button ---
frame_search = tk.Frame(root)
frame_search.pack(fill="x", padx=24, pady=(15, 2))

tk.Label(frame_search, text="Direkt nach Song/Video suchen:", font=FONT_L).pack(side="left")
search_entry = tk.Entry(frame_search, width=40, font=FONT_M)
search_entry.pack(side="left", padx=(8,6), ipady=2)
tk.Button(frame_search, text="Suchen", font=FONT_M, command=open_search_dialog).pack(side="left", padx=4)

# --- Video-URL ---
tk.Label(root, text="Video-URL (YouTube, Vimeo, etc.):", font=FONT_L).pack(anchor="w", pady=(10, 2), padx=24)
url_entry = tk.Entry(root, width=80, font=FONT_M)
url_entry.pack(padx=24, pady=(0, 8), fill="x")

# --- Zielordner ---
frame_dir = tk.Frame(root)
frame_dir.pack(padx=24, fill="x")

tk.Label(frame_dir, text="Zielordner für MP3-Datei:", font=FONT_L).pack(side="left")
output_dir_var = tk.StringVar()
output_dir_entry = tk.Entry(frame_dir, textvariable=output_dir_var, width=45, font=FONT_M)
output_dir_entry.pack(side="left", padx=10, fill="x", expand=True)
tk.Button(frame_dir, text="Durchsuchen...", font=FONT_M, command=choose_output_dir).pack(side="left", padx=8)

download_button = tk.Button(
    root,
    text="🎵 Konvertieren und Herunterladen",
    font=FONT_L,
    command=start_download
)
download_button.pack(pady=20, ipadx=15, ipady=8)

status_label = tk.Label(root, text="", fg="blue", font=FONT_M)
status_label.pack(pady=(0, 10))

root.mainloop()
