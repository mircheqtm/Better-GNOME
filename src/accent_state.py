"""Accent state. Preview is in memory; only commit writes active state."""
import json,pathlib,re,os
from gi.repository import Gio
ROOT=pathlib.Path(__file__).resolve().parent
STATE=ROOT/'accents/active.json'
SYSTEM=dict(blue='#3584E4',teal='#2190A4',green='#3A944A',yellow='#C88800',orange='#ED5B00',red='#E62D42',pink='#D56199',purple='#9141AC',slate='#6F8396')
def validate(value):
 if not re.fullmatch(r'#[0-9a-fA-F]{6}',value):raise ValueError('Use the #RRGGBB color format')
 return value.upper()
def load():
 return json.loads(STATE.read_text()) if STATE.exists() else {'mode':'system','hex':None,'previous':None}
def effective(state=None):
 state=state or load()
 if state['mode']=='custom':return validate(state['hex'])
 name=Gio.Settings.new('org.gnome.desktop.interface').get_string('accent-color')
 return SYSTEM.get(name,SYSTEM['blue'])
def foreground(color):
 channels=[int(color[i:i+2],16)/255 for i in (1,3,5)]
 channels=[v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4 for v in channels]
 lum=sum(a*b for a,b in zip(channels,[0.2126,0.7152,0.0722]))
 return '#111111' if (lum+0.05)/0.055 >= 1.05/(lum+0.05) else '#FFFFFF'
def commit(mode,color=None,refresh_settings=True):
 if mode not in ('system','custom'):raise ValueError('Unknown accent mode')
 draft={'mode':mode,'hex':validate(color) if mode=='custom' else None}
 old=load();draft['previous']={'mode':old['mode'],'hex':old.get('hex')}
 import palette
 # Validate generated files first. Active state changes only after success.
 palette.render(accent_override=draft)
 STATE.parent.mkdir(exist_ok=True)
 temp=STATE.with_suffix('.tmp');temp.write_text(json.dumps(draft,indent=2));os.replace(temp,STATE)
 if refresh_settings:
  import subprocess
  subprocess.Popen(['/usr/bin/python3',str(ROOT/'refresh-settings.py')],start_new_session=True)
 return draft
