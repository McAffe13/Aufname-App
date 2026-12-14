# Aufnahmeprogramm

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
| Oberfläche | Vier eigene Designs (Grau, Neon, Schwarz-Rot, Eisblau) unter *Einstellungen > Darstellung*, große farbige Knöpfe, Übergänge-Fenster ausgeblendet |
| Entfernt | AJA, Decklink, VLC-Quelle, Skripte/Tools, Studio-Modus |
| Aus | OBS-Updater (eigener Updater stattdessen), automatischer Einrichtungsassistent |

Behalten: Bildschirm-/Spielaufnahme, Mikro und Desktop-Ton, Webcam, Szenen, Streaming, Replay-Buffer, Browser-Quelle (für Alerts).

## Herunterladen

1. Rechts auf **Releases** > neueste Version.
2. `Aufname-App-Setup.exe` laden und starten.

Die Datei ist nicht signiert: Bei der Windows-Warnung auf *Weitere Informationen* > *Trotzdem ausführen* klicken.

## Updates

Beim Start prüft die App das neueste Release und fragt, ob sie es installieren soll. Einstellungen bleiben erhalten. Das funktioniert nur, wenn das Repository öffentlich ist.

Ein neues Release entsteht bei jedem erfolgreichen Build.

## Zusammen mit normalem OBS

Die App nutzt denselben Ordner wie OBS (`%APPDATA%\obs-studio`). Szenen, Profile und Einstellungen sind in beiden gleich.

- Nicht beide gleichzeitig benutzen.
- Wer schon OBS eingerichtet hat, behält seine Einstellungen. Die Voreinstellungen oben gelten dann nicht; das Design wird getrennt von OBS gespeichert.
- Quellen, die nur das volle OBS kann (z. B. VLC-Quelle), funktionieren hier nicht.
- Beim ersten Start werden Szenen und Profile nach `basic-sicherung-vor-aufname-app` gesichert.
- Das normale OBS sollte aktuell sein (Version 33).

Wer eine alte Zip-Version hat: Ordner löschen und die Setup.exe nutzen.

## Minecraft

*Extras > Minecraft Java aufnehmen* (oder Bedrock) legt eine passende Spielaufnahme in die aktuelle Szene, bildschirmfüllend hinter Webcam und Overlays. Bleibt das Bild schwarz: Minecraft und die App in den Windows-Grafikeinstellungen auf dieselbe Grafikkarte stellen.

## Extras

Im Menü **Extras**: StreamElements- oder Streamlabs-Overlay per Link in die aktuelle Szene einfügen und die Dashboards öffnen. Ohne diese Schritte wird nichts geladen.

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
