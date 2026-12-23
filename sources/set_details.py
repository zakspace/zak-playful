"""Put your own details into every file, then rebuild.
Usage (from the repository root):  python3 sources/set_details.py GITHUB_USERNAME "Your Name" you@example.com"""
import sys,pathlib,subprocess
if len(sys.argv)!=4: sys.exit(__doc__)
user,name,email=sys.argv[1:]
root=pathlib.Path(__file__).resolve().parent.parent
for p in root.rglob('*'):
    if p.suffix in ('.txt','.md','.html','.py','.plist') and p.name!='set_details.py' and 'documentation' not in p.parts:
        s=p.read_text(encoding='utf-8')
        t=s.replace('YOUR-USERNAME',user).replace('YOUR NAME',name).replace('your@email',email)
        if t!=s: p.write_text(t,encoding='utf-8')
subprocess.run(['sh',str(root/'sources'/'build.sh')],check=True)
print('Done. Fonts rebuilt in fonts/ttf')
