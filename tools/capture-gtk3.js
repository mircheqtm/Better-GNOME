import Gtk from 'gi://Gtk?version=3.0';
import GLib from 'gi://GLib';
import Cairo from 'cairo';
Gtk.init(null);
const root=ARGV[0];
if(!root)throw new Error('Usage: gjs -m tools/capture-gtk3.js OUTPUT_DIRECTORY/');
const w=new Gtk.Window({title:'mirc — GTK3 reference',default_width:600,default_height:240});
const h=new Gtk.HeaderBar({title:'GTK3 header reference',show_close_button:true});w.set_titlebar(h);w.add(new Gtk.Label({label:'Clean reference content'}));w.show_all();
GLib.timeout_add(GLib.PRIORITY_DEFAULT,800,()=>{
 const buttons=[];function walk(a){if(a instanceof Gtk.Button && a.get_style_context().has_class('titlebutton'))buttons.push(a);if(a instanceof Gtk.Container)a.forall(walk);}walk(h);
 for(const b of buttons){const i=b.get_child();print(JSON.stringify([b.get_allocated_width(),b.get_allocated_height(),i.get_allocated_width(),i.get_allocated_height()]));}
 function capture(name){print(name,JSON.stringify(buttons.map(b=>{const [ok,x,y]=b.translate_coordinates(w,0,0);return [x,y,b.get_allocated_width(),b.get_allocated_height()];}))); const surf=new Cairo.ImageSurface(Cairo.Format.ARGB32,w.get_allocated_width(),w.get_allocated_height());const cr=new Cairo.Context(surf);cr.setSourceRGB(0.09,0.09,0.09);cr.paint();w.draw(cr);surf.writeToPNG(root+name+'.png');}
 capture('gtk3-normal');for(const b of buttons)b.set_state_flags(Gtk.StateFlags.PRELIGHT,false);
 GLib.timeout_add(GLib.PRIORITY_DEFAULT,300,()=>{capture('gtk3-hover');for(const b of buttons)b.set_state_flags(Gtk.StateFlags.ACTIVE,false);GLib.timeout_add(GLib.PRIORITY_DEFAULT,200,()=>{capture('gtk3-active');return GLib.SOURCE_REMOVE;});return GLib.SOURCE_REMOVE;});return GLib.SOURCE_REMOVE;
});w.connect('destroy',()=>Gtk.main_quit());GLib.timeout_add(GLib.PRIORITY_DEFAULT,2000,()=>{w.destroy();return GLib.SOURCE_REMOVE;});Gtk.main();
