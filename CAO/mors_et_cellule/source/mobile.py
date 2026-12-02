from inspect_geom import *
from math import sqrt
O=Path('outputs/analyse_machine'); D=Path('/Users/zoe/Downloads')
def pattern(xs,ys,d):return [(x,y,d) for x in xs for y in ys]
mount=pattern([-15,15],[-37,37],5.5)
base=pattern([-18,18],[-13,13],5.5)
grip=pattern([0],[-55,55],6.6)
def plate(name,x1,x2,w,h,holes):
 s=c.Solid.makeBox(x2-x1,w,h,(x1,-w/2,0))
 if name in ('Mors_fixe','Mors_mobile'):
  s=s.fillet(1.0,s.Edges())
 for x,y,d in holes:s=s.cut(c.Solid.makeCylinder(d/2,h,(x,y,0)))
 if name=='Mors_fixe':
  for x,y,d in grip:
   s=s.cut(c.Solid.makeCylinder(4,9,(x,y,1)))
 if name=='Mors_fixe':
  for x,y,d in base:
   s=s.cut(c.Solid.makeCylinder(4.5,5,(x,y,5)))
 if name=='Mors_fixe':
  rim=[e for e in s.Edges() if e.geomType()=='CIRCLE' and abs(e.BoundingBox().zmin-10)<1e-6 and abs(e.BoundingBox().zmax-10)<1e-6]
  s=s.fillet(0.3,rim)
 if name=='Table':
  s=s.cut(c.Solid.makeBox(54,62,2,(-27,-31,0)))
  for x,y,d in pattern([-18,18],[-13,13],6.4):
   s=s.cut(c.Solid.makeCylinder(d/2,7.8,(x,y,4.2)))
 assert s.isValid()
 return s
pieces=[('Table',plate('Table',-26,26,88,12,mount+pattern([0],[-37,37],5.5)),0),('Mors_fixe',plate('Mors_fixe',-26,26,130,10,base+pattern([-15,15],[-37,37],10)),12),('Mors_mobile',plate('Mors_mobile',-26,26,130,10,grip),23)]
A=c.Assembly(name='Machine_traction')
def add(name,s,col):A.add(s,name=name,color=c.Color(*col))
def machine_coords(s):
 return s.translate((-84.771,-36.396842634,-150.000268329)).rotate((0,0,0),(1,0,0),90)
rail=read(D/'LK60-40DL10S3-210.step')
add('Axe_LK60',machine_coords(rail),(.57,.61,.64))
motor=read(D/'A6M40-100L2A1-M17.STEP').rotate((0,0,0),(0,1,0),-90).translate((200.271,11.397,150))
mot=motor.Solids()
add('Servomoteur_A6M40',machine_coords(c.Compound.makeCompound([s for i,s in enumerate(mot) if i!=10])),(.29,.32,.35))
add('Clavette_moteur_en_vue_eclatee',machine_coords(mot[10].translate((0,35,0))),(.80,.48,.20))
driver=read(D/'A6-200RS.stp').translate((20,0,0)).rotate((0,0,0),(0,1,0),90).translate((-130,180,0))
add('Variateur_A6_200RS_position_indicative',driver,(.44,.46,.49))
for name,s,z in pieces:
 c.exporters.export(s,str(O/(name+'.step')))
 p=s.translate((0,0,z))
 assert p.intersect(machine_coords(rail.Solids()[27])).Volume()<.001
 add(name,p,(.24,.49,.59) if z==0 else (.84,.58,.23))
def cyl(r,h,z):return c.Solid.makeCylinder(r,h,(0,0,z))
def screw(d,L,top):
 sh=cyl(d/2,L,top-L).fuse(cyl({5:4.25,6:5}[d],d,top))
 key=c.Workplane('XY').polygon(6,({5:4,6:5}[d])*2/sqrt(3)).extrude(d/2).val().translate((0,0,top+d/2))
 return sh.cut(key)
def item(n,s,x,y):add(n,s.translate((x,y,0)),(.28,.29,.30))
for i,(x,y,d) in enumerate(mount):item('Vis_table_M5x20_'+str(i+1),screw(5,20,12),x,y)
for i,(x,y,d) in enumerate(base):item('Vis_mors_M5x12_'+str(i+1),screw(5,12,17),x,y)
for i,(x,y,d) in enumerate(grip):
 item('Vis_serrage_M6x18_'+str(i+1),screw(6,18,34.6),x,y)
 item('Rondelle_M6_'+str(i+1),cyl(6,1.6,33).cut(cyl(3.2,1.6,33)),x,y)
print('collision moteur/accouplement',motor.Solids()[10].intersect(rail.Solids()[23]).Volume(),flush=True)
A.save(str(O/'Machine_traction.step'))
sub=c.Assembly(name='Table_et_mors')
for child in A.children[4:]:sub.add(child)
sub.save(str(O/'Table_et_mors.step'))
