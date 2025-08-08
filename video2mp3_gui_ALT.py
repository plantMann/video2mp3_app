import os
import threading
import tkinter as tk
from tkinter import messagebox, filedialog
import subprocess

def download_audio(url, output_dir):
    cmd = [
        "./yt-dlp_macos", url,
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

# ------------- GUI-SETUP -------------
root = tk.Tk()
root.title("Video zu MP3 Konverter")
root.geometry("700x280")
root.resizable(False, False)

FONT_L = ("Arial", 14)
FONT_M = ("Arial", 12)

# --- Video-URL ---
tk.Label(root, text="Video-URL (YouTube, Vimeo, etc.):", font=FONT_L).pack(anchor="w", pady=(15, 3), padx=24)
url_entry = tk.Entry(root, width=70, font=FONT_M)
url_entry.pack(padx=24, pady=(0, 10), fill="x")

# --- Zielordner ---
frame_dir = tk.Frame(root)
frame_dir.pack(padx=24, fill="x")

tk.Label(frame_dir, text="Zielordner für MP3-Datei:", font=FONT_L).pack(side="left")
output_dir_var = tk.StringVar()
output_dir_entry = tk.Entry(frame_dir, textvariable=output_dir_var, width=45, font=FONT_M)
output_dir_entry.pack(side="left", padx=10, fill="x", expand=True)
tk.Button(frame_dir, text="Durchsuchen...", font=FONT_M, command=choose_output_dir).pack(side="left", padx=8)

# --- Download Button ---
download_button = tk.Button(
    root,
    text="🎵 Konvertieren und Herunterladen",
    font=FONT_L,
    command=start_download
)
download_button.pack(pady=24, ipadx=15, ipady=8)  # ipadx/ipady vergrößert Klickbereich

# --- Status Label ---
status_label = tk.Label(root, text="", fg="blue", font=FONT_M)
status_label.pack(pady=(0, 10))

root.mainloop()
