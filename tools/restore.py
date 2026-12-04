#!/usr/bin/python3
import pathlib,json,shutil,subprocess,sys
from gi.repository import Gio,GLib
if len(sys.argv)!=2:raise SystemExit('Usage: restore.py BACKUP_DIRECTORY')
backup=pathlib.Path(sys.argv[1]).resolve();manifest=json.loads((backup/'manifest.json').read_text())
subprocess.run(['systemctl','--user','disable','--now','mirc-theme-accent.service'],capture_output=True)
for item in manifest['paths']:
 p=pathlib.Path(item['path'])
 if p.is_symlink() or p.is_file():p.unlink()
 elif p.is_dir():shutil.rmtree(p)
 if item['exists']:
  saved=backup/item['saved'];p.parent.mkdir(parents=True,exist_ok=True)
  if saved.is_symlink():p.symlink_to(saved.readlink())
  elif saved.is_dir():shutil.copytree(saved,p,symlinks=True)
  else:shutil.copy2(saved,p)
for schema,key,value in manifest['settings']:Gio.Settings.new(schema).set_value(key,GLib.Variant.parse(None,value,None,None))
Gio.Settings.sync()
subprocess.run(['dconf','reset','-f','/org/gnome/shell/extensions/blur-my-shell/'],check=True)
subprocess.run(['dconf','load','/org/gnome/shell/extensions/blur-my-shell/'],input=(backup/'bms.ini').read_bytes(),check=True)
subprocess.run(['systemctl','--user','daemon-reload'],check=True)
print('Recorded files and settings restored. Sign out/in if extension code remains loaded.')
