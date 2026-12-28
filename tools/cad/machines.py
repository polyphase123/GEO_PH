import json
CAST,DK,RED,ST='#8a9a9c','#3a4246','#b03a2c','#a9b3b6'
# ------------------------------------------------ gate valve, 1.38 m face to face
part('valve_body','Gate valve body','cast',CAST,'''
  // Barrel with a flange at each end
  sketch profile on xz { half = polygon([[-690, 0], [-690, 750], [-560, 750], [-560, 470], [-330, 430], [-220, 540], [220, 540], [330, 430], [560, 470], [560, 750], [690, 750], [690, 0]]) }
  barrel = revolve(profile, axis: x)
  // Neck that houses the raised gate
  sketch neck_plan on xy { oval = rect(500, 960, corner: 200) }
  neck = extrude(neck_plan, 720)
  sketch top_plan on xy(690) { oval = rect(680, 1140, corner: 250) }
  top_flange = extrude(top_plan, 120)
  // Room for the gate, then the bore
  sketch gate_room on xy(810) { room = rect(190, 760, corner: 90) }
  gate_space = cut(gate_room, depth: 1180)
  sketch bore_plan on yz { bore = circle(d: 640) }
  bore = cut(bore_plan)
''','cast then machine')
part('valve_bonnet','Bonnet and yoke','cast',CAST,'''
  sketch plate_plan on xy(815) { oval = rect(680, 1140, corner: 250) }
  plate = extrude(plate_plan, 110)
  sketch box_plan on xy(900) { box = circle(d: 420) }
  packing_box = extrude(box_plan, 260)
  // Two arms carry the stem nut
  sketch yoke_view on yz { arch = polygon([[-300, 900], [-190, 900], [-160, 1420], [160, 1420], [190, 900], [300, 900], [250, 1540], [-250, 1540]]) }
  yoke = extrude(yoke_view, 150, both: true)
  sketch stem_plan on xy { stem = circle(d: 120) }
  stem_hole = cut(stem_plan)
''','cast then machine')
part('valve_wheel','Handwheel','cast',RED,'''
  sketch rim_section on xz { rim = ngon(~8, across: 80, center: [510, 1640]) }
  rim = revolve(rim_section, axis: y)
  sketch hub_plan on xy(1560) { hub = circle(d: 230) }
  hub = extrude(hub_plan, 160)
  sketch spoke_plan on xy(1612) { spokes = spin(slot(from: [60, 0], to: [500, 0], width: 66), count: ~5) }
  spokes = extrude(spoke_plan, 50)
''','cast')
part('valve_stem','Stem and gate','steel',ST,'''
  sketch stem_plan on xy(330) { stem = circle(d: 110) }
  stem = extrude(stem_plan, 1500)
  // Gate shown half open
  sketch gate_view on yz { gate = slot(from: [0, 120], to: [0, 330], width: 690) }
  gate = extrude(gate_view, 130, both: true)
''','machine')
def nuts(planes,af,h):
    """hex nuts standing on flange faces. planes: (name, plane, points)"""
    return '\n'.join(f"  sketch {n}_plan on {pl} {{ studs = repeat(ngon(~6, across: {af}), at: {pts}) }}\n  {n} = extrude({n}_plan, {h})" for n,pl,pts in planes)
R12=ring(0,0,625,12,math.pi/12); BN='[[-270, 170], [-270, -170], [270, 170], [270, -170], [-190, 460], [190, 460], [-190, -460], [190, -460]]'
BOLTS=nuts([('left_out','yz(-760)',R12),('left_in','yz(-560)',R12),('right_in','yz(490)',R12),('right_out','yz(690)',R12)],84,70)+'\n'+nuts([('cover_top','xy(925)',BN),('cover_low','xy(620)',BN)],72,70)
part('valve_bolts','Flange nuts','steel',DK,BOLTS)
HALF='  sketch front_half on xz {{ all = rect({w}, {h}, center: [0, {z}]) }}\n  opening = cut(front_half, depth: {d})'
FRONT=lambda w,h,z,d,y=0:f'  sketch front on xz({y}) {{ all = rect({w}, {h}, center: [0, {z}]) }}\n  opening = extrude_cut'
def quarter(x0,x1,z0,z1,y1=0,depth=4000):
    # removes everything in front of the plane y = y1 inside the window
    return f'''  sketch window on xz({-y1+depth}) {{ all = rect({x1-x0}, {z1-z0}, center: [{(x0+x1)/2:g}, {(z0+z1)/2:g}]) }}
  opening = cut(window, depth: {depth})'''
cutpart('valve_bolts_cut','valve_bolts','Flange nuts, front ones off',quarter(-900,900,-900,640,0))
cutpart('valve_body_cut','valve_body','Gate valve body, cut open',quarter(-900,900,-900,900))
asm('valve','Gate valve',['valve_body','valve_bonnet','valve_wheel','valve_stem','valve_bolts'])
asm('valve_cut','Gate valve, cut open',['valve_body_cut','valve_bonnet','valve_wheel','valve_stem','valve_bolts_cut'])

