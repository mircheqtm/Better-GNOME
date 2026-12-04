import pathlib,json,re,sys,tempfile,subprocess,os
import accent_state,accent_tokens,bms_accent,shell_accent_style
from gi.repository import Gio,GLib
ROOT=pathlib.Path(__file__).resolve().parent
THEME=pathlib.Path.home()/'.themes/mirc'
def render(accent_override=None, reload_shell=True):
 outputs={}
 state=accent_override if accent_override is not None else accent_state.load()
 opts=json.loads((ROOT/'options.json').read_text());p=json.loads((ROOT/'palette.json').read_text());ink=opts.get('ink',True)
 dock=Gio.Settings.new('org.gnome.shell.extensions.dash-to-dock')
 dock.set_string('transparency-mode','FIXED');dock.set_double('background-opacity',0.0 if opts.get('dock_clear',True) else 0.65)
 schema_dir=str(pathlib.Path.home()/'.local/share/gnome-shell/extensions/blur-my-shell@aunetx/schemas')
 source=Gio.SettingsSchemaSource.new_from_directory(schema_dir,Gio.SettingsSchemaSource.get_default(),False)
 app=Gio.Settings.new_full(source.lookup('org.gnome.shell.extensions.blur-my-shell.applications',False),None,None)
 app.set_boolean('blur',opts.get('app_blur',True));app.set_boolean('enable-all',False)
 app.set_strv('whitelist',['org.gnome.*','gnome-control-center','gnome-calculator','gnome-text-editor','nautilus','org.gtk.gtk4.NodeEditor'])
 app.set_boolean('dynamic-opacity',False);app.set_int('opacity',255);app.set_int('corner-radius',int(p.get('window_radius',12)))
 accent=accent_state.effective(state)
 foreground=accent_state.foreground(accent)
 for src in (ROOT/'palette-base').glob('*/*.css'):
  rel=src.relative_to(ROOT/'palette-base');s=src.read_text();shell=rel.parts[0]=='gnome-shell'
  s=accent_tokens.semanticize(s,shell)
  if ink:
   mapping={'#1e1e1e':'window','#181818':'view','#1b1b1b':'view','#191919':'view','#252525':'surface','#2b2b2b':'surface','#303030':'raised','#121212':'view','#171717':'surface','#161616':'surface','#30313b':'surface','#252530':'surface'}
   for old,key in mapping.items():s=re.sub(re.escape(old)+r'\b',p[key] if shell else '@mirc_'+key,s,flags=re.I)
  if shell:
   if opts.get('dock_clear',True):
    s+='\n#dashtodockContainer .dash-background, #dashtodockContainer:overview .dash-background, #dash .dash-background { background: transparent !important; border: none !important; box-shadow: none !important; }\n'
   if ink:
    rgb=','.join(str(int(p['surface'][i:i+2],16)) for i in (1,3,5))
    s+='\n.popup-menu-content { background-color: rgba('+rgb+','+str(p['opacity'])+'); }\n'
  else:
   definitions='@define-color mirc_accent '+accent+';\n'
   definitions+=''.join('@define-color mirc_'+k+' '+p[k]+';\n' for k in ['window','view','surface','raised','text','muted'])
   s=definitions+s
   s+='\n@define-color mirc_accent_fg '+foreground+';\n'
   if rel.parts[0]=='gtk-4.0':s+='\n:root { --accent-bg-color: '+accent+'; --accent-color: '+accent+'; --accent-fg-color: '+foreground+'; }\n'
   s+='\n@define-color accent_fg_color '+foreground+';\n@define-color theme_selected_fg_color '+foreground+';\n'
   s+='\n@define-color accent_bg_color @mirc_accent;\n@define-color accent_color @mirc_accent;\n@define-color theme_selected_bg_color @mirc_accent;\n'
   if ink:
    for key,val in {'window_bg_color':'window','view_bg_color':'view','headerbar_bg_color':'window','headerbar_backdrop_color':'window','sidebar_bg_color':'view','sidebar_backdrop_color':'view','card_bg_color':'surface','popover_bg_color':'surface','dialog_bg_color':'window','theme_bg_color':'window','theme_base_color':'view'}.items():s+='@define-color '+key+' @mirc_'+val+';\n'
    s+='\nwindow.background { background-color: @mirc_window; color: @mirc_text; }\n'
  if not shell:
   radius=p.get('window_radius',12)
   s+="\nwindow.csd, window.csd > decoration, decoration { border-radius: %dpx; }\n" % radius
   if rel.parts[0]=='gtk-4.0':s+="window.csd > contents { border-radius: %dpx; }\n" % radius
   if ink:
    s+="@define-color window_bg_color alpha(@mirc_window,%s);\n@define-color theme_bg_color alpha(@mirc_window,%s);\n" % (p['window_opacity'],p['window_opacity'])
    s+="window.background { background-color: alpha(@mirc_window,%s); } window.background > contents { background-color: transparent; }\n" % p['window_opacity']
    s+=".navigation-sidebar, .sidebar { background-color: alpha(@mirc_view,0.45); }\n"
   if opts.get('sidebar_cards',False):
    navigation=(ROOT/'sidebar.css').read_text()
    for token,value in {'radius':p.get('sidebar_radius',8),'selected':p.get('sidebar_selected_alpha',0.09),'hover':p.get('sidebar_hover_alpha',0.045),'selected_hover':p.get('sidebar_selected_hover_alpha',0.13)}.items():navigation=navigation.replace('{{'+token+'}}',str(value))
    s+=navigation
   if opts.get('compact_header_actions',True):s+=(ROOT/'header-actions.css').read_text().replace('{{height}}',str(p.get('header_action_height',24)))
   if rel.parts[0]=='gtk-3.0' and opts.get('compact_header_actions',True):s+='\nheaderbar.titlebar button:not(.titlebutton) { min-height: 24px; padding-top: 0; padding-bottom: 0; margin-top: 3px; margin-bottom: 3px; }\n'
   s+=(ROOT/'header-button-surfaces.css').read_text().replace('{{height}}',str(p.get('header_action_height',24)))
   s+=(ROOT/'window-controls.css').read_text().replace('{{radius}}',str(radius))
   if rel.parts[0]=='gtk-3.0':s+='\n .background.csd:not(.maximized):not(.fullscreen) { border-radius: 0 0 %dpx %dpx; }\n.background.csd > decoration { border-radius: %dpx; }\n' % (radius,radius,radius)
  elif opts.get('compact_notifications',True):
   s+="\n.datemenu-calendar-column { background: transparent !important; border: none !important; box-shadow: none !important; padding: 0; margin: 0; }\n.message-list { min-height: 0; width: 320px; margin: 8px 0 0; padding: 0; border: none; }\n.message-list-placeholder { min-height: 0; }\n.message-list-placeholder StIcon { icon-size: 18px; }\n.message-list-controls { padding: 4px 0; }\n.datemenu-today-button { background: transparent !important; }\n"
  if not shell and opts.get('hide_scrollbars',False):
   s+='\n/* Invisible GTK scrollbars; retain scrolling and hit area. */\nscrollbar, scrollbar:hover, scrollbar:backdrop { opacity: 0; }\n'
  if rel.parts[0]=='gtk-4.0':
   s+='\nbutton.background-preview-button, button.background-preview-button:checked { border-radius: 12px; }\n'
   s+='\npopover.background, popover.menu { background-color: transparent; background-image: none; box-shadow: none; }\npopover > contents { background-color: @mirc_surface; border-radius: 12px; }\n'
  if not shell and opts.get('hide_header_subtitles',False):
   s+='\n/* Hide only window title subtitles, not page descriptions. */\nheaderbar .subtitle, .titlebar .subtitle, windowtitle .subtitle { font-size: 0; min-height: 0; min-width: 0; margin: 0; padding: 0; opacity: 0; }\n'
  if not shell and opts.get('strict_controls',False):
   controls=(ROOT/'strict-controls.css').read_text()
   for token in ['switch_width','switch_height','switch_knob','track','scale_knob','dropdown_height']:controls=controls.replace('{{'+token+'}}',str(p[token]))
   s+=controls
   if rel.parts[0]=='gtk-4.0':s+='\nswitch { font-size: inherit; } switch image { -gtk-icon-size: 12px; } scale slider { transform: none; }\n'
  if not shell and opts.get('outline_groups',False):
   s+=(ROOT/'outline-groups.css').read_text().replace('{{radius}}',str(p.get('group_radius',12))).replace('{{border_alpha}}',str(p.get('group_border_alpha',0.08))).replace('{{fill_alpha}}',str(p.get('group_fill_alpha',0.023))).replace('{{separator_alpha}}',str(p.get('group_separator_alpha',0.08)))
  # Replace leftover source-theme purple tints with the chosen accent.
  rgb=','.join(str(int(accent[i:i+2],16)) for i in (1,3,5))
  def tint(m):return 'rgba('+rgb+','+m.group(1)+')' if shell else 'alpha(@mirc_accent,'+m.group(1)+')'
  s=re.sub(r'rgba\(117,\s*84,\s*209,\s*([0-9.]+)\)',tint,s)
  if shell:
   s=s.replace('-st-accent-fg-color',foreground)
   if state['mode']=='custom':s=s.replace('-st-accent-color',accent)
   s+='\n.mirc-battery-track { border: 1px solid '+p['muted']+'; } .mirc-battery-tooltip { background-color: '+p['surface']+'; color: '+p['text']+'; } .mirc-charge-indicator { color: '+accent+'; }\n'
   s+='\n.mirc-battery-fill { background-color: '+(accent if state['mode']=='custom' else '-st-accent-color')+'; }\n'
  if not shell:
   s+='\nbutton.link.mirc-accent-swatch { min-width: 30px; min-height: 30px; padding: 0; margin: 4px; border-radius: 999px; border: 2px solid transparent; box-shadow: none; }\nbutton.link.mirc-accent-swatch label { opacity: 0; font-size: 0; min-width: 0; min-height: 0; }\nbutton.link.mirc-accent-action { padding: 6px 12px; border-radius: 8px; background: alpha(@mirc_text,0.06); box-shadow: none; }\nbutton.link.mirc-accent-action label { color: @mirc_text; text-decoration-line: none; }\nbutton.link.mirc-accent-action:hover { background: alpha(@mirc_text,0.12); }\n'
   for i,preset in enumerate(json.loads((ROOT/'accents/presets.json').read_text())):
    chosen=state['mode']=='custom' and preset['hex'].upper()==accent.upper()
    s+='button.link.mirc-accent-preset-'+str(i)+' { background: '+preset['hex']+'; border-color: '+('@mirc_text' if chosen else 'transparent')+'; }\n'
  if not shell:
   s+='\nbutton.suggested-action, button.suggested-action label { color: @mirc_accent_fg; }\ncheck:checked, radio:checked { color: @mirc_accent_fg; }\n'
  else:
   shell_accent=accent if state['mode']=='custom' else '-st-accent-color'
   s+='\n.quick-toggle:checked, .quick-toggle:checked StLabel, .quick-toggle:checked StIcon { color: '+foreground+' !important; }\n.calendar-today { background-color: '+shell_accent+' !important; color: '+foreground+' !important; }\n'
  if shell and state['mode']=='custom':s+=bms_accent.overrides(accent,foreground)
  outputs[rel]=s
 # CSS is parsed in a staging directory before touching active files or reloading Shell.
 with tempfile.TemporaryDirectory(prefix='mirc-accent-') as temporary:
  stage=pathlib.Path(temporary)
  for rel,css in outputs.items():
   target=stage/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(css)
  for version,paths in [('3.0',['gtk-3.0/gtk.css']),('4.0',['gtk-4.0/gtk.css','gtk-4.0/libadwaita.css'])]:
   subprocess.run(['/usr/bin/python3',str(ROOT/'validate-css.py'),version,*[str(stage/x) for x in paths]],check=True,capture_output=True,text=True)
  for rel,css in outputs.items():
   target=THEME/rel;tmp=target.with_suffix('.mirc-tmp');tmp.write_text(css);os.replace(tmp,target)
 if reload_shell:
  shell_accent_style.sync(state,accent,foreground)
  settings=Gio.Settings.new('org.gnome.shell.extensions.user-theme');settings.set_string('name','');Gio.Settings.sync();settings.set_string('name','mirc');Gio.Settings.sync()
if __name__=='__main__':
 render()
 if '--watch' in sys.argv:
  settings=Gio.Settings.new('org.gnome.desktop.interface');settings.connect('changed::accent-color',lambda *a:render());GLib.MainLoop().run()
