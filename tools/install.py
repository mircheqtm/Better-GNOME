#!/usr/bin/python3
"""User-local installation with an explicit snapshot; no dependency downloads."""
import pathlib,os,shutil,json,datetime,subprocess,sys
from gi.repository import Gio
REPO=pathlib.Path(__file__).resolve().parents[1]
home=pathlib.Path.home();data=pathlib.Path(os.environ.get('XDG_DATA_HOME',home/'.local/share'));config=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',home/'.config'))
runtime=data/'mirc-theme';extension=data/'gnome-shell/extensions/mirc-panel@local'
def check():
 for command in ['gnome-extensions','gresource','gsettings','systemctl']:
  if not shutil.which(command):raise SystemExit('Missing dependency: '+command)
 if not (data/'gnome-shell/extensions/blur-my-shell@aunetx/schemas').exists():raise SystemExit('Install the user-local Blur my Shell extension first.')
 if not Gio.SettingsSchemaSource.get_default().lookup('org.gnome.shell.extensions.user-theme',True):raise SystemExit('Install User Themes first.')
 print('Dependency check passed.')
check()
if '--check' in sys.argv:raise SystemExit(0)
backup=data/'mirc-theme-backups'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');backup.mkdir(parents=True)
paths=[runtime,extension,home/'.themes/mirc',config/'gtk-4.0/gtk.css',data/'applications/mirc-theme.desktop',data/'applications/mirc-accent.desktop',data/'applications/org.gnome.Settings.desktop',data/'dbus-1/services/org.gnome.Settings.service',config/'systemd/user/mirc-theme-accent.service',config/'mimeapps.list',data/'applications/mimeapps.list']
if not (home/'.themes/TailyaGTK').exists():paths.append(home/'.themes/TailyaGTK')
manifest={'paths':[],'settings':[]}
for i,p in enumerate(paths):
 item={'path':str(p),'exists':p.exists() or p.is_symlink(),'saved':str(i)}
 if item['exists']:
  dest=backup/str(i)
  if p.is_symlink():dest.symlink_to(os.readlink(p))
  elif p.is_dir():shutil.copytree(p,dest,symlinks=True)
  else:shutil.copy2(p,dest)
 manifest['paths'].append(item)
for schema,key in [('org.gnome.desktop.interface','gtk-theme'),('org.gnome.shell.extensions.user-theme','name'),('org.gnome.shell','enabled-extensions'),('org.gnome.shell.extensions.dash-to-dock','background-opacity'),('org.gnome.shell.extensions.dash-to-dock','transparency-mode')]:
 settings=Gio.Settings.new(schema);manifest['settings'].append([schema,key,settings.get_value(key).print_(True)])
(backup/'manifest.json').write_text(json.dumps(manifest,indent=2))
(backup/'bms.ini').write_bytes(subprocess.check_output(['dconf','dump','/org/gnome/shell/extensions/blur-my-shell/']))
try:
 shutil.copytree(REPO/'src',runtime,dirs_exist_ok=True)
 shutil.copytree(REPO/'extension',extension,dirs_exist_ok=True)
 shutil.copytree(REPO/'vendor/TailyaGTK',home/'.themes/mirc',dirs_exist_ok=True)
 if not (home/'.themes/TailyaGTK').exists():shutil.copytree(REPO/'vendor/TailyaGTK',home/'.themes/TailyaGTK')
 css=config/'gtk-4.0/gtk.css';css.parent.mkdir(parents=True,exist_ok=True)
 if css.is_symlink():css.unlink()
 css.write_text('@import url("'+str(home/'.themes/mirc/gtk-4.0/libadwaita.css')+'");\n')
 def write(path,text):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
 for name,script,label,extra in [('mirc-theme','control.py','mirc appearance',''),('mirc-accent','accent-picker.py','mirc accent colors','MimeType=x-scheme-handler/mirc-theme;\n')]:
  write(data/f'applications/{name}.desktop',f'[Desktop Entry]\nType=Application\nName={label}\nExec=/usr/bin/python3 {runtime/script} %u\nIcon=preferences-desktop-theme\nTerminal=false\nCategories=Settings;\n'+extra)
 desktop=pathlib.Path('/usr/share/applications/org.gnome.Settings.desktop').read_text().replace('Exec=gnome-control-center',f'Exec=/usr/bin/python3 {runtime/"settings-accent-launch.py"}').replace('DBusActivatable=true','DBusActivatable=false')
 write(data/'applications/org.gnome.Settings.desktop',desktop)
 write(data/'dbus-1/services/org.gnome.Settings.service',f'[D-BUS Service]\nName=org.gnome.Settings\nExec=/usr/bin/python3 {runtime/"settings-accent-launch.py"} --gapplication-service\n')
 write(config/'systemd/user/mirc-theme-accent.service',f'[Unit]\nDescription=mirc accent synchronization\n[Service]\nExecStart=/usr/bin/python3 {runtime/"palette.py"} --watch\nRestart=on-failure\n[Install]\nWantedBy=default.target\n')
 Gio.Settings.new('org.gnome.desktop.interface').set_string('gtk-theme','mirc')
 shell=Gio.Settings.new('org.gnome.shell');enabled=shell.get_strv('enabled-extensions')
 for uuid in ['user-theme@gnome-shell-extensions.gcampax.github.com','blur-my-shell@aunetx','mirc-panel@local']:
  if uuid not in enabled:enabled.append(uuid)
 shell.set_strv('enabled-extensions',enabled);Gio.Settings.sync()
 subprocess.run(['/usr/bin/python3',str(runtime/'palette.py')],check=True)
 subprocess.run(['systemctl','--user','daemon-reload'],check=True);subprocess.run(['systemctl','--user','enable','--now','mirc-theme-accent.service'],check=True)
 subprocess.run(['update-desktop-database',str(data/'applications')],check=True);subprocess.run(['xdg-mime','default','mirc-accent.desktop','x-scheme-handler/mirc-theme'],check=True)
 print('Installed. Sign out/in to load new extension code. Backup:',backup)
except Exception:
 print('Installation failed. Restore with:',sys.executable,REPO/'tools/restore.py',backup)
 raise