# ------------------------------------------------ electric motor, 2 m long, axis 500 up
BL,FIN='#2f6f8f','#2b6583'
part('motor_frame','Ribbed motor frame','cast',BL,"""
  // Cooling ribs all round, rolled into one outline
  sketch ribs_plan on yz(-720) { drum = circle(d: 860, center: [0, 500])
    ribs = move(spin(rect(24, 90, center: [0, 455]), count: ~28), by: [0, 500])
    outline = drum + ribs }
  ribs = extrude(ribs_plan, 1420)
  sketch bore_plan on yz { bore = circle(d: 800, center: [0, 500]) }
  bore = cut(bore_plan)
  // Feet
  sketch feet_plan on xy { feet = rect(1080, 130, center: [0, 360]) + rect(1080, 130, center: [0, -360]) }
  feet = extrude(feet_plan, 50)
  sketch leg_plan on xy { legs = rect(90, 60, center: [-420, 350]) + rect(90, 60, center: [420, 350]) + rect(90, 60, center: [-420, -350]) + rect(90, 60, center: [420, -350]) }
  legs = extrude(leg_plan, 260)
""",'cast then machine')
part('motor_ends','End shields and fan cover','cast',DK,"""
  sketch drive_side on xz { half = polygon([[700, 95], [700, 490], [780, 490], [830, 330], [900, 300], [960, 150], [960, 95]]) }
  drive_end = revolve(drive_side, axis: x, at: 500)
  sketch fan_side on xz { half = polygon([[-720, 95], [-720, 500], [-960, 480], [-1010, 420], [-1010, 95]]) }
  fan_cover = revolve(fan_side, axis: x, at: 500)
""".replace('polygon([[700, 95], [700, 490], [780, 490], [830, 330], [900, 300], [960, 150], [960, 95]])','polygon([[700, 595], [700, 990], [780, 990], [830, 830], [900, 800], [960, 650], [960, 595]])').replace('polygon([[-720, 95], [-720, 500], [-960, 480], [-1010, 420], [-1010, 95]])','polygon([[-720, 595], [-720, 1000], [-960, 980], [-1010, 920], [-1010, 595]])'),'cast')
part('motor_shaft','Shaft and rotor','steel',ST,"""
  sketch shaft_plan on yz(-1000) { shaft = circle(d: 180, center: [0, 500]) }
  shaft = extrude(shaft_plan, 2160)
  sketch core_plan on yz(-480) { core = circle(d: 540, center: [0, 500]) }
  core = extrude(core_plan, 960)
""",'machine')
part('motor_box','Terminal box','steel',BL,"""
  sketch box_plan on xy(930) { box = rect(420, 380, center: [120, 0], corner: 40) }
  box = extrude(box_plan, 230)
  sketch lid_plan on xy(1160) { lid = rect(460, 420, center: [120, 0], corner: 50) }
  lid = extrude(lid_plan, 36)
  sketch eye_plan on xz { eye = circle(d: 150, center: [-430, 1010]) - circle(d: 80, center: [-430, 1010]) }
  eye = extrude(eye_plan, 36, both: true)
""")
part('motor_coil','Stator winding','cop','#b8703a',"""
  sketch coil_plan on yz(-640) { coil = circle(d: 760, center: [0, 500]) - circle(d: 580, center: [0, 500]) }
  coil = extrude(coil_plan, 1280)
""")
part('motor_core','Stator core','core','#4a5054',"""
  sketch core_plan on yz(-480) { core = circle(d: 798, center: [0, 500]) - circle(d: 762, center: [0, 500]) }
  core = extrude(core_plan, 960)
""")
MQ=quarter(-655,1100,520,1400)
cutpart('motor_frame_cut','motor_frame','Ribbed motor frame, cut open',quarter(-655,640,520,1400)); cutpart('motor_coil_cut','motor_coil','Stator winding, cut open',quarter(-560,560,500,1400)); cutpart('motor_core_cut','motor_core','Stator core, cut open',quarter(-560,560,500,1400))
asm('motor','Electric motor',['motor_frame','motor_ends','motor_shaft','motor_box']); asm('motor_cut','Electric motor, cut open',['motor_frame_cut','motor_ends','motor_shaft','motor_box','motor_coil_cut','motor_core_cut'])

