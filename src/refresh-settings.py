import pathlib,os,signal,subprocess
from gi.repository import Gio
root=pathlib.Path(__file__).resolve().parent
pids=[]
for proc in pathlib.Path('/proc').iterdir():
 if not proc.name.isdigit():continue
 try:
  argv=(proc/'cmdline').read_bytes().split(b'\0');first=argv[0].decode()
  if pathlib.Path(first).name=='gnome-control-center':pids.append(int(proc.name))
 except (OSError,UnicodeDecodeError):pass
if pids:
 page=Gio.Settings.new('org.gnome.Settings').get_string('last-panel')
 for pid in pids:
  try:os.kill(pid,signal.SIGTERM)
  except ProcessLookupError:pass
 # Wait for the old application to release its bus name before relaunch.
 import time
 for _ in range(30):
  if all(not pathlib.Path('/proc',str(pid)).exists() for pid in pids):break
  time.sleep(0.1)
 subprocess.Popen(['/usr/bin/python3',str(root/'settings-accent-launch.py'),page],start_new_session=True)
