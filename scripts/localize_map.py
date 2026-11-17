"""Vendor public JS/CSS used by Folium; map data work without CDN access."""
from pathlib import Path
import re, requests
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'outputs/carte_acces_verre.html'
text=path.read_text(encoding='utf-8')
assets=ROOT/'outputs/assets'; assets.mkdir(exist_ok=True)
links=re.findall(r'(?:src|href)="(https://[^\"]+\.(?:js|css))"',text)
for i,url in enumerate(dict.fromkeys(links)):
    name=f'{i:02d}_'+url.rsplit('/',1)[-1]
    dest=assets/name
    if not dest.exists():
        r=requests.get(url,timeout=60); r.raise_for_status(); dest.write_bytes(r.content)
    text=text.replace(url,'assets/'+name)
path.write_text(text,encoding='utf-8')
print('Localized assets:',len(links))
