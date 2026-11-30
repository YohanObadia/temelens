"""Build a single-file local/openable variant from the static source."""
from pathlib import Path
import base64, json, re
root=Path(__file__).parent
assets={p.stem:'data:image/svg+xml;base64,'+base64.b64encode(p.read_bytes()).decode() for p in (root/'assets').glob('*.svg')}
html=(root/'index.html').read_text()
css=(root/'style.css').read_text()
parts=[]
for name in ['catalogue.js','i18n.js','engine.js','app.js']:
    js=(root/name).read_text()
    js=re.sub(r'^import .*?;\s*','',js,flags=re.M)
    js=re.sub(r'^export\s+','',js,flags=re.M)
    js=js.replace('`assets/${e||\'neutre\'}.svg`',"INLINE_ASSETS[e||'neutre']")
    parts.append(js)
html=html.replace('href="style.css?v=1.2.2-net1"','href="data:text/css;base64,'+base64.b64encode(css.encode()).decode()+'"')
html=html.replace('src="assets/logo.svg"','src="'+assets['logo']+'"')
html=html.replace('<script type="module" src="app.js?v=1.2.2-net1"></script>','<script type="module">\nconst INLINE_ASSETS='+json.dumps(assets)+';\n'+'\n'.join(parts)+'\n</script>')
(root/'standalone.html').write_text(html)
