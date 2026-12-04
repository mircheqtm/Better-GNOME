import gi, pathlib, shutil, subprocess, json, datetime
gi.require_version('Gtk', '4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk, Gio, Adw
import palette
ROOT = pathlib.Path(__file__).resolve().parent
THEME = pathlib.Path.home()/'.themes/mirc'
settings = Gio.Settings.new('org.gnome.shell.extensions.user-theme')
class Panel(Adw.Application):
 def __init__(self):
  super().__init__(application_id='local.mirc.ThemeControl')
 def do_activate(self):
  win=Gtk.ApplicationWindow(application=self, title='mirc — GNOME appearance', default_width=590, default_height=480)
  box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16, margin_top=24, margin_bottom=24, margin_start=24, margin_end=24)
  scroll=Gtk.ScrolledWindow(vexpand=True);scroll.set_child(box);win.set_child(scroll)
  box.append(Gtk.Label(label='Appearance controls', xalign=0, css_classes=['title-1']))
  box.append(Gtk.Label(label='Choose features, then click Apply. Disabled features retain their base styling.', xalign=0, wrap=True))
  accents=Gtk.Button(label='Accent colors — palette and RGB / HEX');accents.connect('clicked',lambda *_:subprocess.Popen(['/usr/bin/python3',str(ROOT/'accent-picker.py')]))
  box.append(accents)
  self.options={}
  saved=json.loads((ROOT/'options.json').read_text()) if (ROOT/'options.json').exists() else {}
  for key,title in [('compact_header_actions','Compact header actions'),('outline_groups','Flat settings groups — 1 px separators'),('strict_controls','Minimal switches, sliders and dropdowns'),('hide_header_subtitles','Hide window subtitles'),('hide_scrollbars','Hide GTK scrollbars'),('sidebar_cards','Neutral sidebar selection'),('dock_clear','Transparent dock background'),('ink','Dark glass surfaces'),('app_blur','Blur standard GNOME applications'),('compact_notifications','Compact notification menu'),('blur','Blur overview and menus'),('panel','Minimal top panel'),('search','Rounded search field'),('tiles','Subtle application highlights')]:
   row=Gtk.Box(spacing=16); row.append(Gtk.Label(label=title, xalign=0, hexpand=True)); toggle=Gtk.Switch(active=saved.get(key,key in ('blur','panel')), valign=Gtk.Align.CENTER);row.append(toggle);box.append(row);self.options[key]=toggle
  opacity=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,75,100,1)
  opacity.set_value(json.loads((ROOT/'palette.json').read_text())['opacity']*100)
  opacity.set_digits(0)
  box.append(Gtk.Label(label='Menu opacity, %',xalign=0));box.append(opacity)
  self.opacity=opacity
  colors=json.loads((ROOT/'palette.json').read_text())
  self.window_opacity=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,75,100,1)
  self.window_opacity.set_value(colors.get('window_opacity',0.97)*100)
  box.append(Gtk.Label(label='Window background opacity, %',xalign=0));box.append(self.window_opacity)
  self.radius=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,8,18,1)
  self.radius.set_value(colors.get('window_radius',12))
  box.append(Gtk.Label(label='Window corner radius, px',xalign=0));box.append(self.radius)
  self.status=Gtk.Label(label='Current theme: '+settings.get_string('name'), xalign=0, wrap=True)
  box.append(self.status)
  actions=Gtk.Box(spacing=12)
  apply=Gtk.Button(label='Apply', css_classes=['suggested-action']);apply.connect('clicked',self.apply);actions.append(apply)
  restore=Gtk.Button(label='Restore base theme');restore.connect('clicked',self.restore);actions.append(restore);box.append(actions)
  box.append(Gtk.Label(label='Styles apply to GTK applications and Shell. Reopen the overview to compare.', xalign=0, wrap=True))
  win.present()
 def apply(self,*args):
  try:
   if not (ROOT/'backup').exists():
    backup=ROOT/'backup';backup.mkdir();(backup/'shell-theme.txt').write_text(settings.get_string('name'))
    if THEME.exists(): shutil.copytree(THEME,backup/'mirc')
   if not THEME.exists():shutil.copytree(pathlib.Path.home()/'.themes/TailyaGTK',THEME)
   source=pathlib.Path.home()/'.themes/TailyaGTK/gnome-shell/gnome-shell.css'
   css=source.read_text()
   if (ROOT/'glass02.css').exists(): css += (ROOT/'glass02.css').read_text()
   snippets={'background':'#overview { background-color: #191a20; }', 'search':'.search-entry { border-radius: 18px; background-color: #30313b; border: 1px solid #454653; padding: 10px 18px; } .search-entry:focus { border-color: -st-accent-color; }', 'tiles':'.app-well-app .overview-icon { border-radius: 18px; } .app-well-app:hover .overview-icon { background-color: st-transparentize(-st-accent-color, 0.84); }'}
   values={k:v.get_active() for k,v in self.options.items()}
   (THEME/'gnome-shell/gnome-shell.css').write_text(css+'\n/* mirc overrides */\n'+'\n'.join(snippets[k] for k,v in values.items() if v and k in snippets))
   (ROOT/'options.json').write_text(json.dumps(values))
   colors=json.loads((ROOT/'palette.json').read_text());colors['opacity']=self.opacity.get_value()/100;colors['window_opacity']=self.window_opacity.get_value()/100;colors['window_radius']=int(self.radius.get_value());(ROOT/'palette.json').write_text(json.dumps(colors,indent=2))
   palette.render()
   subprocess.run(["systemctl","--user","enable","--now","mirc-theme-accent.service"],check=False)
   shell=Gio.Settings.new('org.gnome.shell')
   enabled=shell.get_strv('enabled-extensions')
   for key,uuid in [('blur','blur-my-shell@aunetx'),('panel','mirc-panel@local')]:
    if values[key] and uuid not in enabled: enabled.append(uuid)
    if not values[key] and uuid in enabled: enabled.remove(uuid)
   shell.set_strv('enabled-extensions',enabled)
   settings.set_string('name','');settings.set_string('name','mirc');Gio.Settings.sync()
   self.status.set_text('Settings saved. New extension code may require signing out and back in.')
  except Exception as e:self.status.set_text(str(e))
 def restore(self,*args):
  subprocess.run(["systemctl","--user","disable","--now","mirc-theme-accent.service"],check=False)
  Gio.Settings.new("org.gnome.desktop.interface").set_string("gtk-theme","TailyaGTK")
  config=pathlib.Path.home()/".config/gtk-4.0/gtk.css"
  config.unlink(missing_ok=True)
  config.symlink_to(pathlib.Path.home()/".themes/TailyaGTK/gtk-4.0/libadwaita.css")
  shell=Gio.Settings.new('org.gnome.shell')
  shell.set_strv('enabled-extensions',[x for x in shell.get_strv('enabled-extensions') if x not in ('blur-my-shell@aunetx','mirc-panel@local')])
  p=ROOT/'backup/shell-theme.txt'
  settings.set_string('name',p.read_text() if p.exists() else 'TailyaGTK');Gio.Settings.sync();self.status.set_text('Restored theme: '+settings.get_string('name'))
if __name__=='__main__':Panel().run(None)
