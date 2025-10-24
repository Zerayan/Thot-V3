import math
from ezdxf.addons.drawing import matplotlib

def supprimer_elements_calque(msp, calcque: str):
  for e in msp.query(f'*[layer=="{calcque}"]'):
    msp.delete_entity(e)

# Définition des blocs
def define_blocs(doc):
    Bloc_Vanne = doc.blocks.new(name="Bloc Vanne")
    #Bloc_Vanne.add_circle(center=(0,0), radius=1,dxfattribs={'color': 6})
    Bloc_Vanne.add_lwpolyline([(0,-2),(0,2),(5,-2),(5,2),(0,-2)])
    #Bloc_Vanne.add_circle(center=(5,0), radius=2,dxfattribs={'color': 6})

    Bloc_VanneNF = doc.blocks.new(name="Bloc Vanne NF")
    #Bloc_VanneNF.add_circle(center=(0,0), radius=1,dxfattribs={'color': 6})
    Bloc_VanneNF.add_hatch(color=7).paths.add_polyline_path([(0,-2),(0,2),(5,-2),(5,2),(0,-2)], is_closed=True)
    #Bloc_VanneNF.add_circle(center=(5,0), radius=2,dxfattribs={'color': 6})
    
    Bloc_Comp = doc.blocks.new(name="Bloc Compresseur")
    #Bloc_Comp.add_circle(center=(0,0), radius=1,dxfattribs={'color': 6})
    Bloc_Comp.add_lwpolyline([(0,0),(0,30),(50,30),(50,0),(0,0)])
    Bloc_Comp.add_open_spline([(50,5),(51.25,6),(52.5,3),(53.75,6),(55,5)])
    Bloc_Comp.add_circle(center=(53,75.6), radius=1,dxfattribs={'color': 6})
    Bloc_Comp.add_attdef('Nom', (1, 27), dxfattribs={'height': 1.5, 'color': 0})
    Bloc_Comp.add_attdef('Mod', (1, 24.5), dxfattribs={'height': 1.5, 'color': 0})
    Bloc_Comp.add_attdef('Opt', (1, 22), dxfattribs={'height': 1, 'color': 0})
    Bloc_Comp.add_attdef('Débit', (1, 20), dxfattribs={'height': 1, 'color': 0})
    Bloc_Comp.add_attdef('Elec', (1, 18), dxfattribs={'height': 1, 'color': 0})
    Bloc_Comp.add_attdef('Racc', (1, 16), dxfattribs={'height': 1, 'color': 0})
    Bloc_Comp.add_attdef('Dim', (1, 14), dxfattribs={'height': 1, 'color': 0})

    Bloc_Cuve = doc.blocks.new(name="Bloc Cuve")
    #Bloc_Cuve.add_circle(center=(0,0), radius=1,dxfattribs={'color': 6})
    Bloc_Cuve.add_lwpolyline([(0,0),(5,0)])
    Bloc_Cuve.add_ellipse((30, 40), major_axis=(15,0), ratio=0.5)
    Bloc_Cuve.add_ellipse((30, 0), major_axis=(15,0), ratio=0.5,start_param=math.pi, end_param=0)
    Bloc_Cuve.add_lwpolyline([(15,0),(15,40)])
    Bloc_Cuve.add_lwpolyline([(45,0),(45,40)])
    Bloc_Cuve.add_lwpolyline([(10,0),(15,0)])
    Bloc_Cuve.add_lwpolyline([(10,35),(15,35)])
    Bloc_Cuve.add_lwpolyline([(45,0),(50,0)])
    Bloc_Cuve.add_lwpolyline([(45,35),(50,35)])
    Bloc_Cuve.add_attdef('Nom', (16, 17), dxfattribs={'height': 1.5, 'color': 0})
    Bloc_Cuve.add_attdef('Mod', (16, 14.5), dxfattribs={'height': 1.5, 'color': 0})
    Bloc_Cuve.add_attdef('Racc', (16, 13), dxfattribs={'height': 1, 'color': 0})
    Bloc_Cuve.add_attdef('Dim', (16, 11), dxfattribs={'height': 1, 'color': 0})
    Bloc_Cuve.add_attdef('Autre', (16, 9), dxfattribs={'height': 1, 'color': 0})
    Bloc_Cuve.add_blockref(name="Bloc Vanne",insert=(5,0))
    Bloc_Cuve.add_blockref(name="Bloc Vanne",insert=(50,35))
    Bloc_Cuve.add_lwpolyline([(55,35),(60,35)])
    #Bloc_Cuve.add_circle(center=(60,35), radius=2,dxfattribs={'color': 6})

    Bloc_BP_C = doc.blocks.new(name="By-Pass Cuve")
    Bloc_BP_C.add_lwpolyline([(2.5,0),(2.5,55),(27.5,55)])
    Bloc_BP_C.add_blockref(name="Bloc Vanne NF",insert=(27.5,55))
    Bloc_BP_C.add_lwpolyline([(32.5,55),(57.5,55),(57.5,35)])

    Bloc_Fil = doc.blocks.new(name="Bloc Filtre")
    #Bloc_Fil.add_circle(center=(0,0), radius=1,dxfattribs={'color': 6})
    Bloc_Fil.add_lwpolyline([(0,0),(5,0)])
    Bloc_Fil.add_lwpolyline([(5,-5),(5,5),(15,5),(15,-5),(5,-5)])
    Bloc_Fil.add_lwpolyline([(12.5,5),(15,0),(12.5,-5)])
    Bloc_Fil.add_lwpolyline([(15,0),(20,0)])
    #Bloc_Fil.add_circle(center=(20,0), radius=1,dxfattribs={'color': 6})


    Bloc_Sec = doc.blocks.new(name="Bloc Sécheur")
    #Bloc_Sec.add_circle(center=(0,0), radius=1,dxfattribs={'color': 6})
    Bloc_Sec.add_lwpolyline([(0,0),(5,0),(5,-5)])
    Bloc_Sec.add_lwpolyline([(0,-5),(25,-5),(25,-30),(0,-30),(0,-5)])
    Bloc_Sec.add_lwpolyline([(20,-5),(20,0),(25,0)])
    #Bloc_Sec.add_circle(center=(25,0), radius=1,dxfattribs={'color': 6})
