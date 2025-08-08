# Video2MP3 Konverter (macOS, Standalone)

**Lädt Musikvideos (YouTube, Vimeo, u.v.m.) als MP3 in bester Qualität herunter – einfach & grafisch!**

---

## **Funktionen**

- **Grafische Benutzeroberfläche:** Kein Terminal nötig.
- **Automatische Auswahl der besten Qualität (mind. 720p):**  
  Die App prüft, ob 720p oder besser verfügbar ist. Falls nicht, fragt sie nach, ob du trotzdem laden möchtest.
- **Konvertierung zu MP3** (ohne Extra-Software).
- **Zielordner frei wählbar.**
- **Kompatibel mit macOS 14.x und yt-dlp_macos Binary.**

---

## **Voraussetzungen**

- Im gleichen Ordner müssen liegen:
  - `video2mp3_gui.py` (dieses Script)
  - `yt-dlp_macos` (heruntergeladene yt-dlp Binary für macOS, [hier downloaden](https://github.com/yt-dlp/yt-dlp/releases) → „yt-dlp_macos“)
- Die Binary muss ausführbar sein:
  ```bash
  chmod +x yt-dlp_macos