# ------------------------------------------------ vertical cooling water pump, 4.1 m high
part('pump_head','Pump barrel and discharge head','cast','#2f6f8f',"""
  sketch side on xz { half = polygon([[0, 0], [760, 0], [760, 70], [620, 70], [560, 200], [560, 1500], [700, 1540], [700, 1640], [500, 1700], [440, 2380], [620, 2420], [620, 2500], [0, 2500]]) }
  barrel = revolve(side, axis: y)
  // Discharge toward the condenser
  sketch outlet_plan on xz { outlet = circle(d: 640, center: [0, 1040]) }
  outlet = extrude(outlet_plan, 960, down: true)
  sketch outlet_flange_plan on xz(-880) { rim = circle(d: 900, center: [0, 1040]) }
  outlet_flange = extrude(outlet_flange_plan, 90, down: true)
  sketch room on xz { half = rect(480, 1440, center: [240, 800]) }
  chamber = cut(room, axis: y)
  sketch outlet_bore on xz { bore = circle(d: 520, center: [0, 1040]) }
  outlet_way = cut(outlet_bore, depth: 1200)
  // Windows to reach the shaft coupling
  sketch window_plan on xz { window = rect(420, 480, center: [0, 2050], corner: 80) }
  windows = cut(window_plan)
  sketch shaft_way on xy { hole = circle(d: 300) }
  shaft_hole = cut(shaft_way)
""".replace('outlet_way = cut(outlet_bore, depth: 1200)','outlet_way = cut(outlet_bore, depth: 1200)'),'cast then machine')
part('pump_wheel','Shaft and impellers','brz','#b08a45',"""
  sketch side on xz { half = polygon([[0, 60], [75, 60], [75, 330], [420, 330], [440, 370], [180, 470], [120, 640], [75, 640], [75, 900], [420, 900], [440, 940], [180, 1040], [120, 1210], [75, 1210], [75, 2050], [0, 2050]]) }
  wheels = revolve(side, axis: y)
  sketch low_plan on xy(360) { vanes = spin(slot(from: [130, 0], to: [400, 90], width: 26), count: ~7) }
  low_vanes = extrude(low_plan, 150)
  sketch high_plan on xy(930) { vanes = spin(slot(from: [130, 0], to: [400, 90], width: 26), count: ~7) }
  high_vanes = extrude(high_plan, 150)
""",'cast then machine')
part('pump_motor','Pump motor','cast','#35566a',"""
  sketch ribs_plan on xy(2620) { drum = circle(d: 880)
    ribs = spin(rect(26, 90, center: [0, 470]), count: ~30)
    outline = drum + ribs }
  ribs = extrude(ribs_plan, 1180)
  sketch foot_plan on xy(2500) { foot = circle(d: 1240) }
  foot = extrude(foot_plan, 90)
  sketch neck_plan on xy(2500) { neck = circle(d: 1000) }
  neck = extrude(neck_plan, 190)
  sketch cap_side on xz { half = polygon([[0, 3800], [530, 3800], [530, 3980], [430, 4090], [0, 4090]]) }
  cap = revolve(cap_side, axis: y)
  sketch box_plan on yz { box = rect(420, 380, center: [0, 3150], corner: 40) }
  box = extrude(box_plan, 700)
  sketch room on xz { half = rect(400, 1120, center: [200, 3210]) }
  inside = cut(room, axis: y)
""",'cast')
part('pump_coil','Motor winding','cop','#b8703a',"""
  sketch coil_plan on xy(2720) { coil = circle(d: 780) - circle(d: 580) }
  coil = extrude(coil_plan, 960)
""")
part('pump_rotor','Motor rotor','steel',ST,"""
  sketch side on xz { half = polygon([[0, 2050], [90, 2050], [90, 2780], [270, 2780], [270, 3640], [90, 3640], [90, 3760], [0, 3760]]) }
  rotor = revolve(side, axis: y)
""")
part('pump_nuts','Foundation and flange nuts','steel',DK,nuts([('foot','xy(70)',ring(0,0,690,12)),('joint_top','xy(1640)',ring(0,0,650,16)),('motor_foot','xy(2590)',ring(0,0,565,12))],64,60))
PQ=lambda z0,z1:quarter(0,1000,z0,z1)
cutpart('pump_head_cut','pump_head','Pump barrel, cut open',quarter(-900,900,75,1500)); cutpart('pump_motor_cut','pump_motor','Pump motor, cut open',quarter(-900,900,2700,3790)); cutpart('pump_coil_cut','pump_coil','Motor winding, cut open',quarter(-900,900,2600,3790))
asm('pump','Vertical cooling water pump',['pump_head','pump_wheel','pump_motor','pump_rotor','pump_nuts']); asm('pump_cut','Vertical cooling water pump, cut open',['pump_head_cut','pump_wheel','pump_motor_cut','pump_coil_cut','pump_rotor','pump_nuts'])

# ------------------------------------------------ geothermal turbine, double flow. Shaft centre at the origin
TG='#6f8f86'
out=[[-3750,600],[-3750,1000],[-3600,1950],[-3420,2100],[-2620,2100],[-2050,1880],[-1150,1640],[-560,1600],[560,1600],[1150,1640],[2050,1880],[2620,2100],[3420,2100],[3600,1950],[3750,1000],[3750,600]]
inn=[[3630,600],[3630,980],[3490,1870],[3380,1990],[2660,1990],[2080,1765],[1170,1530],[540,1490],[-540,1490],[-1170,1530],[-2080,1765],[-2660,1990],[-3380,1990],[-3490,1870],[-3630,980],[-3630,600]]
def shell(up):
    e='above' if not up else 'below'; z0=0 if up else -240
    pts=', '.join(f'[{x}, {s*2230}]' for s in (1,-1) for x in (-3300,-2700,-2100,-1500,-900,-300,300,900,1500,2100,2700,3300))
    b=f"""
  sketch profile on xz {{ wall = polygon({json.dumps(out+inn)}) }}
  shell_wall = revolve(profile, axis: x)
  // Stiffening rings
  sketch ring_plan on xz {{ rings = rect(90, 330, center: [-3000, 2090]) + rect(90, 330, center: [3000, 2090]) + rect(90, 260, center: [-820, 1700]) + rect(90, 260, center: [820, 1700]) + rect(90, 260, center: [-2300, 1980]) + rect(90, 260, center: [2300, 1980]) }}
  stiffeners = revolve(ring_plan, axis: x)
  // Only this half stays
  half = cut({e}: xy)
  // Joint flange on both sides, bolted along its length
  sketch flange_plan on xy({z0}) {{ outline = rect(7700, 4660, corner: 120) - polygon({json.dumps([[x,r-20] for x,r in out[1:-1]]+[[x,-(r-20)] for x,r in reversed(out[1:-1])])}) }}
  joint_flange = extrude(flange_plan, 240)
"""
    if up: b+="""
  // Lifting eyes and the safety disc cover
  sketch eye_plan on xz { eyes = rect(260, 420, center: [-1900, 1980], corner: 120) + rect(260, 420, center: [1900, 1980], corner: 120) - circle(d: 110, center: [-1900, 2090]) - circle(d: 110, center: [1900, 2090]) }
  eyes = extrude(eye_plan, 90, both: true)
  sketch disc_plan on xy(1900) { covers = circle(d: 900, center: [-3010, 0]) + circle(d: 900, center: [3010, 0]) }
  disc_covers = extrude(disc_plan, 330)
"""
    else: b+="""
  // Steam inlets on the front side
  sketch inlet_plan on xz(1400) { inlets = circle(d: 760, center: [-900, -900]) + circle(d: 760, center: [900, -900]) }
  inlets = extrude(inlet_plan, 1300)
  sketch inlet_rim_plan on xz(2600) { rims = circle(d: 1060, center: [-900, -900]) + circle(d: 1060, center: [900, -900]) }
  inlet_rims = extrude(inlet_rim_plan, 120)
""" if 0 else ''
    return b,pts
