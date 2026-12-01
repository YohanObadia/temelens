from pathlib import Path
import sys
root=Path(__file__).resolve().parent
p=(root/'index.html').read_text(encoding='utf-8')
p=p.replace('<link rel="stylesheet" href="style.css">','<style>\n'+(root/'style.css').read_text(encoding='utf-8')+'\n</style>')
for f in ['catalogue.js','engine.js','art.js','assets-map.js','network.js','app.js']:
    p=p.replace('<script src="'+f+'"></script>','<script>\n'+(root/f).read_text(encoding='utf-8').replace('</script>','<\\/script>')+'\n</script>')
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'standalone.html'
out.write_text(p,encoding='utf-8')
