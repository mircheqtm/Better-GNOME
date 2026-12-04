import sys,pathlib,gi
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'src'))
gi.require_version('Gtk','4.0')
from gi.repository import Gtk,GLib
from control import Panel
app=Panel()
def ready(*_):
 def resize():
  window=app.get_windows()[0];window.set_default_size(760,1400)
  def capture():
   snapshot=Gtk.Snapshot();Gtk.WidgetPaintable(widget=window).snapshot(snapshot,window.get_width(),window.get_height());window.get_renderer().render_texture(snapshot.to_node(),None).save_to_png(str(pathlib.Path(__file__).resolve().parents[1]/'docs/images/control-panel.png'))
   def walk(widget):
    if isinstance(widget,Gtk.ScrolledWindow):
     adj=widget.get_vadjustment();adj.set_value(adj.get_upper()-adj.get_page_size())
    child=widget.get_first_child()
    while child:
     walk(child);child=child.get_next_sibling()
   walk(window)
   def bottom():
    shot=Gtk.Snapshot();Gtk.WidgetPaintable(widget=window).snapshot(shot,window.get_width(),window.get_height());window.get_renderer().render_texture(shot.to_node(),None).save_to_png(str(pathlib.Path(__file__).resolve().parents[1]/'docs/images/control-panel-bottom.png'));app.quit();return False
   GLib.timeout_add(400,bottom)
   return False
  GLib.timeout_add(500,capture);return False
 GLib.timeout_add(500,resize)
app.connect('activate',ready);app.run([])
