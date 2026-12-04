import pathlib,subprocess,time
from gi.repository import Gio,GLib
import bms_accent

def sync(state,accent,foreground):
 folder=pathlib.Path.home()/'.local/share/gnome-shell/extensions/mirc-panel@local'
 if not folder.exists():return
 css='/* Generated mirc accent bridge. Neutral surfaces remain in the theme. */\n'
 if state['mode']=='custom':
  css+=bms_accent.overrides(accent,foreground)
  css+='\n.quick-settings .quick-toggle:checked, .quick-settings .quick-toggle-menu-button:checked { background-color: '+accent+' !important; color: '+foreground+' !important; }\n'
  css+='#panel .mirc-battery-fill { background-color: '+accent+' !important; } #panel .mirc-charge-indicator { color: '+accent+'; }\n'
 tokens=__import__('json').loads((pathlib.Path(__file__).parent/'palette.json').read_text())
 red,green,blue=(int(accent[i:i+2],16) for i in (1,3,5))
 rgba=lambda alpha:f'rgba({red},{green},{blue},{alpha})'
 quiet=(pathlib.Path(__file__).parent/'quick-settings.css').read_text()
 for key,value in {'TEXT':tokens['text'],'ACCENT':accent,'TINT':rgba(.13),'EDGE':rgba(.25),'HOVER':rgba(.20)}.items():quiet=quiet.replace('@'+key+'@',value)
 css+='\n'+quiet
 (folder/'stylesheet.css').write_text(css)
 # Enable/disable reloads the stylesheet; it does not reload JS modules.
 try:
  bus=Gio.bus_get_sync(Gio.BusType.SESSION,None)
  ready=pathlib.Path(__file__).resolve().parent/'accents/shell-watch-ready'
  pid=bus.call_sync('org.freedesktop.DBus','/org/freedesktop/DBus','org.freedesktop.DBus','GetConnectionUnixProcessID',GLib.Variant('(s)',('org.gnome.Shell',)),None,Gio.DBusCallFlags.NONE,3000,None).unpack()[0]
  if ready.exists() and ready.read_text().strip()==str(pid):return
  info=bus.call_sync('org.gnome.Shell.Extensions','/org/gnome/Shell/Extensions','org.gnome.Shell.Extensions','GetExtensionInfo',GLib.Variant('(s)',('mirc-panel@local',)),None,Gio.DBusCallFlags.NONE,3000,None).unpack()[0]
  if info.get('state')==1:
   subprocess.run(['gnome-extensions','disable','mirc-panel@local'],check=True,capture_output=True)
   for _ in range(30):
    status=bus.call_sync('org.gnome.Shell.Extensions','/org/gnome/Shell/Extensions','org.gnome.Shell.Extensions','GetExtensionInfo',GLib.Variant('(s)',('mirc-panel@local',)),None,Gio.DBusCallFlags.NONE,3000,None).unpack()[0]
    if status.get('state')==2 and not status.get('enabled'):break
    time.sleep(0.1)
   else:raise RuntimeError('Panel disable did not finish; re-enabling requested')
   subprocess.run(['gnome-extensions','enable','mirc-panel@local'],check=True,capture_output=True)
   for _ in range(30):
    status=bus.call_sync('org.gnome.Shell.Extensions','/org/gnome/Shell/Extensions','org.gnome.Shell.Extensions','GetExtensionInfo',GLib.Variant('(s)',('mirc-panel@local',)),None,Gio.DBusCallFlags.NONE,3000,None).unpack()[0]
    if status.get('state')==1:break
    time.sleep(0.1)
   else:raise RuntimeError('Panel failed to become active')
 except Exception as e:
  subprocess.run(['gnome-extensions','enable','mirc-panel@local'],capture_output=True)
  print('Shell stylesheet refresh pending:',e)
