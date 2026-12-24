AppSlayer

AppSlayer ist ein schlankes, modernes GTK4/Libadwaita-Dienstprogramm für Linux, mit dem sich geöffnete Desktop-Anwendungen, Flatpaks und AppImages schnell und zuverlässig sofort beenden lassen – ohne unübersichtliche System- und Hintergrundprozesse.

Funktionen

• Fokus auf echte Apps: Filtert System- und Hintergrunddienste automatisch heraus und zeigt nur laufende Flatpaks, AppImages und geöffnete Desktop-Anwendungen an.
• Multi-Format-Unterstützung:
	• Flatpak: Erkennt laufende Flatpak-Instanzen samt echtem App-Namen und beendet sie sauber über flatpak kill.
	• AppImage: Erkennt ausgeführte .AppImage-Dateien automatisch über Umgebungsvariablen und Prozesspfade.
	• System-Apps: Listet geöffnete Desktop-Programme (.desktop-Anwendungen / Fenster) mit lesbarem Programmnamen auf und beendet auch Multi-Prozess-Apps (z. B. VS Code oder Browser) zuverlässig.
• Natives GNOME-Design: Gebaut mit Python, GTK 4 und Libadwaita (Adw.ApplicationWindow), inklusive Tastatursteuerung (Esc zum Schließen) und Live-Aktualisierung.

Voraussetzungen

Stelle sicher, dass Python 3 sowie die GTK4- und Libadwaita-Bindings auf deinem System installiert sind:
• Fedora / RHEL:bash
sudo dnf install python3-gobject gtk4 libadwaita
Verwende Code mit Vorsicht.
• Ubuntu / Debian:bash
sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-adw-1
Verwende Code mit Vorsicht.
• Arch Linux:bash
sudo pacman -S python-gobject gtk4 libadwaita
Verwende Code mit Vorsicht.
(Optional: Für die Fenstererkennung unter X11/XWayland kann zusätzlich wmctrl installiert werden.)

Installation & Einrichtung

1. Repository klonen:bash
git clone https://github.com/DEIN_BENUTZERNAME/AppSlayer.git
cd AppSlayer
Verwende Code mit Vorsicht.
2. Skript ausführbar machen:bash
chmod +x killapp
Verwende Code mit Vorsicht.
3. App-Icon ins System integrieren:bash
mkdir -p ~/.local/share/icons/hicolor/scalable/apps
cp appslayer.svg ~/.local/share/icons/hicolor/scalable/apps/dev.local.AppSlayer.svg
gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor
Verwende Code mit Vorsicht.
4. Starter im Anwendungsmenü anlegen (optional):
Erstelle die Datei ~/.local/share/applications/dev.local.AppSlayer.desktop:ini
[Desktop Entry]
Name=AppSlayer
Comment=Geöffnete Apps, Flatpaks und AppImages sofort beenden
Exec=/pfad/zu/AppSlayer/killapp
Icon=dev.local.AppSlayer
Terminal=false
Type=Application
Categories=System;Utility;
Verwende Code mit Vorsicht.

Nutzung

Starte AppSlayer direkt über das Terminal oder über dein Anwendungsmenü:
bash
./killapp
Verwende Code mit Vorsicht.
1. Wähle die gewünschte Anwendung in der Liste aus.
2. Klicke auf Sofort beenden.
3. Die Liste aktualisiert sich automatisch; mit Schließen oder Esc beendest du AppSlayer.
Tipp: Lege ./killapp in deinen Desktop-Einstellungen auf ein globales Tastenkürzel (z. B. Strg + Alt + Esc), um hängende Programme jederzeit sofort zu schließen.

Lizenz

Dieses Projekt steht unter der MIT-Lizenz.# AppSlayer