for up,n,t in ((1,'turbine_top','Turbine casing, upper half'),(0,'turbine_low','Turbine casing, lower half')):
    b,pts=shell(up); part(n,t,'cast',TG,b,'cast then machine')
part('turbine_nuts','Casing joint nuts','steel',DK,nuts([('joint','xy(240)',f'[{pts}]')],130,150))
rot=[[-5000,0],[-5000,330],[-4900,360]]
rot=[[-5000,0],[-5000,340],[-5000,340]][:2]+[[-3500,340],[-3500,440],[-3350,440]]
for k in range(5,-1,-1): c=-(550+420*k); rot+=[[c-110,520],[c-110,780],[c+110,780],[c+110,520]]
for k in range(6): c=550+420*k; rot+=[[c-110,520],[c-110,780],[c+110,780],[c+110,520]]
rot+=[[3350,440],[3500,440],[3500,340],[5350,340],[5350,680],[5540,680],[5540,0]]
part('turbine_rotor','Turbine rotor','steel','#b9c0c2',f"""
  // One forging: shaft, twelve discs and the coupling
  sketch side on xz {{ half = polygon({json.dumps(rot)}) }}
  rotor = revolve(side, axis: x)
""",'forge then turn')
part('turbine_blade','Turbine blade','steel','#cfd5d6',"""
  // One row uses 46 of these. The aerofoil twists toward its tip
  sketch root on xy { foil = polygon([[-100, -42], [-60, 26], [0, 46], [70, 6], [110, -52], [10, -4]]) }
  sketch middle on xy(500) { foil = polygon([[-88, -58], [-56, 6], [0, 30], [62, 14], [104, -20], [8, -14]]) }
  sketch tip on xy(1000) { foil = polygon([[-70, -70], [-48, -24], [-6, 8], [48, 26], [92, 28], [6, -14]]) }
  low = loft([root, middle])
  high = loft([middle, tip])
""",'forge then machine')
BLD='\n'.join(f"  use row{k} = part(\"turbine_blade.part\", copies: 46)\n  frame seats{k} = spin(place(origin: [{x} mm, 0, 780 mm], z: [0, 0, 1], x: [1, 0, 0]), count: 46, about: x)\n  joint row{k}_place = fixed(seats{k}, row{k}.base, same_way: true)" for k,x in enumerate([-550,550]))
asm('turbine','Geothermal steam turbine',['turbine_low','turbine_top','turbine_nuts','turbine_rotor'])
asm('turbine_cut','Geothermal steam turbine, upper casing off',['turbine_low','turbine_rotor'])

# ------------------------------------------------ bearing pedestal, shaft centre at the origin, foot 1100 down
part('bearing_low','Bearing pedestal','cast','#2f6f8f',"""
  sketch side on yz(-560) { block = polygon([[-1000, -1100], [1000, -1100], [1000, -960], [880, -900], [880, 0], [-880, 0], [-880, -900], [-1000, -960]]) }
  block = extrude(side, 1120)
  sketch bore_plan on yz { bore = circle(d: 1000) }
  bore = cut(bore_plan)
  sketch drain on yz(560) { rim = circle(d: 260, center: [600, -620]) }
  oil_flange = extrude(drain, 60)
""",'cast then machine')
part('bearing_cap','Bearing cap','cast','#2f6f8f',"""
  sketch side on yz(-560) { dome = path([-880, 0], line([-880, 110]), line([-700, 110]), arc([700, 110], through: [0, 780]), line([880, 110]), line([880, 0])) }
  dome = extrude(side, 1120)
  sketch bore_plan on yz { bore = circle(d: 1000) }
  bore = cut(bore_plan)
  sketch vent_plan on xy(700) { vent = circle(d: 200) }
  vent = extrude(vent_plan, 260)
""",'cast then machine')
part('bearing_shell','White metal shell','brz','#b08a45',"""
  sketch ring_plan on yz(-460) { ring = circle(d: 1000) - circle(d: 700) }
  ring = extrude(ring_plan, 920)
  half = cut(above: xy)
""")
asm('bearing','Journal bearing',['bearing_low','bearing_cap']); asm('bearing_cut','Journal bearing, cap off',['bearing_low','bearing_shell'])

