import sys, os, subprocess, shutil
from pptx import Presentation
# usage: python render.py <deck.pptx> <outdir>  -> <outdir>/sNN.pptx.png per slide (Quick Look renders only slide 1 of a deck)
src = sys.argv[1]
outdir = sys.argv[2]
shutil.rmtree(outdir, ignore_errors=True); os.makedirs(outdir, exist_ok=True)
n = len(Presentation(src).slides)
for i in range(n):
    prs = Presentation(src)
    lst = prs.slides._sldIdLst
    for j, sldId in enumerate(list(lst)):
        if j != i:
            prs.part.drop_rel(sldId.rId); lst.remove(sldId)
    one = f'{outdir}/s{i+1:02d}.pptx'
    prs.save(one)
    subprocess.run(['qlmanage','-t','-s','1600','-o',outdir,one],capture_output=True)
    png = f'{outdir}/s{i+1:02d}.pptx.png'
    print(i+1, os.path.exists(png), flush=True)
print('DONE', n)
