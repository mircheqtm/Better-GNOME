#!/usr/bin/python3
import gi,pathlib,json,sys,urllib.parse

gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Gdk,Gio,GLib,Adw
import accent_state
ROOT=pathlib.Path(__file__).resolve().parent
class Picker(Adw.Application):
 def __init__(self):
  super().__init__(application_id='local.mirc.AccentPicker',flags=Gio.ApplicationFlags.NON_UNIQUE)
  self.pending=accent_state.load().copy();self.updating=False
  if len(sys.argv)>1 and sys.argv[1].startswith('mirc-theme:'):
   query=urllib.parse.parse_qs(urllib.parse.urlparse(sys.argv[1]).query)
   if 'color' in query:
    try:self.pending={'mode':'custom','hex':accent_state.validate('#'+query['color'][0].lstrip('#'))}
    except ValueError:pass
   elif query.get('mode')==['system']:self.pending={'mode':'system','hex':None}
 def do_activate(self):
  self.win=Gtk.ApplicationWindow(application=self,title='mirc — accent color',default_width=760,default_height=680)
  body=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16,margin_top=20,margin_bottom=20,margin_start=24,margin_end=24)
  scroll=Gtk.ScrolledWindow(vexpand=True);scroll.set_child(body);self.frame=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8);self.frame.append(scroll);self.win.set_child(self.frame)
  body.append(Gtk.Label(label='Accent color',xalign=0,css_classes=['title-1']))
  body.append(Gtk.Label(label='Selection changes only this preview. The theme updates after OK.',xalign=0,wrap=True))
  presets=json.loads((ROOT/'accents/presets.json').read_text());flow=Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE,max_children_per_line=4,min_children_per_line=2,column_spacing=8,row_spacing=8)
  rules=[]
  for i,p in enumerate(presets):
   button=Gtk.Button(label=p['name'],css_classes=['mirc-preset-'+str(i)]);button.set_tooltip_text(p['hex']);button.connect('clicked',lambda _,c=p['hex']:self.set_pending(c));flow.append(button)
   rules.append('.mirc-preset-'+str(i)+' { border-bottom: 3px solid '+p['hex']+'; }')
  body.append(flow)
  self.system=Gtk.CheckButton(label='Use the system GNOME accent',active=self.pending['mode']=='system');self.system.connect('toggled',self.system_toggled);body.append(self.system)
  self.chooser=Gtk.ColorChooserWidget(show_editor=True,use_alpha=False);self.chooser.connect('notify::rgba',self.chooser_changed);body.append(self.chooser)
  fields=Gtk.Box(spacing=12);fields.append(Gtk.Label(label='HEX'))
  self.hex=Gtk.Entry(max_length=7,width_chars=9);self.hex.connect('changed',self.hex_changed);fields.append(self.hex)
  self.rgb=[]
  for i,name in enumerate(['R','G','B']):
   fields.append(Gtk.Label(label=name));spin=Gtk.SpinButton.new_with_range(0,255,1);spin.connect('value-changed',self.rgb_changed);fields.append(spin);self.rgb.append(spin)
  body.append(fields)
  self.preview=Gtk.Box(spacing=12,css_classes=['mirc-accent-preview']);self.preview.append(Gtk.Label(label='Preview'));self.preview.append(Gtk.Button(label='Active button'));self.preview.append(Gtk.Switch(active=True,valign=Gtk.Align.CENTER));body.append(self.preview)
  self.status=Gtk.Label(xalign=0,wrap=True,margin_start=24,margin_end=24);self.frame.append(self.status)
  actions=Gtk.Box(spacing=10);cancel=Gtk.Button(label='Cancel');cancel.connect('clicked',lambda *_:self.win.close());actions.append(cancel)
  previous=Gtk.Button(label='Previous color');previous.set_sensitive(accent_state.load().get('previous') is not None);previous.connect('clicked',self.previous);actions.append(previous)
  spacer=Gtk.Box(hexpand=True);actions.append(spacer);self.ok=Gtk.Button(label='OK',css_classes=['suggested-action']);self.ok.connect('clicked',self.apply);actions.append(self.ok);actions.set_margin_start(24);actions.set_margin_end(24);actions.set_margin_bottom(16);self.frame.append(actions)
  self.provider=Gtk.CssProvider();Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(),self.provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
  self.base_rules='\n'.join(rules);self.refresh();self.win.present()
  if '--test-preview' in sys.argv:
   GLib.timeout_add(600,self.test_preview)
 def refresh(self):
  self.updating=True;color=accent_state.effective(self.pending);rgba=Gdk.RGBA();rgba.parse(color);self.chooser.set_rgba(rgba);self.hex.set_text(color)
  for spin,i in zip(self.rgb,(1,3,5)):spin.set_value(int(color[i:i+2],16))
  self.system.set_active(self.pending['mode']=='system');self.updating=False
  fg=accent_state.foreground(color)
  self.provider.load_from_string(self.base_rules+'\n.mirc-accent-preview button, .mirc-accent-preview switch:checked { background: '+color+'; color: '+fg+'; }')
  self.status.set_text('Current: '+accent_state.effective()+'  ·  Preview: '+color+(' (system)' if self.pending['mode']=='system' else ''))
  self.hex.remove_css_class('error');self.ok.set_sensitive(True)
 def set_pending(self,color):self.pending={'mode':'custom','hex':accent_state.validate(color)};self.refresh()
 def system_toggled(self,*_):
  if self.updating:return
  self.pending={'mode':'system','hex':None} if self.system.get_active() else {'mode':'custom','hex':accent_state.effective(self.pending)};self.refresh()
 def chooser_changed(self,*_):
  if self.updating:return
  r=self.chooser.get_rgba();self.set_pending('#'+''.join(f'{round(v*255):02X}' for v in (r.red,r.green,r.blue)))
 def rgb_changed(self,*_):
  if not self.updating:self.set_pending('#'+''.join(f'{x.get_value_as_int():02X}' for x in self.rgb))
 def hex_changed(self,*_):
  if self.updating:return
  try:self.set_pending(self.hex.get_text())
  except ValueError:self.hex.add_css_class('error');self.ok.set_sensitive(False)
 def previous(self,*_):
  old=accent_state.load().get('previous')
  if old:self.pending=old.copy();self.refresh()
 def apply(self,*_):
  self.ok.set_sensitive(False);self.status.set_text('Validating and applying color…')
  GLib.idle_add(self.commit)
 def commit(self):
  try:accent_state.commit(self.pending['mode'],self.pending.get('hex'));self.win.close()
  except Exception as e:self.status.set_text('Color was not applied: '+str(e));self.ok.set_sensitive(True)
  return GLib.SOURCE_REMOVE
 def test_preview(self):
  # Exercises all draft paths without pressing OK or writing theme/state.
  self.set_pending('#4CB5AB');self.rgb[0].set_value(120);self.hex.set_text('#9D7BEA');self.hex.set_text('#oops');assert not self.ok.get_sensitive();self.set_pending('#9D7BEA')
  GLib.timeout_add(350,self.finish_test);return GLib.SOURCE_REMOVE
 def finish_test(self):
  paintable=Gtk.WidgetPaintable(widget=self.win);snap=Gtk.Snapshot();paintable.snapshot(snap,self.win.get_width(),self.win.get_height());self.win.get_renderer().render_texture(snap.to_node(),None).save_to_png(str(ROOT/'accents/picker-preview.png'))
  print('PREVIEW TEST OK',flush=True);self.win.close();return GLib.SOURCE_REMOVE
if __name__=='__main__':Picker().run([])
