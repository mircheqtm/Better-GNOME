import sys,gi
gi.require_version('Gtk',sys.argv[1])
from gi.repository import Gtk
errors=[]
for name in sys.argv[2:]:
 provider=Gtk.CssProvider();provider.connect('parsing-error',lambda *args:errors.append(str(args[-1])))
 try:provider.load_from_path(name)
 except Exception as e:errors.append(str(e))
if errors:raise SystemExit('\n'.join(errors[:12]))
