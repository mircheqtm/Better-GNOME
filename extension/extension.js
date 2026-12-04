import {AccentStyleWatch} from './accent-style-watch.js';
import * as Keyboard from 'resource:///org/gnome/shell/ui/status/keyboard.js';
import St from 'gi://St';
import Clutter from 'gi://Clutter';
import GLib from 'gi://GLib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension, InjectionManager} from 'resource:///org/gnome/shell/extensions/extension.js';
export default class MircPanel extends Extension {
 enable() {
  this.accentWatch=new AccentStyleWatch(this.path);
  this.hidden=[];
  const hide=a=>{if(!a)return;const visible=a.visible;a.hide();const id=a.connect('notify::visible',()=>{if(a.visible)a.hide();});this.hidden.push([a,id,visible]);};
  hide(Main.panel.statusArea.activities);
  this.q=Main.panel.statusArea.quickSettings;
  this.hide=hide;
  for(const [role,item] of Object.entries(Main.panel.statusArea)) {
   if(!['activities','dateMenu','keyboard','quickSettings'].includes(role))hide(item.container??item);
  }
  // Hide status icons only; their menu controls remain untouched.
  for(const a of this.q._indicators.get_children()) hide(a);
  this.bar=new St.BoxLayout({style_class:'mirc-battery-track',style:'width: 36px; height: 8px; border-radius: 4px;',y_align:Clutter.ActorAlign.CENTER});
  this.fill=new St.Widget({style_class:'mirc-battery-fill',style:'border-radius: 3px;',height:6,y_align:Clutter.ActorAlign.CENTER});this.bar.add_child(this.fill);
  this.charging=new St.Icon({icon_name:'thunderbolt-symbolic',style_class:'mirc-charge-indicator',icon_size:10,y_align:Clutter.ActorAlign.CENTER,visible:false});
  this.q._indicators.add_child(this.charging);
  this.q._indicators.add_child(this.bar);
  this.tip=new St.Label({style_class:'mirc-battery-tooltip',style:'padding: 6px 10px; border-radius: 8px;',visible:false});Main.layoutManager.addChrome(this.tip);
  this.q.reactive=true;this.q.track_hover=true;
  this.hover=this.q.connect('notify::hover',()=>{this.tip.visible=this.q.hover;const [x,y]=this.q.get_transformed_position();this.tip.set_position(Math.min(x,global.stage.width-90),y+Main.panel.height+8);});
  this.dateMenu=Main.panel.statusArea.dateMenu;
  const optionsPath=GLib.build_filenamev([GLib.get_user_data_dir(),'mirc-theme','options.json']);
  let compact=true;
  try {const [,bytes]=GLib.file_get_contents(optionsPath);compact=JSON.parse(new TextDecoder().decode(bytes)).compact_notifications!==false;}catch(e){}
  if(compact){
   const d=this.dateMenu;
   this.calendarArea=d._messageList.get_parent();
   this.oldOrientation=this.calendarArea.orientation;
   this.calendarArea.orientation=Clutter.Orientation.VERTICAL;
   this.calendarColumn=d._calendar.get_parent();
   this.calendarArea.set_child_at_index(this.calendarColumn,0);
   hide(d._displaysSection);
   hide(d._messageList._placeholder);
   this.oldExpand=d._messageList.y_expand;d._messageList.y_expand=false;
   const view=d._messageList._messageView;
   this.syncMessageVisibility=()=>{d._messageList.visible=!view.empty;};
   this.messageSignal=view.connect('notify::empty',this.syncMessageVisibility);
   this.syncMessageVisibility();
  }
  this.keyboard=Main.panel.statusArea.keyboard;
  this.sources=Keyboard.getInputSourceManager();
  this.flagLabels=new Map();
  this.flagSignals=new Map();
  this.flags=()=>{
   for(const [i,label] of Object.entries(this.keyboard?._indicatorLabels??{})) {
    const source=this.sources.inputSources[i];
    const id=source?.id??'';
    const flags={bd:'🇧🇩',pk:'🇵🇰',libpinyin:'🇨🇳',pinyin:'🇨🇳','mozc-jp':'🇯🇵',hangul:'🇰🇷',ru:'🇷🇺',us:'🇺🇸',gb:'🇬🇧',de:'🇩🇪',fr:'🇫🇷',es:'🇪🇸',pt:'🇵🇹',br:'🇧🇷',it:'🇮🇹',cn:'🇨🇳',jp:'🇯🇵',kr:'🇰🇷',in:'🇮🇳',ara:'🇦🇪',tr:'🇹🇷',ua:'🇺🇦',pl:'🇵🇱',nl:'🇳🇱',se:'🇸🇪',cz:'🇨🇿',il:'🇮🇱',ir:'🇮🇷',vn:'🇻🇳',th:'🇹🇭',id:'🇮🇩'};
    const flag=flags[id.replace(/^xkb:/,'').split(/[+:(]/)[0]]??null;
    if(flag){
     if(!this.flagLabels.has(label))this.flagLabels.set(label,label.text);
     if(!this.flagSignals.has(label)) {
      const signal=label.connect('notify::text',()=>{if(label.text!==flag)label.text=flag;});
      this.flagSignals.set(label,signal);
     }
     label.text=flag;
    }
   }
  };
  this.sourceSignal=this.sources.connect('current-source-changed',()=>this.flags());
  this.flags();
  // Keyboard recreates its labels on keymap changes. Decorate new labels
  // synchronously, before the active source is shown for the next frame.
  this.injections=new InjectionManager();
  const refresh=()=>this.flags();
  this.injections.overrideMethod(this.keyboard,'_addSourceIndicators',original=>function(...args){
   const result=original.apply(this,args);refresh();return result;
  });
  this.injections.overrideMethod(this.keyboard,'_setSourceAsActive',original=>function(...args){
   refresh();return original.apply(this,args);
  });
  this.update=()=>{const t=this.q._system?._systemItem?.powerToggle;const text=t?.title??'Battery';const state=t?._proxy?.State;const charging=state===1||state===5;this.charging.visible=charging;this.tip.text=(charging?'Charging · ':state===4?'Charged · ':'')+text;const n=parseFloat(text.replace(',','.').replace(/[^0-9.]/g,''));this.fill.width=Number.isFinite(n)?Math.max(1,34*n/100):34;};
  this.powerProxy=this.q._system?._systemItem?.powerToggle?._proxy;
  if(this.powerProxy)this.powerSignal=this.powerProxy.connect('g-properties-changed',()=>this.update());
  this.update();this.timer=GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT,10,()=>{this.update();return GLib.SOURCE_CONTINUE;});
 }
 disable(){this.accentWatch?.destroy();if(this.powerSignal)this.powerProxy.disconnect(this.powerSignal);this.charging?.destroy();
  if(this.calendarArea){
   this.dateMenu._messageList._messageView.disconnect(this.messageSignal);
   this.calendarArea.orientation=this.oldOrientation;
   this.calendarArea.set_child_at_index(this.calendarColumn,1);
   this.dateMenu._messageList.visible=true;
   this.dateMenu._messageList.y_expand=this.oldExpand;
   this.calendarArea=null;
  }
this.injections?.clear();for(const [label,id] of this.flagSignals??[]){try{label.disconnect(id);}catch(e){}}if(this.sourceSignal)this.sources.disconnect(this.sourceSignal);for(const [label,text] of this.flagLabels??[]) {try{label.text=text;}catch(e){}}if(this.timer)GLib.source_remove(this.timer);this.q?.disconnect(this.hover);this.tip?.destroy();this.bar?.destroy();for(const [a,id,visible] of this.hidden??[]){a.disconnect(id);a.visible=visible;}this.hidden=[];}
}
