#!/usr/bin/env python3
import os
import shutil
import signal
import subprocess
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, Gio, Gdk, GLib


class ProcessItem(Adw.ActionRow):
    def __init__(self, target_type: str, target_id: str, title: str, subtitle: str):
        super().__init__()
        self.target_type = target_type
        self.target_id = target_id
        self.set_title(title)
        self.set_subtitle(subtitle)

        if target_type == "flatpak":
            icon_name = "package-x-generic-symbolic"
        elif target_type == "appimage":
            icon_name = "application-x-addon-symbolic"
        else:
            icon_name = "application-x-executable-symbolic"

        icon = Gtk.Image.new_from_icon_name(icon_name)
        self.add_prefix(icon)


class ForceQuitWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AppSlayer")
        self.set_icon_name("dev.local.AppSlayer")
        self.set_default_size(440, 500)
        self.set_resizable(False)

        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.connect("key-pressed", self.on_key_pressed)
        self.add_controller(key_ctrl)

        toolbar_view = Adw.ToolbarView()
        header = Adw.HeaderBar()
        header.set_decoration_layout(':minimize,close')

        refresh_btn = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        refresh_btn.set_tooltip_text("Liste aktualisieren")
        refresh_btn.connect("clicked", lambda _: self.populate_processes())
        header.pack_start(refresh_btn)

        toolbar_view.add_top_bar(header)

        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        content_box.set_margin_top(12)
        content_box.set_margin_bottom(12)
        content_box.set_margin_start(16)
        content_box.set_margin_end(16)

        info_label = Gtk.Label(
            label="Wähle eine geöffnete App aus, um sie sofort zu beenden:",
            xalign=0,
        )
        info_label.add_css_class("dim-label")
        content_box.append(info_label)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.listbox.add_css_class("boxed-list")
        scrolled.set_child(self.listbox)
        content_box.append(scrolled)

        btn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        btn_box.set_halign(Gtk.Align.END)

        cancel_btn = Gtk.Button(label="Schließen")
        cancel_btn.connect("clicked", lambda _: self.close())

        self.kill_btn = Gtk.Button(label="Sofort beenden")
        self.kill_btn.add_css_class("destructive-action")
        self.kill_btn.set_sensitive(False)
        self.kill_btn.connect("clicked", self.on_kill_clicked)

        self.listbox.connect(
            "row-selected", lambda _, row: self.kill_btn.set_sensitive(row is not None)
        )

        btn_box.append(cancel_btn)
        btn_box.append(self.kill_btn)
        content_box.append(btn_box)

        toolbar_view.set_content(content_box)
        self.set_content(toolbar_view)
        self.populate_processes()

    def on_key_pressed(self, controller, keyval, keycode, state):
        if keyval == Gdk.KEY_Escape:
            self.close()
            return True
        return False

    def clear_list(self):
        while True:
            row = self.listbox.get_row_at_index(0)
            if row is None:
                break
            self.listbox.remove(row)
        self.kill_btn.set_sensitive(False)

    def populate_processes(self):
        self.clear_list()
        added_ids = set()
        my_pid = str(os.getpid())
        my_ppid = str(os.getppid())
        handled_pids = {my_pid, my_ppid}

        try:
            flatpak_names = {}
            list_out = subprocess.check_output(
                ["flatpak", "list", "--app", "--columns=application,name"],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            for line in list_out.splitlines():
                parts = line.split("\t")
                if len(parts) >= 2:
                    flatpak_names[parts[0].strip()] = parts[1].strip()

            ps_out = subprocess.check_output(
                ["flatpak", "ps", "--columns=application,pid"],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            for line in ps_out.splitlines():
                parts = line.split("\t")
                app_id = parts[0].strip()
                pid = parts[1].strip() if len(parts) > 1 else ""
                name = flatpak_names.get(app_id, app_id.split(".")[-1])

                if pid:
                    handled_pids.add(pid)

                if app_id and app_id not in added_ids:
                    added_ids.add(app_id)
                    self.listbox.append(
                        ProcessItem("flatpak", app_id, name, f"Flatpak • {app_id}")
                    )
        except Exception:
            pass

        uid = os.getuid()
        seen_appimages = set()
        for pid_str in os.listdir("/proc"):
            if not pid_str.isdigit() or pid_str in handled_pids:
                continue

            appimage_path = self._detect_appimage(pid_str, uid)
            if appimage_path:
                handled_pids.add(pid_str)
                filename = os.path.basename(appimage_path)
                if filename not in seen_appimages:
                    seen_appimages.add(filename)
                    clean_name = filename.replace(".AppImage", "").replace(".appimage", "")
                    self.listbox.append(
                        ProcessItem("appimage", pid_str, clean_name, f"AppImage • PID {pid_str}")
                    )

        if shutil.which("wmctrl"):
            try:
                win_out = subprocess.check_output(["wmctrl", "-lp"], text=True).strip()
                for line in win_out.splitlines():
                    parts = line.split(None, 4)
                    if len(parts) < 5:
                        continue
                    pid = parts[2]
                    win_title = parts[4].strip()

                    if pid == "0" or pid in handled_pids:
                        continue

                    handled_pids.add(pid)
                    proc_name = self._get_proc_name(pid)
                    if proc_name.lower() in {"gnome-shell", "plasmashell", "xfdesktop", "bwrap", "python3"}:
                        continue

                    title = win_title if win_title else proc_name
                    self.listbox.append(
                        ProcessItem("pid", pid, title, f"Geöffnete App • {proc_name} (PID {pid})")
                    )
                return
            except Exception:
                pass

        desktop_apps = self._get_installed_desktop_apps()
        seen_apps = set()

        for pid_str in os.listdir("/proc"):
            if not pid_str.isdigit() or pid_str in handled_pids:
                continue

            proc_dir = f"/proc/{pid_str}"
            try:
                if os.stat(proc_dir).st_uid != uid:
                    continue
                with open(f"{proc_dir}/comm", "r") as f:
                    comm = f.read().strip()

                if comm == "gnome-software": continue
                if comm in desktop_apps and comm not in seen_apps:
                    seen_apps.add(comm)
                    app_name = desktop_apps[comm]
                    self.listbox.append(
                        ProcessItem("pid", pid_str, app_name, f"Anwendung • {comm} (PID {pid_str})")
                    )
            except Exception:
                continue

    def _detect_appimage(self, pid: str, uid: int):
        proc_dir = f"/proc/{pid}"
        try:
            if os.stat(proc_dir).st_uid != uid:
                return None
            with open(f"{proc_dir}/environ", "rb") as f:
                for entry in f.read().split(b"\x00"):
                    if entry.startswith(b"APPIMAGE="):
                        return entry.split(b"=", 1)[1].decode("utf-8", errors="ignore")
            with open(f"{proc_dir}/cmdline", "rb") as f:
                args = [a.decode("utf-8", errors="ignore") for a in f.read().split(b"\x00") if a]
                for arg in args:
                    if arg.lower().endswith(".appimage"):
                        return arg
        except Exception:
            pass
        return None

    def _get_proc_name(self, pid: str) -> str:
        try:
            with open(f"/proc/{pid}/comm", "r") as f:
                return f.read().strip()
        except Exception:
            return f"PID {pid}"

    def _get_installed_desktop_apps(self) -> dict:
        apps = {}
        app_dirs = [
            "/usr/share/applications",
            os.path.expanduser("~/.local/share/applications"),
        ]
        for directory in app_dirs:
            if not os.path.isdir(directory):
                continue
            for filename in os.listdir(directory):
                if not filename.endswith(".desktop"):
                    continue
                name, exec_bin, no_display = None, None, False
                try:
                    with open(os.path.join(directory, filename), "r", errors="ignore") as f:
                        for line in f:
                            line = line.strip()
                            if line.startswith("Name=") and not name:
                                name = line.split("=", 1)[1]
                            elif line.startswith("Exec=") and not exec_bin:
                                cmd = line.split("=", 1)[1].split()[0]
                                exec_bin = os.path.basename(cmd)
                            elif line == "NoDisplay=true":
                                no_display = True
                    if name and exec_bin and not no_display:
                        apps[exec_bin] = name
                except Exception:
                    continue
        return apps

    def on_kill_clicked(self, button):
        row = self.listbox.get_selected_row()
        if row:
            self.kill_selected(row)

    def kill_selected(self, row: ProcessItem):
        if row.target_type == "flatpak":
            subprocess.Popen(["flatpak", "kill", row.target_id])
        elif row.target_type in ("pid", "appimage"):
            target_pid = int(row.target_id)
            if target_pid not in (os.getpid(), os.getppid()):
                proc_name = self._get_proc_name(str(target_pid))
                try:
                    os.kill(target_pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                if proc_name and not proc_name.startswith("PID "):
                    subprocess.run(["pkill", "-9", "-x", proc_name], check=False)

        GLib.timeout_add(400, self._refresh_after_kill)

    def _refresh_after_kill(self):
        self.populate_processes()
        return False


class ForceQuitApp(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id="dev.local.AppSlayer",
            flags=Gio.ApplicationFlags.FLAGS_NONE,
        )

    def do_activate(self):
        win = ForceQuitWindow(self)
        win.present()


if __name__ == "__main__":
    app = ForceQuitApp()
    app.run(None)
