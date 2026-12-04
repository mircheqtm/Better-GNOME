"""Translate the inherited theme's violet accent family to semantic expressions."""
import colorsys,re

def is_legacy_accent(r,g,b):
 h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
 return 225<=h*360<=305 and s>=0.18 and l>=0.055

def semanticize(css,shell=False):
 token='-st-accent-color' if shell else '@mirc_accent'
 def hex_color(m):
  rgb=[int(m.group(0)[i:i+2],16) for i in (1,3,5)]
  if not is_legacy_accent(*rgb):return m.group(0)
  _,light,_=colorsys.rgb_to_hls(*[c/255 for c in rgb])
  if light>0.83:
   fraction=min(0.94,max(0.65,(light-0.55)/0.45))
   return 'st-mix('+token+', #ffffff, '+str(round(fraction*100))+'%)' if shell else 'mix('+token+', #ffffff, '+str(round(fraction,3))+')'
  if light<0.28:
   return 'st-mix('+token+', #000000, 40%)' if shell else 'shade('+token+',0.65)'
  return token
 css=re.sub(r'#[0-9a-fA-F]{6}\b',hex_color,css)
 def rgba_color(m):
  r,g,b=[int(m.group(i)) for i in (1,2,3)];a=m.group(4)
  if not is_legacy_accent(r,g,b):return m.group(0)
  if shell:return 'st-transparentize('+token+','+str(round(1-float(a),4))+')'
  return 'alpha('+token+','+a+')'
 return re.sub(r'rgba\(\s*(\d+),\s*(\d+),\s*(\d+),\s*([0-9.]+)\s*\)',rgba_color,css)
