import cadquery as c,sys
from pathlib import Path
def bounds(s):
 b=s.BoundingBox()
 return tuple(round(t,2) for t in (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))
def read(p):return c.importers.importStep(str(p)).val()
if __name__=='__main__':
 for p in Path('/Users/zoe/Downloads').glob('*'):
  if p.name in ['LK60-40DL10S3-210.step','A6-200RS.stp','A6M40-100L2A1-M17.STEP']:
   s=read(p);print(p.name,bounds(s),len(s.Solids()))
   for i,x in enumerate(s.Solids()):
    if 'LK60' in p.name or x.Volume()>5000:print(i,bounds(x),round(x.Volume()))
