"""Adapt installed Blur my Shell accent rules without modifying the dependency."""
import pathlib,re

def overrides(accent,foreground):
 path=pathlib.Path.home()/'.local/share/gnome-shell/extensions/blur-my-shell@aunetx/stylesheet.css'
 if not path.exists():return ''
 source=re.sub(r'/\*.*?\*/','',path.read_text(),flags=re.S);rules=[]
 for match in re.finditer(r'([^{}]+)\{([^{}]*)\}',source):
  selectors,body=match.groups()
  if '-st-accent-' not in body:continue
  selectors=','.join(re.sub(r'(\.bms-[\w-]+)',lambda m:m[0]+m[0],s.strip(),count=1) for s in selectors.split(','))
  if '.bms-' not in selectors:continue
  # Keep only final declaration of each property; drop legacy fixed-blue fallbacks.
  declarations={}
  for raw in body.split(';'):
   if ':' in raw:
    key,value=raw.split(':',1);declarations[key.strip()]=value.strip()
  body=';'.join(key+':'+value for key,value in declarations.items())
  body=body.replace('-st-accent-fg-color',foreground).replace('-st-accent-color',accent)
  rules.append(selectors+'{'+body+';}')
 return '\n/* mirc accent compatibility for installed Blur my Shell */\n'+'\n'.join(rules)+'\n'
