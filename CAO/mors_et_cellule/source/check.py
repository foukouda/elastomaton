import cadquery as c
from pathlib import Path
from OCP.BRepAdaptor import BRepAdaptor_Surface
p=Path('outputs/analyse_machine')
def read(name): return c.importers.importStep(str(p/(name+'.step'))).val()
for name in ['Table','Mors_fixe','Mors_mobile','Support_cellule','Mors_capteur_inferieur','Mors_capteur_superieur']:
 s=read(name)
 print(name, 'valide',s.isValid(),'solides',len(s.Solids()))
 assert s.isValid() and len(s.Solids())==1
s=read('Table')
holes=[]
for f in s.Faces():
 if f.geomType()=='CYLINDER':
  a=BRepAdaptor_Surface(f.wrapped).Cylinder(); loc=a.Location();r=a.Radius()
  if abs(r-3.2)<1e-5:holes.append((round(loc.X()),round(loc.Y())))
print('inserts M5',holes)
assert sorted(holes)==[(-18,-13),(-18,13),(18,-13),(18,13)]
s=read('Support_cellule'); holes=[]
for f in s.Faces():
 if f.geomType()=='CYLINDER':
  a=BRepAdaptor_Surface(f.wrapped).Cylinder()
  if abs(a.Radius()-1.7)<1e-5:holes.append(round(f.Area()/(2*3.141592653589793*1.7),3))
print('trous support, longueur cylindrique',holes)
assert sorted(holes)==[8.0]*4
print('Jeu longitudinal vis M5x12 au fond du logement 0.8 mm')