# ------------------------------------------------ generator, shaft centre at the origin
GN='#3f6f8a'
part('gen_frame','Generator frame','steel',GN,"""
  // Frame, wider at the foot rails
  sketch side on yz(-3250) { frame = circle(d: 3900) + rect(3700, 1100, center: [0, -650]) }
  frame = extrude(side, 6500)
  sketch ring_side on yz(-3300) { ring = circle(d: 4060) }
  first_ring = extrude(ring_side, 120)
  sketch ring_side_2 on yz(3180) { ring = circle(d: 4060) }
  last_ring = extrude(ring_side_2, 120)
  sketch ribs_side on yz(-1700) { ring = circle(d: 4000) }
  rib_a = extrude(ribs_side, 80)
  sketch ribs_side_2 on yz(1620) { ring = circle(d: 4000) }
  rib_b = extrude(ribs_side_2, 80)
  sketch bore_plan on yz { bore = circle(d: 3740) }
  bore = cut(bore_plan)
  flat_foot = cut(below: xy(-1200))
""",'weld then machine')
part('gen_ends','Generator end shields','steel','#35566a',"""
  sketch side on xz { left = polygon([[-3300, 480], [-3300, 1950], [-3420, 1950], [-3560, 1300], [-3800, 1100], [-3800, 480]])
    right = polygon([[3300, 480], [3300, 1950], [3420, 1950], [3560, 1300], [3800, 1100], [3800, 480]]) }
  shields = revolve(side, axis: x)
  flat_foot = cut(below: xy(-1200))
""",'weld then machine')
part('gen_cooler','Air coolers on top','steel',GN,"""
  sketch box_plan on xy(1500) { boxes = rect(1900, 2300, center: [-1500, 0], corner: 60) + rect(1900, 2300, center: [1500, 0], corner: 60) }
  boxes = extrude(box_plan, 950)
  sketch lid_plan on xy(2450) { lids = rect(2040, 2440, center: [-1500, 0], corner: 60) + rect(2040, 2440, center: [1500, 0], corner: 60) }
  lids = extrude(lid_plan, 70)
  // Water boxes and pipes of the coolers
  sketch front_plan on xz(1150) { boxes = rect(1500, 640, center: [-1500, 2050], corner: 40) + rect(1500, 640, center: [1500, 2050], corner: 40) }
  water_boxes = extrude(front_plan, 180)
  sketch pipe_plan on xz(1300) { pipes = repeat(circle(d: 260), at: [[-1950, 2050], [-1050, 2050], [1050, 2050], [1950, 2050]]) }
  pipes = extrude(pipe_plan, 260)
  sketch rim_plan on xz(1540) { rims = repeat(circle(d: 420), at: [[-1950, 2050], [-1050, 2050], [1050, 2050], [1950, 2050]]) }
  rims = extrude(rim_plan, 60)
  sketch round_plan on yz { round = circle(d: 3890) }
  saddle = cut(round_plan)
""",'weld')
b16=ring(0,0,1880,24); part('gen_nuts','End shield nuts','steel',DK,nuts([('right','yz(3420)',b16),('left','yz(-3500)',b16)],110,80)+'\n  flat_foot = cut(below: xy(-1100))')
sl=lambda n,r,w,h:f'spin(rect({w}, {h}, center: [0, {r}]), count: ~{n})'
part('gen_core','Stator core','core','#52595d',f"""
  // Stacked steel plates with 36 slots
  sketch plate on yz(-2500) {{ plate = circle(d: 3700) - circle(d: 2720) - {sl(36,1470,120,300)} }}
  core = extrude(plate, 5000)
  // Air ducts between the packets
  sketch duct_side on xz {{ ducts = repeat(rect(70, 200, center: [0, 1860]), at: [[-2000, 0], [-1500, 0], [-1000, 0], [-500, 0], [0, 0], [500, 0], [1000, 0], [1500, 0], [2000, 0]]) }}
  ducts = cut(duct_side, axis: x)
""")
part('gen_coil','Stator winding','cop','#b8703a',f"""
  sketch bars_plan on yz(-3000) {{ bars = {sl(36,1470,104,270)} }}
  bars = extrude(bars_plan, 6000)
  // End rings that tie the bars
  sketch ring_side on xz {{ rings = rect(110, 110, center: [-2780, 1640]) + rect(110, 110, center: [2780, 1640]) + rect(260, 230, center: [-3040, 1480]) + rect(260, 230, center: [3040, 1480]) }}
  rings = revolve(ring_side, axis: x)
""")
part('gen_rotor','Generator rotor','steel','#a9b3b6',f"""
  sketch side on xz {{ half = polygon([[-5000, 0], [-5000, 680], [-4810, 680], [-4810, 340], [-3300, 340], [-3300, 700], [-2550, 700], [-2550, 1250], [2550, 1250], [2550, 700], [3300, 700], [3300, 340], [4700, 340], [4700, 0]]) }}
  rotor = revolve(side, axis: x)
  sketch slots_plan on yz(-2560) {{ slots = {sl(24,1220,90,240)} }}
  slots = cut(slots_plan, depth: 5120, down: true)
""".replace("cut(slots_plan, depth: 5120, down: true)","cut(slots_plan)"),'forge then machine')
part('gen_rings','Retaining rings and fan','cop','#a87848',"""
  sketch side on xz { rings = rect(560, 330, center: [-2850, 1090]) + rect(560, 330, center: [2850, 1090]) }
  rings = revolve(side, axis: x)
  sketch fan_plan on yz(3130) { fan = spin(rect(50, 620, center: [0, 930]), count: ~18) + circle(d: 1500) }
  fan = extrude(fan_plan, 120)
""")
GQ=lambda x:quarter(-x,x,-560,4000)
for n in ('gen_frame','gen_core','gen_coil','gen_nuts','gen_ends'): 
    t={'gen_frame':'Generator frame','gen_core':'Stator core','gen_coil':'Stator winding','gen_nuts':'End shield nuts','gen_ends':'Generator end shields'}[n]
    cutpart(n+'_cut',n,t+', cut open',f"""  sketch wedge on yz(-4200) {{ wedge = polygon([[0, 0], [-4000, -1300], [-4000, 4000], [900, 4000]]) }}
  opening = cut(wedge)""")
asm('generator','Generator',['gen_frame','gen_ends','gen_cooler','gen_nuts']); asm('generator_cut','Generator, cut open',['gen_frame_cut','gen_ends_cut','gen_core_cut','gen_coil_cut','gen_nuts_cut'])
asm('generator_rotor','Generator rotor',['gen_rotor','gen_rings'])

