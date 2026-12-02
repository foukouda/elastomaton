from inspect_geom import *
O=Path('outputs/analyse_machine')
D=Path('/Users/zoe/Downloads')
def machine(s):return s.translate((-84.771,-36.396842634,-150.000268329)).rotate((0,0,0),(1,0,0),90)
rail=machine(read(D/'LK60-40DL10S3-210.step'))
cell=read(D/'Load_Cell_CK__P1_4/Load_Cell_CK_ P1_4.STEP').rotate((0,0,0),(0,1,0),90).rotate((0,0,0),(1,0,0),90).translate((-284.7,0,0))
fixed=c.Solid.makeBox(8,29,18,(-292.7,-44,-9))
spar=c.Solid.makeBox(34.2,10,39.5,(-292.7,-40,-48.5))
wall=c.Solid.makeBox(8,60,48.5,(-266.5,-30,-48.5))
link=c.Solid.makeBox(8,4,39.5,(-266.5,-34,-48.5))
support=fixed.fuse(spar,wall,link).clean()
support=support.cut(c.Solid.makeBox(9,17,10,(-267,14,-9)))
for y in [-35,-20]:support=support.cut(c.Solid.makeCylinder(2.75,8,(-292.7,y,0),(1,0,0)))
for y in [-26,26]:
 for z in [-43.496842634,-30.996842634]:support=support.cut(c.Solid.makeCylinder(1.7,8,(-266.5,y,z),(1,0,0)))
# loaded end plate, attaches to the two M4 holes at y=20 and y=35
tab=c.Solid.makeBox(10,30,21,(-272,15,-8))
lower=c.Solid.makeBox(52,130,9,(-263,-65,13))
lower=lower.fillet(1,lower.Edges())
join=c.Solid.makeBox(2,30,2,(-264,15,12))
jaw=lower.fuse(tab,join).clean()
for y in [20,35]:
 jaw=jaw.cut(c.Solid.makeCylinder(2.25,10,(-272,y,0),(1,0,0)))
 jaw=jaw.cut(c.Solid.makeCylinder(3.75,4.2,(-266.2,y,0),(1,0,0)))
for y in [-55,55]:jaw=jaw.cut(c.Solid.makeCylinder(4,8.5,(-237,y,13.5)))
upper=read(Path('outputs/analyse_machine/Mors_mobile.step')).translate((-237,0,23))
for n,s in [('Support_cellule',support),('Mors_capteur_inferieur',jaw),('Mors_capteur_superieur',upper.translate((237,0,-23)))]:
 assert s.isValid(),n
 c.exporters.export(s,str(O/(n+'.step')))
A=c.Assembly(name='Machine_cellule_transversale')
for n,s in [('Profil',rail),('Mors_mobile',read(Path('outputs/analyse_machine/Table_et_mors.step'))),('Cellule',cell),('Support',support),('Mors_fixe',jaw),('Plaque_superieure',upper)]:A.add(s,name=n)
A.save(str(O/'Machine_cellule.step'))
for n,a,b in [('support_cellule',support,cell),('mors_cellule',jaw,cell),('support_profil',support,rail),('mors_profil',jaw,rail),('support_mors',support,jaw)]:
 print(n,a.intersect(b).Volume(),flush=True)
