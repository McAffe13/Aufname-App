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
             "frontend-tools", "vlc-video"]:
    file = obs / MODULES
    text = file.read_text(encoding="utf-8")
    text, hits = re.subn(rf"add_core_module\(\s*{name}(?=[\s)])[^)]*\)", f"# entfernt: {name}", text)
    if hits != 1:
        sys.exit(f"FEHLER: Modul {name}: {hits} Treffer")
    file.write_text(text, encoding="utf-8", newline="\n")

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

# 7. Vorschau pausieren, solange aufgenommen/gestreamt wird und du in einem anderen Fenster bist (z. B. im Spiel)
replace(BASIC, "\tTimedCheckForUpdates();\n",
        """\tTimedCheckForUpdates();

\tauto updatePreviewSaver = [this]() {
\t\tbool away = QGuiApplication::applicationState() != Qt::ApplicationActive;
\t\tbool wanted = previewEnabled || IsPreviewProgramMode();
\t\tEnablePreviewDisplay(wanted && !isMinimized() && !(away && Active()));
\t};
\tconnect(qApp, &QGuiApplication::applicationStateChanged, this, updatePreviewSaver);
\tconnect(this, &OBSBasic::RecordingStarted, this, updatePreviewSaver);
\tconnect(this, &OBSBasic::StreamingStarted, this, updatePreviewSaver);
\tconnect(this, &OBSBasic::ReplayBufStarted, this, updatePreviewSaver);
\tconnect(this, &OBSBasic::RecordingStopped, this, updatePreviewSaver);
\tconnect(this, &OBSBasic::StreamingStopped, this, updatePreviewSaver);
\tconnect(this, &OBSBasic::ReplayBufStopped, this, updatePreviewSaver);
""")

# 8. Weniger Arbeitsspeicher fuer den Replay-Buffer
replace(BASIC, '"SimpleOutput", "RecRBSize", 512', '"SimpleOutput", "RecRBSize", 256')

# 9. Mehr Platz fuer die grossen Knoepfe unten
replace(DOCKS, "bottomDocksHeight * 225 / 1000", "bottomDocksHeight * 300 / 1000")
replace(DOCKS, "{cx * 45 / 100, cx * 14 / 100, cx * 16 / 100}", "{cx * 45 / 100, cx * 14 / 100, cx * 26 / 100}")

# 10. Beim Start nach Updates von dieser App fragen
replace(BASIC, "\tauto updatePreviewSaver = [this]() {\n",
        """\tQProcess::startDetached("powershell.exe",
\t\t{"-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File",
\t\t QDir::toNativeSeparators(QCoreApplication::applicationDirPath() + "/../../aufname-update.ps1"),
\t\t "-AppPid", QString::number(QCoreApplication::applicationPid())});

\tauto updatePreviewSaver = [this]() {
""")
replace(BASIC, '#include "OBSBasic.hpp"\n', '#include "OBSBasic.hpp"\n#include <QDir>\n#include <QProcess>\n')

# 11. Menue "Extras": Overlays nur dann, wenn man sie selbst hinzufuegt
replace(BASIC, "\tauto updatePreviewSaver = [this]() {\n",
        """\tQMenu *extras = menuBar()->addMenu("E&xtras");

\tauto addOverlay = [this](const QString &service) {
\t\tbool ok = false;
\t\tQString url = QInputDialog::getText(this, service + "-Overlay",
\t\t\t\t\t\t    "Overlay-Link von " + service + " einfügen (beginnt mit https://):",
\t\t\t\t\t\t    QLineEdit::Normal, QString(), &ok)
\t\t\t\t      .trimmed();
\t\tif (!ok || url.isEmpty())
\t\t\treturn;
\t\tif (!url.startsWith("https://")) {
\t\t\tQMessageBox::warning(this, "Extras", "Der Link muss mit https:// beginnen.");
\t\t\treturn;
\t\t}

\t\tQString name = service + " Overlay";
\t\tfor (int i = 2; OBSSourceAutoRelease(obs_get_source_by_name(name.toUtf8().constData())); i++)
\t\t\tname = service + " Overlay " + QString::number(i);

\t\tOBSDataAutoRelease settings = obs_data_create();
\t\tobs_data_set_string(settings, "url", url.toUtf8().constData());
\t\tobs_data_set_int(settings, "width", 1920);
\t\tobs_data_set_int(settings, "height", 1080);
\t\tobs_data_set_bool(settings, "shutdown", true);
\t\tOBSSourceAutoRelease source =
\t\t\tobs_source_create("browser_source", name.toUtf8().constData(), settings, nullptr);
\t\tOBSScene scene = GetCurrentScene();
\t\tif (source && scene)
\t\t\tobs_scene_add(scene, source);
\t};
\tauto openPage = [](const char *address) { QDesktopServices::openUrl(QUrl(address)); };

\textras->addAction("StreamElements-Overlay hinzufügen...", this,
\t\t\t  [addOverlay]() { addOverlay("StreamElements"); });
\textras->addAction("Streamlabs-Overlay hinzufügen...", this, [addOverlay]() { addOverlay("Streamlabs"); });
\textras->addSeparator();
\textras->addAction("StreamElements-Dashboard öffnen", this,
\t\t\t  [openPage]() { openPage("https://streamelements.com/dashboard"); });
\textras->addAction("Streamlabs-Dashboard öffnen", this,
\t\t\t  [openPage]() { openPage("https://streamlabs.com/dashboard"); });

\tauto updatePreviewSaver = [this]() {
""")
replace(BASIC, '#include <QProcess>\n',
        '#include <QProcess>\n#include <QDesktopServices>\n#include <QInputDialog>\n#include <QMenuBar>\n#include <QMessageBox>\n#include <QUrl>\n')

