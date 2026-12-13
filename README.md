# Aufname-App

Schlankes OBS Studio (Basis: 33.0.3) für Aufnahmen und Streams auf schwachen Windows-11-Laptops mit Intel-Arc-Grafik.

## Was anders ist als bei OBS

| Bereich | Änderung |
|---|---|
| Encoder | Intel Quick Sync (QSV) ist Standard, die CPU bleibt frei |
| Video | 1080p Ausgabe, 60 FPS, bilineare Skalierung (höchstens so groß wie dein Bildschirm) |
| Aufnahme | Eigene hohe Qualität statt Stream-Qualität |
| Replay-Buffer | Aktiviert, 30 Sekunden, höchstens 256 MB |
| Vorschau | Pausiert, während du aufnimmst oder streamst und in einem anderen Fenster bist |
| Priorität | "Höher als normal" |
| Oberfläche | Design "Klar" mit großen farbigen Knöpfen (Rot: Aufnahme, Lila: Stream, Grün: Clip speichern), Übergänge-Fenster ausgeblendet |
| Entfernt | AJA, Decklink, NVIDIA-Filter und -Encoder, VST, VLC-Quelle, Skripte/Tools |
| Aus | OBS-Updater (eigener Updater stattdessen), automatischer Einrichtungsassistent |

Behalten: Bildschirm-/Spielaufnahme, Mikro und Desktop-Ton, Webcam, Szenen, Streaming, Replay-Buffer, Browser-Quelle (für Alerts).

## Herunterladen

1. Rechts auf **Releases** > neueste Version.
2. `Aufname-App-windows-x64.zip` laden und entpacken.
3. `bin\64bit\obs64.exe` starten.

## Updates

Beim Start prüft die App das neueste Release und fragt, ob sie es installieren soll. Einstellungen bleiben erhalten. Das funktioniert nur, wenn das Repository öffentlich ist.

Ein neues Release entsteht bei jedem erfolgreichen Build.

Die App läuft portabel: Einstellungen liegen im Ordner selbst, ein installiertes OBS bleibt unberührt.

## Erste Schritte

- Sprache: folgt Windows, ein deutsches Windows startet auf Deutsch
- Quellen: **+** > *Spielaufnahme* oder *Bildschirmaufnahme*, dazu *Videoaufnahmegerät* für die Webcam
- Streamen: *Einstellungen > Stream* > Twitch oder YouTube > **Streamschlüssel** einfügen. Die Konto-Anmeldung funktioniert in diesem Build nicht.

Tipps für 8 GB RAM: [docs/schwacher-laptop.md](docs/schwacher-laptop.md)

## Aufbau

- `scripts/apply.py` – alle Änderungen am OBS-Code
- `overlay/` – zusätzliche Dateien
- `.github/workflows/windows.yml` – baut die Windows-Version

Der OBS-Code wird beim Bauen frisch geladen und nicht hier kopiert. Für ein Update `OBS_VERSION` im Workflow ändern.

## Lizenz

OBS Studio steht unter GPL-2.0 oder neuer. Lizenztext: [LICENSE](LICENSE). Dies ist eine inoffizielle Version und nicht vom OBS-Projekt.
