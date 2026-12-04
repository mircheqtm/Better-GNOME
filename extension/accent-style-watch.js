import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
export class AccentStyleWatch {
 constructor(extensionPath) {
  this.file=Gio.File.new_for_path(GLib.build_filenamev([extensionPath,'stylesheet.css']));
  this.ready=GLib.build_filenamev([GLib.get_user_data_dir(),'mirc-theme','accents','shell-watch-ready']);
  this.monitor=Gio.File.new_for_path(extensionPath).monitor_directory(Gio.FileMonitorFlags.WATCH_MOVES,null);
  this.monitor.connect('changed',(_monitor,file,other)=>{
   if(file?.get_basename()!=='stylesheet.css' && other?.get_basename()!=='stylesheet.css')return;
   if(this.timer)GLib.source_remove(this.timer);
   this.timer=GLib.timeout_add(GLib.PRIORITY_DEFAULT,150,()=>{
    this.timer=0;
    try {const theme=St.ThemeContext.get_for_stage(global.stage).get_theme();theme.unload_stylesheet(this.file);theme.load_stylesheet(this.file);}catch(e){logError(e,'mirc accent stylesheet');}
    return GLib.SOURCE_REMOVE;
   });
  });
  const [,bytes]=GLib.file_get_contents('/proc/self/stat');const pid=new TextDecoder().decode(bytes).split(' ')[0];
  GLib.file_set_contents(this.ready,pid);
 }
 destroy(){if(this.timer)GLib.source_remove(this.timer);this.monitor.cancel();GLib.unlink(this.ready);}
}