# ------------------------------------------------ cyclone separator, 11 m high, foot at the origin
LG='#c9cfcd'
part('sep_shell','Separator, clad','lag',LG,"""
  sketch side on xz { wall = path([0, 1550], line([350, 1560]), arc([1300, 2250], center: [350, 2510]), line([1300, 10150]), arc([400, 10800], center: [400, 9900]), line([0, 10800]))  }
  body = revolve(side, axis: y)
""".replace("path([0, 1550], line([350, 1560]), arc([1300, 2250], center: [350, 2510]), line([1300, 10150]), arc([400, 10800], center: [400, 9900]), line([0, 10800]))","polygon([[0, 1640], [420, 1680], [800, 1790], [1100, 1970], [1260, 2170], [1300, 2350], [1300, 10100], [1260, 10280], [1100, 10480], [800, 10660], [420, 10770], [0, 10810]])")+"""
  sketch hollow_side on xz { hollow = polygon([[0, 1760], [400, 1800], [750, 1900], [1020, 2060], [1160, 2230], [1190, 2370], [1190, 10080], [1160, 10220], [1020, 10390], [750, 10550], [400, 10650], [0, 10690]]) }
  hollow = cut(hollow_side, axis: y)
""",'form then weld')
part('sep_bands','Cladding bands','steel','#a9b3b6',"  sketch bands_side on xz { bands = "+' + '.join(f'rect(30, 70, center: [1312, {z}])' for z in (2500,3700,4700,6100,7100,8100,9100,9980))+" }\n  bands = revolve(bands_side, axis: y)",'form')
part('sep_skirt','Skirt and nozzles','steel','#6d777a',"""
  // Skirt with an access opening, on a bolted ring
  sketch skirt_side on xz { skirt = polygon([[1130, 500], [1520, 500], [1520, 560], [1190, 560], [1190, 2150], [1130, 2150]]) }
  skirt = revolve(skirt_side, axis: y)
  sketch door_plan on xz { door = rect(620, 900, center: [0, 1100], corner: 300) }
  door = cut(door_plan, depth: 2000)
  // Two-phase inlet, set off to one side so that the mixture spins
  sketch inlet_plan on yz(700) { pipe = circle(d: 700, center: [560, 5400]) }
  inlet = extrude(inlet_plan, 900)
  sketch inlet_rim_plan on yz(1560) { rim = circle(d: 1000, center: [560, 5400]) }
  inlet_rim = extrude(inlet_rim_plan, 90)
  // Steam outlet on top
  sketch top_plan on xy(10650) { pipe = circle(d: 740) }
  outlet = extrude(top_plan, 330)
  sketch top_rim_plan on xy(10900) { rim = circle(d: 1040) }
  outlet_rim = extrude(top_rim_plan, 90)
  // Manway with its cover, on the far side
  sketch manway_plan on xz(-1100) { neck = circle(d: 640, center: [-500, 3600]) }
  manway = extrude(manway_plan, 480, down: true)
  sketch cover_plan on xz(-1560) { cover = circle(d: 860, center: [-500, 3600]) }
  cover = extrude(cover_plan, 110, down: true)
  sketch bore_plan on xy(10600) { bore = circle(d: 640) }
  outlet_bore = cut(bore_plan, depth: 1200)
  // Clean the space inside the vessel
  sketch hollow_side on xz { hollow = polygon([[0, 1760], [750, 1900], [1020, 2060], [1190, 2370], [1190, 10080], [1020, 10390], [750, 10550], [0, 10690]]) }
  hollow = cut(hollow_side, axis: y)
""",'form then weld')
part('sep_nuts','Anchor and flange nuts','steel',DK,nuts([('anchors','xy(560)',ring(0,0,1410,16)),('top_nuts','xy(10990)',ring(0,0,450,12)),('inlet_nuts','yz(1650)',ring(560,5400,430,12))],70,60))
SW="""  sketch wedge on xy(1200) { wedge = polygon([[0, 0], [2000, -700], [2000, -2500], [-1000, -2500]]) }
  opening = extrude_none"""
SW="""  sketch wedge on xy(1200) { wedge = polygon([[0, 0], [2000, -700], [2000, -2500], [-1000, -2500]]) }
  opening = cut(wedge, depth: 10000, from: -9900)"""
SW="""  sketch wedge on xy(12000) { wedge = polygon([[0, 0], [2000, -500], [2000, -2500], [-1000, -2500]]) }
  opening = cut(wedge, depth: 10250)"""
cutpart('sep_shell_cut','sep_shell','Separator, cut open',SW); cutpart('sep_bands_cut','sep_bands','Cladding bands, cut open',SW)
asm('separator','Cyclone separator',['sep_shell','sep_bands','sep_skirt','sep_nuts']); asm('separator_cut','Cyclone separator, cut open',['sep_shell_cut','sep_bands_cut','sep_skirt','sep_nuts'])

