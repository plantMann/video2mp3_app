import os
import threading
import tkinter as tk
from tkinter import messagebox, filedialog
import subprocess
import json

# --- Funktion prüft, ob min. 720p verfügbar ---
def check_for_min_720p(url):
    try:
        result = subprocess.run(
            ["./yt-dlp_macos", "-J", url],
            capture_output=True, text=True, check=True
        )
        info = json.loads(result.stdout)
        formats = info.get("formats", [])
        has_720p = any(f.get("height", 0) >= 720 for f in formats if f.get("vcodec") != "none")
        return has_720p
    except Exception as e:
        print("Fehler beim Prüfen auf 720p:", e)
        return False

# --- Download/Convert ---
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
            # Download mit jeder Qualität erlauben
            force_any_quality = True

    # yt-dlp Aufruf
    if force_any_quality:
        ytdlp_format = "bestvideo+bestaudio/best"
    else:
        ytdlp_format = "bestvideo[height>=720]+bestaudio/best[height>=720]/best"

    cmd = [
        "./yt-dlp_macos", url,
        "-f", ytdlp_format,
        "-x", "--audio-format", "mp3",
        "-o", os.path.join(output_dir, "%(title)s.%(ext)s")
    ]
    try:
        subprocess.run(cmd, check=True)
        return True, "Download erfolgreich abgeschlossen."
    except subprocess.CalledProcessError as e:
        return False, f"Fehler beim Download: {e}"

# --- Download-Button-Aktion ---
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

# --------- GUI-SETUP ---------
root = tk.Tk()
root.title("Video zu MP3 Konverter")
root.geometry("700x280")
root.resizable(False, False)

FONT_L = ("Arial", 14)
FONT_M = ("Arial", 12)

tk.Label(root, text="Video-URL (YouTube, Vimeo, etc.):", font=FONT_L).pack(anchor="w", pady=(15, 3), padx=24)
url_entry = tk.Entry(root, width=70, font=FONT_M)
url_entry.pack(padx=24, pady=(0, 10), fill="x")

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
download_button.pack(pady=24, ipadx=15, ipady=8)

status_label = tk.Label(root, text="", fg="blue", font=FONT_M)
status_label.pack(pady=(0, 10))

root.mainloop()
