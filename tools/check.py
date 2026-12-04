#!/usr/bin/env python3
"""Dependency-free source/documentation checks; not a visual or install test."""
import ast,pathlib,re,subprocess,shutil,sys
root=pathlib.Path(__file__).resolve().parents[1]
errors=[]
for p in [*(root/'src').rglob('*.py'),*(root/'tools').rglob('*.py')]:
 try:ast.parse(p.read_text(),filename=str(p))
 except SyntaxError as e:errors.append(str(e))
for p in root.rglob('*.md'):
 if '.git' in p.parts:continue
 for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text()):
  if target.startswith(('http:','https:','#','mailto:')):continue
  if not (p.parent/target.split('#')[0]).exists():errors.append(f'{p.relative_to(root)}: missing {target}')
for private in ['src/accents/active.json','src/accents/shell-watch-ready']:
 if (root/private).exists():errors.append('Personal runtime state included: '+private)
if shutil.which('node'):
 for p in (root/'extension').glob('*.js'):
  if subprocess.run(['node','--check',str(p)],capture_output=True).returncode:errors.append('JavaScript syntax: '+str(p))
else:print('SKIP: JavaScript syntax (node is unavailable)')
if errors:
 print('\n'.join(errors));sys.exit(1)
print('PASS: Python syntax, documentation links, private-state exclusion, available JavaScript syntax checks.')
print('Not covered: GTK parsing, live appearance, installation, rollback or dependency compatibility.')
