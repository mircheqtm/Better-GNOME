#!/usr/bin/python3
"""Optional Settings integration. Rebuild overlay from installed UI each launch."""
import pathlib,subprocess,json,os,sys,xml.etree.ElementTree as ET
import accent_state
root=pathlib.Path(__file__).resolve().parent
folder=root/'accents/settings-overlay';folder.mkdir(parents=True,exist_ok=True)
resource='/org/gnome/control-center/background/cc-background-panel.ui'
source=subprocess.check_output(['gresource','extract','/usr/bin/gnome-control-center',resource],text=True)
xml=ET.fromstring(source)
page=next(x for x in xml.iter('object') if x.get('class')=='AdwPreferencesPage')
child=ET.Element('child');group=ET.SubElement(child,'object',{'class':'AdwPreferencesGroup'})
def prop(obj,name,value):ET.SubElement(obj,'property',{'name':name}).text=value
prop(group,'title','mirc accent');prop(group,'description','Curated colors and RGB / HEX. Applied only after OK.')
boxchild=ET.SubElement(group,'child');box=ET.SubElement(boxchild,'object',{'class':'GtkBox'});prop(box,'orientation','vertical');prop(box,'spacing','8')
flowchild=ET.SubElement(box,'child');flow=ET.SubElement(flowchild,'object',{'class':'GtkFlowBox'});prop(flow,'selection-mode','none');prop(flow,'max-children-per-line','8');prop(flow,'min-children-per-line','4');prop(flow,'column-spacing','8');prop(flow,'row-spacing','4')
for i,preset in enumerate(json.loads((root/'accents/presets.json').read_text())):
 c=ET.SubElement(flow,'child');link=ET.SubElement(c,'object',{'class':'GtkLinkButton'});prop(link,'label',preset['name']);style=ET.SubElement(link,'style');ET.SubElement(style,'class',{'name':'mirc-accent-swatch'});ET.SubElement(style,'class',{'name':'mirc-accent-preset-'+str(i)});prop(link,'uri','mirc-theme://accent?color='+preset['hex'][1:]);prop(link,'tooltip-text',preset['name']+' · '+preset['hex']);prop(link,'halign','center');prop(link,'valign','center')
for label,uri in [('Custom color… RGB / HEX','mirc-theme://accent'),('Return to system accent…','mirc-theme://accent?mode=system')]:
 c=ET.SubElement(box,'child');link=ET.SubElement(c,'object',{'class':'GtkLinkButton'});prop(link,'label',label);prop(link,'uri',uri);prop(link,'halign','start');style=ET.SubElement(link,'style');ET.SubElement(style,'class',{'name':'mirc-accent-action'})
# Insert after native Accent Color and before Background; preserve all existing IDs/signals.
children=list(page);index=next((i for i,c in enumerate(children) if any(p.text=='Background' for p in c.iter('property') if p.get('name')=='title')),len(children));page.insert(index,child)
state=accent_state.load()
if state['mode']=='custom':
 for g in page.iter('object'):
  if g.get('class')=='AdwPreferencesGroup' and any(p.text=='Accent Color' for p in g.findall('property')):prop(g,'visible','false')
background=folder/'background';background.mkdir(exist_ok=True)
(background/'cc-background-panel.ui').write_text(ET.tostring(xml,encoding='unicode'))
# Native CcMaskPaintable follows a fixed enum directly, not CSS variables.
# Adapt every resource template using its public rgba/follow-accent properties.
resources=subprocess.check_output(['gresource','list','/usr/bin/gnome-control-center'],text=True).splitlines()
for name in resources:
 if not name.startswith('/org/gnome/control-center/') or not name.endswith('.ui') or name==resource:continue
 data=subprocess.check_output(['gresource','extract','/usr/bin/gnome-control-center',name],text=True)
 if 'CcMaskPaintable' not in data:continue
 tree=ET.fromstring(data);changed=False
 for obj in tree.iter('object'):
  if obj.get('class')!='CcMaskPaintable':continue
  follow=next((p for p in obj.findall('property') if p.get('name')=='follow-accent'),None)
  if follow is not None and follow.text.lower()=='true' and state['mode']=='custom':
   follow.text='false';prop(obj,'rgba',accent_state.effective(state));changed=True
 target=folder/name.removeprefix('/org/gnome/control-center/')
 if changed:
  target.parent.mkdir(parents=True,exist_ok=True);target.write_text(ET.tostring(tree,encoding='unicode'))
 elif target.exists():target.unlink()

entry='/org/gnome/control-center='+str(folder)
os.environ['G_RESOURCE_OVERLAYS']=entry+(':'+os.environ['G_RESOURCE_OVERLAYS'] if os.environ.get('G_RESOURCE_OVERLAYS') else '')
os.execv('/usr/bin/gnome-control-center',['gnome-control-center',*sys.argv[1:]])
