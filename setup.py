from setuptools import setup

APP = ['video2mp3_gui.py']
DATA_FILES = ['yt-dlp_macos']
OPTIONS = {
    'argv_emulation': True,
    'packages': ['tkinter'],
    'iconfile': None,  # Hier könntest du später ein eigenes Icon angeben!
    'plist': {
        'CFBundleName': 'Video2MP3',
        'CFBundleDisplayName': 'Video zu MP3 Konverter',
        'CFBundleIdentifier': 'de.schnittenberg.video2mp3',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleVersion': '1.0.0',
        'NSHighResolutionCapable': True
    },
}

setup(
    app=APP,
    data_files=[('', DATA_FILES)],
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