# ------------------------------------------------ step-up transformer, 4 m tank
TR='#6a7c80'
part('trafo_tank','Transformer tank','steel',TR,"""
  sketch skid_plan on xy { skid = rect(4100, 2000) }
  skid = extrude(skid_plan, 180)
  sketch tank_plan on xy { tank = rect(3700, 1760, corner: 120) }
  tank = extrude(tank_plan, 3080)
  // Stiffeners round the tank
  sketch rib_plan on xy(180) { ribs = repeat(rect(90, 1960), at: [[-1500, 0], [-500, 0], [500, 0], [1500, 0]]) + rect(3860, 90, center: [0, -500]) + rect(3860, 90, center: [0, 500]) }
  ribs = extrude(rib_plan, 2780)
  sketch lid_plan on xy(3040) { lid = rect(3960, 2020, corner: 140) }
  lid = extrude(lid_plan, 90)
  sketch room_plan on xy(3000) { room = rect(3560, 1620, corner: 80) }
  room = cut(room_plan, depth: 2700)
""",'weld')
part('trafo_top','Oil reserve and top fittings','steel',TR,"""
  sketch drum_plan on yz(-1500) { drum = circle(d: 860, center: [-1300, 4300]) }
  drum = extrude(drum_plan, 3000)
  sketch drum_end_plan on yz(-1540) { rim = circle(d: 960, center: [-1300, 4300]) }
  drum_end = extrude(drum_end_plan, 60)
  sketch drum_end_plan_2 on yz(1480) { rim = circle(d: 960, center: [-1300, 4300]) }
  drum_end_2 = extrude(drum_end_plan_2, 60)
  // Brackets that hold it over the coolers
  sketch bracket_plan on yz(-1100) { arm = polygon([[-400, 3130], [-250, 3130], [-1000, 4100], [-1500, 4000], [-1500, 3880], [-1150, 3880]]) }
  bracket = extrude(bracket_plan, 90)
  sketch bracket_plan_2 on yz(1010) { arm = polygon([[-400, 3130], [-250, 3130], [-1000, 4100], [-1500, 4000], [-1500, 3880], [-1150, 3880]]) }
  bracket_2 = extrude(bracket_plan_2, 90)
  relay_pipe = tube(along: [[300, -1300, 4000], [300, -1300, 3650], [300, -600, 3400], [300, -600, 3100]], d: 130, bend: 150)
  // Control cabinet on the end
  sketch cabinet_plan on yz(1880) { cabinet = rect(900, 1300, center: [0, 1500], corner: 30) }
  cabinet = extrude(cabinet_plan, 380)
""",'weld')
def rad(ys): 
    pl=' + '.join(f'rect(56, 660, center: [{x+k*150}, {y}])' for y in ys for x in (-1650,350) for k in range(9))
    pipe=' + '.join(f'rect(1300, 170, center: [{x+600}, {y-s*400}])' for y in ys for s in ((1 if y>0 else -1),) for x in (-1650,350))
    hd=' + '.join(f'rect(1290, 120, center: [{x+600}, {y}])' for y in ys for x in (-1650,350))
    nk=' + '.join(f'rect(160, 420, center: [{x+600}, {y-(1 if y>0 else -1)*440}])' for y in ys for x in (-1650,350))
    return f"""
  // Flat cooling panels between two headers
  sketch panel_plan on xy(420) {{ panels = {pl} }}
  panels = extrude(panel_plan, 2350)
  sketch top_plan on xy(2640) {{ headers = {hd} + {nk} }}
  top_headers = extrude(top_plan, 160)
  sketch low_plan on xy(440) {{ headers = {hd} + {nk} }}
  low_headers = extrude(low_plan, 160)
"""
part('trafo_cooler_back','Rear cooling panels','steel','#5d6e72',rad([1420]),'form then weld'); part('trafo_cooler_front','Front cooling panels','steel','#5d6e72',rad([-1420]),'form then weld')
def shed(x,y,z0,z1,r,n):
    p=[[x,z0]]; h=(z1-z0)/n
    for k in range(n): p+=[[x+r*.62,z0+k*h],[x+r,z0+k*h+h*.25],[x+r*.62,z0+k*h+h*.62]]
    return p+[[x+r*.62,z1],[x,z1]]
part('trafo_bushing','High voltage bushing','por','#8f4e35',f"""
  // Ribbed porcelain, so that rain drips off
  sketch side on xz {{ half = polygon({json.dumps([[round(a),round(b)] for a,b in shed(0,0,3130,5130,190,10)])}) }}
  porcelain = revolve(side, axis: y)
""",'cast')
part('trafo_cap','Bushing cap','steel',ST,"""
  sketch side on xz { half = polygon([[0, 5130], [150, 5130], [150, 5230], [60, 5260], [60, 5440], [0, 5440]]) }
  cap = revolve(side, axis: y)
  sketch foot_side on xz { half = polygon([[190, 3130], [290, 3130], [290, 3190], [190, 3190]]) }
  foot = revolve(foot_side, axis: y)
""")
part('trafo_core','Iron core','core','#565d61',"""
  sketch front on xz { frame = rect(3300, 2300, center: [0, 1500]) - rect(980, 1440, center: [-800, 1500]) - rect(980, 1440, center: [800, 1500]) }
  core = extrude(front, 560, both: true)
""")
part('trafo_coil','Windings','cop','#b8703a',"""
  sketch low_plan on xy(840) { coils = repeat(circle(d: 1180) - circle(d: 760), at: [[-1240, 0], [0, 0], [1240, 0]]) }
  coils = extrude(low_plan, 1320)
  // Spacers between the discs of the winding
  sketch gap_plan on xy(1000) { rings = repeat(circle(d: 1300) - circle(d: 1080), at: [[-1240, 0], [0, 0], [1240, 0]]) }
  gap_a = cut(gap_plan, depth: 40)
""")
T1=quarter(-1780,1780,260,2960,-300)
cutpart('trafo_tank_cut','trafo_tank','Transformer tank, cut open',quarter(-1700,1700,260,2960,-400))
asm('trafo','Step-up transformer',['trafo_tank','trafo_top','trafo_cooler_back','trafo_cooler_front']); asm('trafo_cut','Step-up transformer, cut open',['trafo_tank_cut','trafo_top','trafo_cooler_back','trafo_core','trafo_coil'])
asm('trafo_bush','High voltage bushing',['trafo_bushing','trafo_cap'])

# ------------------------------------------------ wellhead: casing head, tee and cap round the valves
part('well_head','Casing head and tee','cast','#8d6a5c',"""
  // Casing head in the cellar, z = 0 is the pad
  sketch side on xz { half = polygon([[0, -900], [420, -900], [420, -640], [620, -640], [620, -520], [430, -480], [430, -330], [560, -300], [560, -100], [0, -100]]) }
  casing_head = revolve(side, axis: y)
  // Tee above the master valve
  sketch tee_side on xz { half = polygon([[0, 700], [560, 700], [560, 820], [360, 860], [340, 1500], [360, 1840], [500, 1880], [500, 1990], [0, 1990]]) }
  tee = revolve(tee_side, axis: y)
  sketch wing_plan on xz { wing = circle(d: 460, center: [0, 1500]) }
  wing = extrude(wing_plan, 700, down: true)
  sketch wing_rim_plan on xz(-640) { rim = circle(d: 760, center: [0, 1500]) }
  wing_rim = extrude(wing_rim_plan, 100, down: true)
  // Small side outlets for gauges and the casing valve
  sketch side_plan on yz { outlets = circle(d: 150, center: [0, -410]) }
  side_outlets = extrude(side_plan, 1500, both: true)
""",'cast then machine')
part('well_nuts','Wellhead nuts','steel',DK,nuts([('low','xy(-520)',ring(0,0,540,12)),('tee_foot','xy(820)',ring(0,0,480,12)),('top','xy(1810)',ring(0,0,440,12))],70,70))
part('well_cap','Top cap and gauge','steel','#b03a2c',"""
  sketch side on xz { half = polygon([[0, 2690], [380, 2690], [380, 2790], [200, 2830], [200, 2900], [40, 2920], [40, 3080], [0, 3080]]) }
  cap = revolve(side, axis: y)
  sketch dial_plan on xz(-60) { dial = circle(d: 260, center: [0, 3160]) }
  dial = extrude(dial_plan, 120)
""")
asm('wellhead','Wellhead spools',['well_head','well_nuts','well_cap'])