# 12. Compiler-Zwischenspeicher (ccache) fuer schnellere Builds
replace("cmake/windows/compilerconfig.cmake", "set(CMAKE_MSVC_DEBUG_INFORMATION_FORMAT ProgramDatabase)",
        "set(CMAKE_MSVC_DEBUG_INFORMATION_FORMAT Embedded)")
replace("CMakePresets.json", '"VIRTUALCAM_GUID": {"type": "STRING", "value": "A3FCE0F5-3493-419F-958A-ABA1250EC20B"},\n        "ENABLE_BROWSER": true\n      }\n    },\n    {\n      "name": "windows-ci-x64"',
        '"VIRTUALCAM_GUID": {"type": "STRING", "value": "A3FCE0F5-3493-419F-958A-ABA1250EC20B"},\n        "ENABLE_BROWSER": true,\n        "ENABLE_WHATSNEW": false,\n        "ENABLE_CCACHE": true\n      }\n    },\n    {\n      "name": "windows-ci-x64"')

# 13. Eigenes Design getrennt vom normalen OBS speichern (sonst gewinnt das OBS-Design)
for path, count in [("frontend/OBSApp_Themes.cpp", 3), ("frontend/settings/OBSBasicSettings_Appearance.cpp", 1)]:
    file = obs / path
    text = file.read_text(encoding="utf-8")
    if text.count('"Appearance", "Theme"') != count:
        sys.exit(f"FEHLER: {path}: Design-Schluessel nicht gefunden")
    file.write_text(text.replace('"Appearance", "Theme"', '"Appearance", "ThemeAufnahme"'), encoding="utf-8", newline="\n")

# 14. Eigener Name im Fenstertitel
replace(BASIC, 'name << "OBS ";', 'name << "Aufnahmeprogramm ";')

# 15. NVIDIA-Karte vor Intel-Grafik bevorzugen (fuer PCs mit beidem)
replace(BASIC, 'bool useNV = EncoderAvailable("ffmpeg_nvenc") && !oldEncDefaults;',
        'bool useNV = EncoderAvailable("obs_nvenc_h264_tex") && !oldEncDefaults;')
file = obs / BASIC
text = file.read_text(encoding="utf-8")
old = "useQSV ? SIMPLE_ENCODER_QSV\n\t\t\t\t\t : useNV ? SIMPLE_ENCODER_NVENC : SIMPLE_ENCODER_X264);"
if text.count(old) != 2:
    sys.exit("FEHLER: Encoder-Reihenfolge nicht gefunden")
file.write_text(text.replace(old, "useNV ? SIMPLE_ENCODER_NVENC\n\t\t\t\t\t : useQSV ? SIMPLE_ENCODER_QSV : SIMPLE_ENCODER_X264);"),
                encoding="utf-8", newline="\n")

# 16. RAM-Sparmodus: den eingebauten Browser (Chromium) gar nicht erst laden
replace("frontend/OBSApp.cpp", "\tpluginManager_->loadAllPlugins(portable_mode);",
        """\tif (config_get_bool(appConfig, "General", "AufnahmeRamSparmodus"))
\t\tobs_add_disabled_module("obs-browser");

\tpluginManager_->loadAllPlugins(portable_mode);""")
replace(BASIC, "cef = obs_browser_init_panel();",
        'cef = config_get_bool(App()->GetAppConfig(), "General", "AufnahmeRamSparmodus") ? nullptr\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t      : obs_browser_init_panel();')
