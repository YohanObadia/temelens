from pathlib import Path
import sys, re
root=Path(__file__).resolve().parent
p=(root/'index.html').read_text(encoding='utf-8')
for css in ['style.css','fantasy.css','hand.css','ui-audit.css','nav.css','boreal.css']:
    p=re.sub(r'<link rel="stylesheet" href="'+re.escape(css)+r'[^"]*">',lambda _: '<style>\n'+(root/css).read_text(encoding='utf-8')+'\n</style>',p)
for f in ['i18n.js','catalogue.js','variants.js','engine.js','experimental.js','agents.js','v09.js','catalogue-v101.js','v101.js','art.js','assets-map.js','ui-rules.js','network.js','ux.js','mobile.js','app.js']:
    p=re.sub(r'<script src="'+re.escape(f)+r'[^"]*"></script>',lambda _:'<script>\n'+(root/f).read_text(encoding='utf-8').replace('</script>','<\\/script>')+'\n</script>',p)
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'standalone.html'
out.write_text(p,encoding='utf-8')