# ------------------------------------------------ service pickup, 5.3 m, nose toward +X, ground at 0
W='#e9ebe8'
part('truck_body','Pickup body','steel',W,"""
  // Lower body, with a rounded nose
  sketch side on xz { body = polygon([[-2620, 520], [-2620, 1120], [-2560, 1180], [900, 1180], [1000, 1190], [2380, 1060], [2560, 960], [2620, 760], [2600, 420], [-2500, 420]], corner: [40, 60, 30, 0, 200, 160, 120, 90, 60, 60]) }
  lower = extrude(side, 1840, both: true)
  // Cabin, narrower toward the roof
  sketch cab_plan on xy(1150) { cab = rect(2250, 1760, center: [120, 0], corner: 140) }
  sketch roof_plan on xy(1800) { cab = rect(1450, 1420, center: [-90, 0], corner: 160) }
  cab = loft([cab_plan, roof_plan])
  // Load bed
  sketch bed_plan on xy(1300) { bed = rect(1420, 1560, center: [-1810, 0], corner: 60) }
  bed = cut(bed_plan, depth: 620)
  // Wheel arches
  sketch arch_plan on xz { arches = circle(d: 960, center: [1620, 400]) + circle(d: 960, center: [-1560, 400]) }
  arches_right = cut(arch_plan, from: 700, depth: 400)
  arches_left = mirror(arches_right, across: xz)
""",'stamp then weld')
part('truck_glass','Windows','glass','#1d2a30',"""
  sketch cab_plan on xy(1240) { cab = rect(2168, 1734, center: [98, 0], corner: 130) }
  sketch roof_plan on xy(1725) { cab = rect(1562, 1484, center: [-58, 0], corner: 150) }
  band = loft([cab_plan, roof_plan])
""")
part('truck_pillars','Window pillars','steel',W,"""
  sketch side on xz { pillars = polygon([[60, 1200], [170, 1200], [40, 1760], [-70, 1760]]) }
  pillar = extrude(side, 1700, both: true)
""")
part('truck_trim','Bumpers, frame and steps','plas','#2c3134',"""
  sketch frame_plan on xy(340) { frame = rect(4700, 900) }
  frame = extrude(frame_plan, 160)
  sketch bumper_plan on xy(420) { front = rect(200, 1800, center: [2600, 0], corner: 80)
    rear = rect(180, 1760, center: [-2660, 0], corner: 60) }
  bumpers = extrude(bumper_plan, 230)
  sketch step_plan on xy(330) { steps = rect(1900, 160, center: [30, 930], corner: 60) + rect(1900, 160, center: [30, -930], corner: 60) }
  steps = extrude(step_plan, 70)
  sketch grille_plan on yz(2560) { grille = rect(900, 230, center: [0, 830], corner: 50) }
  grille = extrude(grille_plan, 70)
  // Ladder rack over the bed
  rack_a = tube(along: [[-1300, -820, 1150], [-1300, -820, 1900], [-1300, 820, 1900], [-1300, 820, 1150]], d: 60, bend: 90)
  rack_b = tube(along: [[-2350, -820, 1150], [-2350, -820, 1900], [-2350, 820, 1900], [-2350, 820, 1150]], d: 60, bend: 90)
""")
part('truck_lamps','Head lamps','glass','#f2efe0',"  sketch lamp_plan on yz(2520) { lamps = rect(330, 170, center: [700, 860], corner: 50) + rect(330, 170, center: [-700, 860], corner: 50) }\n  lamps = extrude(lamp_plan, 80)")
part('truck_tail','Tail lamps and stripe','plas','#c2402f',"  sketch lamp_plan on yz(-2640) { lamps = rect(120, 340, center: [840, 950], corner: 30) + rect(120, 340, center: [-840, 950], corner: 30) }\n  lamps = extrude(lamp_plan, 60)\n  sketch stripe_plan on xz { stripe = rect(2300, 70, center: [40, 1010]) }\n  stripe = extrude(stripe_plan, 1846, both: true)")
asm('truck','Service pickup',['truck_body','truck_glass','truck_pillars','truck_trim','truck_lamps','truck_tail'])
part('wheel_tyre','Tyre','rub','#1f2224',"  sketch side on xz { half = polygon([[-120, 230], [-125, 340], [-95, 390], [95, 390], [125, 340], [120, 230]]) }\n  tyre = revolve(side, axis: x)")
part('wheel_rim','Rim','cast',ST,"""
  sketch side on xz { half = polygon([[-110, 235], [110, 235], [110, 205], [40, 190], [50, 90], [80, 80], [80, 0], [-30, 0], [-30, 180], [-110, 205]]) }
  rim = revolve(side, axis: x)
  sketch hole_plan on yz { holes = spin(circle(d: 74, center: [0, 135]), count: ~6) }
  holes = cut(hole_plan)
""",'cast')
asm('wheel','Wheel',['wheel_tyre','wheel_rim'])
