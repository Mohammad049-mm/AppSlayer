# AppSlayer

**AppSlayer** ist ein schlankes GTK4/Libadwaita-Tool für Linux, mit dem du geöffnete Desktop-Apps, Flatpaks und AppImages sofort beenden kannst – komplett ohne unübersichtliche System- oder Hintergrundprozesse.

## Highlights

* **Nur echte Anwendungen:** Blendet Hintergrunddienste aus und zeigt ausschließlich aktive Apps an.
* **Flatpak, AppImage & Desktop-Apps:** Erkennt laufende Flatpak-Instanzen (`flatpak kill`), AppImages sowie reguläre Desktop-Programme samt all ihrer Unterprozesse.
* **Natives GNOME-Design:** Gebaut mit Python, GTK 4 und Libadwaita – inklusive Live-Aktualisierung und `Esc`-Steuerung.

## Abhängigkeiten

* **Fedora:**
  ```bash
  sudo dnf install python3-gobject gtk4 libadwaita
  ```
* **Ubuntu / Debian:**
  ```bash
  sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-adw-1
  ```
* **Arch Linux:**
  ```bash
  sudo pacman -S python-gobject gtk4 libadwaita
  ```

## Schnellinstallation

Klone das Repository und installiere AppSlayer samt Icon und App-Starter ins Benutzerverzeichnis:

```bash
git clone https://github.com/Mohammad049-mm/AppSlayer.git
cd AppSlayer

chmod +x killapp.py
mkdir -p ~/.local/bin ~/.local/share/icons/hicolor/scalable/apps ~/.local/share/applications
cp killapp.py ~/.local/bin/appslayer
cp appslayer.svg ~/.local/share/icons/hicolor/scalable/apps/dev.local.AppSlayer.svg
gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor

cat << INNER_EOF > ~/.local/share/applications/dev.local.AppSlayer.desktop
[Desktop Entry]
Name=AppSlayer
Comment=Geöffnete Apps, Flatpaks und AppImages sofort beenden
Exec=\$HOME/.local/bin/appslayer
Icon=dev.local.AppSlayer
Terminal=false
Type=Application
Categories=System;Utility;
INNER_EOF
```

## Bedienung

1. Starte **AppSlayer** über das Anwendungsmenü oder im Terminal mit `appslayer`.
2. Wähle die hängende App aus der Liste aus.
3. Klicke auf **Sofort beenden** (oder drücke `Esc` zum Schließen des Fensters).

> **Tipp:** Lege den Befehl `appslayer` in deinen Systemeinstellungen auf ein Tastenkürzel (z. B. `Strg + Alt + Esc`).

## Lizenz

MIT-Lizenz