replace(BASIC, "\t\tbool ok = false;\n\t\tQString url = QInputDialog::getText(",
        """\t\tif (config_get_bool(App()->GetAppConfig(), "General", "AufnahmeRamSparmodus")) {
\t\t\tQMessageBox::information(this, "Extras",
\t\t\t\t\t\t "Overlays brauchen den Browser. Schalte zuerst den RAM-Sparmodus aus "
\t\t\t\t\t\t "und starte neu.");
\t\t\treturn;
\t\t}

\t\tbool ok = false;
\t\tQString url = QInputDialog::getText(""")
replace(BASIC, "\tauto updatePreviewSaver = [this]() {\n",
        """\textras->addSeparator();
\tQAction *ramSaver = extras->addAction("RAM-Sparmodus (ohne Overlays und Browser-Quellen)");
\tramSaver->setCheckable(true);
\tramSaver->setChecked(config_get_bool(App()->GetAppConfig(), "General", "AufnahmeRamSparmodus"));
\tconnect(ramSaver, &QAction::toggled, this, [this](bool on) {
\t\tconfig_set_bool(App()->GetAppConfig(), "General", "AufnahmeRamSparmodus", on);
\t\tconfig_save_safe(App()->GetAppConfig(), "tmp", nullptr);
\t\tQMessageBox::information(this, "RAM-Sparmodus", "Gilt nach dem nächsten Start der App.");
\t});

\tauto updatePreviewSaver = [this]() {
""")

# 17. Minecraft: Spielaufnahme mit einem Klick einrichten
replace(BASIC, "\textras->addSeparator();\n\tQAction *ramSaver",
        """\tauto addMinecraft = [this](const QString &edition, const char *window) {
\t\tOBSScene scene = GetCurrentScene();
\t\tif (!scene)
\t\t\treturn;

\t\tQString name = "Minecraft " + edition;
\t\tfor (int i = 2; OBSSourceAutoRelease(obs_get_source_by_name(name.toUtf8().constData())); i++)
\t\t\tname = "Minecraft " + edition + " " + QString::number(i);

\t\tOBSDataAutoRelease settings = obs_data_create();
\t\tobs_data_set_string(settings, "capture_mode", "window");
\t\tobs_data_set_string(settings, "window", window);
\t\tobs_data_set_int(settings, "priority", 2); /* Fenster ueber die .exe finden */
\t\tobs_data_set_bool(settings, "capture_cursor", true);
\t\tOBSSourceAutoRelease source =
\t\t\tobs_source_create("game_capture", name.toUtf8().constData(), settings, nullptr);
\t\tif (!source)
\t\t\treturn;

\t\tobs_sceneitem_t *item = obs_scene_add(scene, source);
\t\tobs_video_info ovi;
\t\tif (item && obs_get_video_info(&ovi)) {
\t\t\tvec2 size;
\t\t\tvec2_set(&size, float(ovi.base_width), float(ovi.base_height));
\t\t\tobs_sceneitem_set_bounds_type(item, OBS_BOUNDS_SCALE_INNER);
\t\t\tobs_sceneitem_set_bounds(item, &size);
\t\t\t/* hinter Webcam und Overlays legen */
\t\t\tobs_sceneitem_set_order(item, OBS_ORDER_MOVE_BOTTOM);
\t\t}
\t};
\textras->addSeparator();
\textras->addAction("Minecraft Java aufnehmen", this,
\t\t\t  [addMinecraft]() { addMinecraft("Java", "Minecraft:GLFW30:javaw.exe"); });
\textras->addAction("Minecraft Bedrock aufnehmen", this,
\t\t\t  [addMinecraft]() { addMinecraft("Bedrock", "Minecraft:Bedrock:Minecraft.Windows.exe"); });

\textras->addSeparator();
\tQAction *ramSaver""")

# 18. Studio-Modus raus: Knopf ausblenden und nie einschalten (auch nicht per Hotkey)
replace("frontend/widgets/OBSBasic_StudioMode.cpp",
        "void OBSBasic::SetPreviewProgramMode(bool enabled)\n{\n",
        "void OBSBasic::SetPreviewProgramMode(bool enabled)\n{\n\tif (enabled)\n\t\treturn;\n\n")
replace("frontend/widgets/OBSBasicControls.cpp", "\tconnect(\n\t\tui->modeSwitch,",
        "\tui->modeSwitch->setVisible(false);\n\tconnect(\n\t\tui->modeSwitch,")

shutil.copytree(overlay, obs, dirs_exist_ok=True)
print("OK: Aufname-App Aenderungen angewendet")
