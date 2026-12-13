#!/usr/bin/env python3
"""Macht aus dem OBS-Quellcode die Aufname-App. Aufruf: python apply.py <obs-ordner>

Jede Ersetzung muss genau einmal passen, sonst bricht das Skript ab.
So faellt bei einem OBS-Update sofort auf, wenn etwas nicht mehr stimmt.
"""
import pathlib
import re
import shutil
import sys

obs = pathlib.Path(sys.argv[1]).resolve()
overlay = pathlib.Path(__file__).resolve().parent.parent / "overlay"


def replace(path, old, new):
    file = obs / path
    text = file.read_text(encoding="utf-8")
    if text.count(old) != 1:
        sys.exit(f"FEHLER: {path}: {text.count(old)} Treffer fuer {old!r}")
    file.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


# 1. Unnoetige Module nicht mehr bauen
MODULES = "plugins/CMakeLists.txt"
for name in ["aja", "aja-output-ui", "decklink", "decklink-captions", "decklink-output-ui",
             "frontend-tools", "nv-filters", "obs-nvenc", "obs-vst", "vlc-video"]:
    file = obs / MODULES
    text = file.read_text(encoding="utf-8")
    text, hits = re.subn(rf"add_core_module\(\s*{name}(?=[\s)])[^)]*\)", f"# entfernt: {name}", text)
    if hits != 1:
        sys.exit(f"FEHLER: Modul {name}: {hits} Treffer")
    file.write_text(text, encoding="utf-8", newline="\n")
replace(MODULES, "\ncheck_obs_websocket()\n", "\n# entfernt: obs-websocket\n")

# 2. Updater aus (sonst wuerde die App sich mit dem normalen OBS ueberschreiben)
replace("frontend/OBSApp.cpp", "return opt_disable_updater;", "return true;")

# 3. Einrichtungsassistent nicht automatisch starten (er ueberschreibt die Voreinstellungen)
replace("frontend/widgets/OBSBasic.cpp",
        "if (!first_run && !has_last_version && !Active()) {",
        "if (false && !first_run && !has_last_version && !Active()) {")

# 4. Voreinstellungen: 1080p60
BASIC = "frontend/widgets/OBSBasic.cpp"
replace(BASIC, "(scale_cx * scale_cy) > (1280 * 720)", "(scale_cx * scale_cy) > (1920 * 1080)")
replace(BASIC, '"Video", "FPSCommon", "30"', '"Video", "FPSCommon", "60"')
replace(BASIC, '"Video", "FPSInt", 30', '"Video", "FPSInt", 60')
replace(BASIC, '"Video", "FPSNum", 30', '"Video", "FPSNum", 60')
# bilinear kostet die Grafikkarte am wenigsten
replace(BASIC, '"Video", "ScaleType", "bicubic"', '"Video", "ScaleType", "bilinear"')
replace(BASIC, '"SimpleOutput", "RecQuality", "Stream"', '"SimpleOutput", "RecQuality", "Small"')
replace(BASIC, '"SimpleOutput", "RecRB", false', '"SimpleOutput", "RecRB", true')
replace(BASIC, '"SimpleOutput", "RecRBTime", 20', '"SimpleOutput", "RecRBTime", 30')

# 5. Intel Quick Sync (Intel Arc) als Standard-Encoder, damit die CPU frei bleibt
replace(BASIC,
        '	bool useNV = EncoderAvailable("ffmpeg_nvenc") && !oldEncDefaults;\n',
        '	bool useNV = EncoderAvailable("ffmpeg_nvenc") && !oldEncDefaults;\n'
        '	bool useQSV = EncoderAvailable("obs_qsv11_v2");\n')
file = obs / BASIC
text = file.read_text(encoding="utf-8")
old = "useNV ? SIMPLE_ENCODER_NVENC : SIMPLE_ENCODER_X264);"
if text.count(old) != 2:
    sys.exit("FEHLER: Encoder-Standard nicht gefunden")
file.write_text(text.replace(old, "useQSV ? SIMPLE_ENCODER_QSV\n\t\t\t\t\t : useNV ? SIMPLE_ENCODER_NVENC : SIMPLE_ENCODER_X264);"),
                encoding="utf-8", newline="\n")

# 6. Aufgeraeumtere Oberflaeche und hoehere Prozessprioritaet
APP = "frontend/OBSApp.cpp"
# Uebergaenge-Fenster ausblenden (ueber das Menue "Docks" wieder einblendbar)
DOCKS = "frontend/widgets/OBSBasic_Docks.cpp"
replace(DOCKS, "ui->transitionsDock->setVisible(true);", "ui->transitionsDock->setVisible(false);")

# eigenes, ruhigeres Design als Standard
replace("frontend/cmake/templates/ui-config.h.in",
        '#define DEFAULT_THEME "com.obsproject.Yami.Original"',
        '#define DEFAULT_THEME "com.obsproject.Yami.Klar"')
replace(APP, '"General", "ProcessPriority", "Normal"', '"General", "ProcessPriority", "AboveNormal"')

shutil.copytree(overlay, obs, dirs_exist_ok=True)
print("OK: Aufname-App Aenderungen angewendet")
