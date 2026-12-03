from pathlib import Path
import sys, re
root=Path(__file__).resolve().parent
p=(root/'index.html').read_text(encoding='utf-8')
p=re.sub(r'<link rel="stylesheet" href="style\.css[^"]*">',lambda _: '<style>\n'+(root/'style.css').read_text(encoding='utf-8')+'\n</style>',p)
for f in ['i18n.js','catalogue.js','variants.js','engine.js','experimental.js','agents.js','art.js','assets-map.js','ui-rules.js','network.js','ux.js','mobile.js','app.js']:
    p=re.sub(r'<script src="'+re.escape(f)+r'[^"]*"></script>',lambda _:'<script>\n'+(root/f).read_text(encoding='utf-8').replace('</script>','<\\/script>')+'\n</script>',p)
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'standalone.html'
out.write_text(p,encoding='utf-8')
