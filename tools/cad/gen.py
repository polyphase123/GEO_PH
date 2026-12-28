"""Writes the Partdown files of the GEO PH machines. Sizes in mm, Z up, open side toward -Y."""
import os,re,sys,math
P=os.environ.get('CAD_PROJECT','project/')
def mm(s): # give every bare number inside the body a unit, except where marked with a tilde (counts, ratios, unit vectors)
    s=re.sub(r'(?<![\w"#.~\[])(-?\d+(?:\.\d+)?)(?=\s*[\],)\n]|\s*$)(?!\s*(?:mm|deg))',lambda m:m[1] if float(m[1])==0 else m[1]+' mm',s,flags=re.M)
    s=re.sub(r'\[(-?\d+(?:\.\d+)?)(?=,|\])',lambda m:'['+(m[1] if float(m[1])==0 else m[1]+' mm'),s)
    return s.replace('~','')
MAT={'cast':('Cast steel',7850),'steel':('Carbon steel',7850),'cop':('Copper winding',7000),'por':('Porcelain',2400),'rub':('Rubber',1150),'glass':('Glass',2500),'lag':('Aluminium cladding over insulation',300),'core':('Electrical steel',7650),'brz':('Bronze',8800),'plas':('Plastic',1100)}
FR='  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
PARTS={}
def part(n,title,mat,color,body,made='bought'):
    m,d=MAT[mat]; PARTS[n]=(mat,color)
    open(P+n+'.part.txt','w').write(f'partdown 3\npart "{title}" {{\n  material "{m}" (density: {d} kg/m3)\n  color "{color}"\n  made by {made}\n'.replace('made by bought','bought')+mm(body.strip('\n'))+'\n'+FR+'}\n')
def cutpart(n,src,title,sector):
    """the same part with a piece taken out, so that the inside shows"""
    mat,color=PARTS[src]; m,d=MAT[mat]
    open(P+n+'.part.txt','w').write(f'partdown 3\npart "{title}" {{\n  material "{m}" (density: {d} kg/m3)\n  color "{color}"\n  made by machine\n  // The whole part comes from its own file, so both stay the same\n  whole = import("{src}.part")\n  // The piece taken out for the inside view\n'+mm(sector.strip('\n'))+'\n'+FR+'}\n'); PARTS[n]=(mat,color)
def asm(n,title,parts,extra=''):
    L=[f'  use {p} = part("{p}.part")' for p in parts]; a=parts[0]
    J=[f'  joint {p}_place = fixed({a}.base, {p}.base, same_way: true)' for p in parts[1:]]
    open(P+n+'.asm.txt','w').write('partdown 3\nassembly "%s" {\n'%title+'\n'.join(L+J)+extra+'\n}\n')
def ring(cx,cz,r,n,start=0): return '['+', '.join(f'[{cx+r*math.cos(start+k*2*math.pi/n):.1f}, {cz+r*math.sin(start+k*2*math.pi/n):.1f}]' for k in range(n))+']'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'machines.py')).read())

# one floor with every machine, so that all can be looked at in one place
M=[('turbine',0,0,2300),('turbine_cut',0,9000,2300),('generator',14000,0,1300),('generator_cut',14000,9000,1900),('generator_rotor',14000,15500,1300),('separator',-9000,0,0),('separator_cut',-9000,5000,0),('trafo',24000,0,0),('trafo_cut',24000,9000,0),('pump',-14000,0,0),('pump_cut',-14000,5000,0),('valve',-18000,0,800),('valve_cut',-18000,5000,800),('motor',-22000,0,0),('motor_cut',-22000,5000,0),('wellhead',-26000,0,900),('bearing',-26000,5000,1100),('bearing_cut',-26000,9000,1100),('trafo_bush',24000,15500,-3000),('truck',6000,-8000,0),('wheel',10500,-8000,390)]
A=re.findall(r"asm\('(\w+)','[^']*',\['(\w+)'",open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'machines.py')).read()); F=dict(A)
L=[f'  use {n} = assembly("{n}.asm")' for n,*_ in M]+[f'  frame at_{n} = place(origin: [{x} mm, {y} mm, {z} mm], z: [0, 0, 1], x: [1, 0, 0])\n  joint {n}_place = fixed(at_{n}, {n}.{F[n]}.base, same_way: true)' for n,x,y,z in M]
L+=['  // One blade as an example. The rotor carries 552 of them in twelve rows','  use blade = part("turbine_blade.part")','  frame at_blade = place(origin: [3000 mm, 15500 mm, 100 mm], z: [0, 0, 1], x: [1, 0, 0])','  joint blade_place = fixed(at_blade, blade.base, same_way: true)']
open(P+'main.asm.txt','w').write('partdown 3\nassembly "Geothermal plant machines" {\n'+'\n'.join(L).replace('[0 mm','[0').replace(', 0 mm',', 0')+'\n}\n')
json.dump({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-28T00:20:00Z"},"title":"Geothermal plant machines","units":"engineering","couldInjure":True,"risks":[],"suggest":[{"title":"Try it","about":"Open and close the gate valve"},{"title":"Build it","about":"What each machine is made of"}]},open(P+'design.json','w'))
