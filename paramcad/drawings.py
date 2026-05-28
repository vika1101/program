from __future__ import annotations

from pathlib import Path
import math
from .canvas import DXFCanvas, SVGCanvas
from .sheets import frame, caption
from .dimensions import dim_horizontal, dim_vertical, diameter_leader, leader, center_mark
from .geometry import iso, slot_polygon, circle_points


def _params(defaults: dict, params: dict | None) -> dict:
    out = defaults.copy()
    if params:
        out.update(params)
    return out


def draw_bracket(canvas, params: dict | None = None) -> None:
    p = _params({'length':82,'width':50,'height':44,'base_thickness':12,'rear_wall':12,'hole_diameter':16,'hole_center_height':31,'slot_width':12,'slot_depth':25,'rib_thickness':8,'scale':'1:1','material':'Сталь 45'}, params)
    L,W,H,B,R = map(float, (p['length'],p['width'],p['height'],p['base_thickness'],p['rear_wall']))
    hole_d = float(p['hole_diameter']); hole_z = float(p['hole_center_height'])
    frame(canvas, 'Кронштейн опорний', 'КР-01.00.001', str(p['scale']), str(p['material']))
    caption(canvas, 'Параметричне креслення опорного кронштейна')

    # Side view
    ox, oy = 24, 92
    canvas.polyline([(ox,oy),(ox+L,oy),(ox+L,oy+H),(ox+L-R,oy+H),(ox+L-R,oy+H-14),(ox+20,oy+B),(ox,oy+B),(ox,oy)], True)
    canvas.line((ox+20,oy+B),(ox+L-R,oy+H-14),'CONTOUR')
    canvas.dashed_line((ox+L-R/2,oy+hole_z-hole_d/2),(ox+L-R/2,oy+hole_z+hole_d/2),3,2,'HIDDEN')
    canvas.text('Вигляд зліва', (ox+L/2, oy-10), 3, 'TEXT',0,'center')
    dim_horizontal(canvas, ox, ox+L, oy, oy-14, f'{int(L)}')
    dim_vertical(canvas, oy, oy+H, ox+L, ox+L+14, f'{int(H)}')
    dim_vertical(canvas, oy, oy+B, ox, ox-9, f'{int(B)}','left')

    # Front view
    fx, fy = 130, 92
    canvas.rectangle(fx, fy, W, H)
    canvas.line((fx,fy+B),(fx+W,fy+B),'CONTOUR')
    sw, sd = float(p['slot_width']), float(p['slot_depth'])
    canvas.rectangle(fx+7, fy+B, sw, sd)
    canvas.rectangle(fx+W-7-sw, fy+B, sw, sd)
    hc=(fx+W/2,fy+hole_z)
    canvas.circle(hc,hole_d/2)
    center_mark(canvas,hc,12)
    canvas.centerline((fx+W/2,fy-3),(fx+W/2,fy+H+3))
    canvas.centerline((fx-3,fy+hole_z),(fx+W+3,fy+hole_z))
    canvas.hatch_rect(fx,fy,W,B,3)
    canvas.hatch_rect(fx+W-R,fy,R,H,3)
    canvas.text('Вигляд спереду',(fx+W/2,fy-10),3,'TEXT',0,'center')
    dim_horizontal(canvas, fx, fx+W, fy, fy-14, f'{int(W)}')
    dim_vertical(canvas, fy, fy+H, fx+W, fx+W+14, f'{int(H)}')
    diameter_leader(canvas,hc,hole_d/2,f'Ø{int(hole_d)}',(fx+W+22,fy+H-3),42)
    leader(canvas,(fx+7+sw/2,fy+B+sd),(fx+W+20,fy+25),'паз', (fx+W+24,fy+27),2.7)

    # Top view
    tx, ty = 24, 28
    canvas.rectangle(tx,ty,L,W)
    canvas.rectangle(tx,ty,L,B)
    canvas.rectangle(tx+L-R,ty,R,W)
    canvas.rectangle(tx+10,ty+9,L-R-22,float(p['rib_thickness']))
    canvas.rectangle(tx+10,ty+W-9-float(p['rib_thickness']),L-R-22,float(p['rib_thickness']))
    canvas.centerline((tx-4,ty+W/2),(tx+L+4,ty+W/2))
    canvas.text('Вигляд зверху',(tx+L/2,ty-10),3,'TEXT',0,'center')
    dim_horizontal(canvas, tx, tx+L, ty+W, ty+W+12, f'{int(L)}')
    dim_vertical(canvas, ty, ty+W, tx+L, tx+L+12, f'{int(W)}')

    # Isometric technical sketch
    def P(x,y,z): return iso(x,y,z,origin=(211,55),sx=.65,sy=.34,sz=.65)
    canvas.polyline([P(0,0,0),P(L,0,0),P(L,0,B),P(0,0,B)],True)
    canvas.polyline([P(L,0,0),P(L,W,0),P(L,W,B),P(L,0,B)],True)
    canvas.polyline([P(0,0,B),P(L,0,B),P(L,W,B),P(0,W,B)],True)
    canvas.polyline([P(L-R,0,B),P(L,0,B),P(L,0,H),P(L-R,0,H)],True)
    canvas.polyline([P(L,0,B),P(L,W,B),P(L,W,H),P(L,0,H)],True)
    for yy in (9,W-9):
        canvas.polyline([P(18,yy,B),P(L-R,yy,B),P(L-R,yy,H-8)],True)
    pts=[]
    for i in range(48):
        a=2*math.pi*i/48
        pts.append(P(L,W/2+hole_d/2*math.cos(a),hole_z+hole_d/2*math.sin(a)))
    canvas.polyline(pts,True)
    canvas.text('Аксонометрія',(236,44),3,'TEXT',0,'center')
    leader(canvas,(ox+48,oy+25),(ox+71,oy+45),'ребро жорсткості',(ox+74,oy+47),2.7)


def draw_disk(canvas, params: dict | None = None) -> None:
    p = _params({'outer_diameter':180,'inner_diameter':40,'slot_count':16,'slot_inner_diameter':92,'slot_outer_diameter':166,'slot_width':12,'slot_neck':5,'thickness':10,'scale':'1:2','material':'Сталь 40Х'}, params)
    frame(canvas,'Диск пазовий','ДП-02.00.001',str(p['scale']),str(p['material']))
    caption(canvas,'Параметричне креслення пазового диска')
    cx,cy=126,106; s=.68
    Ro=float(p['outer_diameter'])/2*s; Ri=float(p['inner_diameter'])/2*s
    r1=float(p['slot_inner_diameter'])/2*s; r2=float(p['slot_outer_diameter'])/2*s
    n=int(p['slot_count']); w=float(p['slot_width'])*s
    canvas.circle((cx,cy),Ro); canvas.circle((cx,cy),Ri); center_mark(canvas,(cx,cy),Ro+8)
    for i in range(n):
        canvas.polyline(slot_polygon(cx,cy,r1,r2,w,90+i*360/n), True)
    canvas.text('Головний вигляд',(cx,cy-Ro-15),3,'TEXT',0,'center')
    dim_horizontal(canvas,cx-Ro,cx+Ro,cy+Ro,cy+Ro+14,f'Ø{int(p["outer_diameter"])}')
    diameter_leader(canvas,(cx,cy),Ri,f'Ø{int(p["inner_diameter"])}',(cx+25,cy+14),20)
    leader(canvas,(cx,cy+r2),(cx+60,cy+58),f'{n} пазів, b={int(p["slot_width"])}',(cx+64,cy+60),2.9)
    diameter_leader(canvas,(cx,cy),r2,f'Ø{int(p["slot_outer_diameter"])}',(cx+Ro+25,cy+28),5)
    diameter_leader(canvas,(cx,cy),r1,f'Ø{int(p["slot_inner_diameter"])}',(cx+Ro+25,cy-2),-5)
    # Section
    sx,sy=222,96
    canvas.text('Переріз А-А',(sx+22,sy+52),3,'TEXT',0,'center')
    canvas.rectangle(sx,sy,44,28)
    canvas.rectangle(sx+16,sy+8,12,20)
    canvas.hatch_rect(sx,sy,44,8,2.6)
    dim_horizontal(canvas,sx,sx+44,sy,sy-10,f'{int(p["thickness"])}')
    canvas.line((cx-Ro-8,cy),(cx+Ro+8,cy),'DIM'); canvas.text('А',(cx-Ro-13,cy+4),3); canvas.text('А',(cx+Ro+10,cy+4),3)
    canvas.rectangle(220,42,58,33,'THIN')
    canvas.text('Параметри',(249,68),3,'TEXT',0,'center')
    canvas.multiline([f'D = {int(p["outer_diameter"])}',f'd = {int(p["inner_diameter"])}',f'z = {n}',f'b = {int(p["slot_width"])}'],(224,62),2.6)


def draw_shaft(canvas, params: dict | None = None) -> None:
    p = _params({'segments':[[35,24],[42,32],[55,40],[42,32],[35,24]],'keyway_length':42,'keyway_width':10,'thread_length':24,'scale':'1:1','material':'Сталь 40Х'}, params)
    frame(canvas,'Вал ступінчастий','ВС-03.00.001',str(p['scale']),str(p['material']))
    caption(canvas,'Параметричне креслення ступінчастого вала')
    seg=[(float(a),float(b)) for a,b in p['segments']]
    total=sum(a for a,b in seg)
    s=0.82; ox,cy=38,112
    x=ox
    canvas.centerline((ox-8,cy),(ox+total*s+8,cy))
    positions=[ox]
    for length,diam in seg:
        L=length*s; r=diam/2*s
        canvas.rectangle(x,cy-r,L,2*r)
        x+=L; positions.append(x)
    # shoulders
    for xp in positions:
        canvas.line((xp,cy-26),(xp,cy+26),'THIN')
    # thread section on right
    tr=float(p['thread_length'])*s
    for k in range(7):
        xx=positions[-1]-tr+k*tr/7
        canvas.line((xx,cy-8),(xx+3,cy+8),'THIN')
    canvas.text('М24×1,5',(positions[-1]-tr/2,cy-22),2.8,'TEXT',0,'center')
    # keyway top on central segment
    mid_start=positions[2]; mid_end=positions[3]
    kw=float(p['keyway_length'])*s; kwx=(mid_start+mid_end-kw)/2
    canvas.rectangle(kwx,cy+20*s/2-2.4,kw,4.8)
    leader(canvas,(kwx+kw/2,cy+18),(kwx+35,cy+42),'шпонковий паз',(kwx+38,cy+44),2.8)
    # dimensions
    ydim=66
    for i,(length,diam) in enumerate(seg):
        dim_horizontal(canvas, positions[i], positions[i+1], cy-28, ydim-8*(i%2), f'{int(length)}')
    dim_horizontal(canvas, positions[0], positions[-1], cy-32, 42, f'{int(total)}')
    # diameter labels by leaders
    x=ox
    for length,diam in seg:
        L=length*s; r=diam/2*s
        diameter_leader(canvas,(x+L/2,cy),r,f'Ø{int(diam)}',(x+L/2-10,cy+r+20),70)
        x+=L
    # section B-B
    sx,sy=230,106; R=20*s/2
    canvas.circle((sx,sy),R); center_mark(canvas,(sx,sy),R+4)
    canvas.rectangle(sx-5,sy+R-4,10,4)
    canvas.text('Переріз Б-Б',(sx,sy-22),3,'TEXT',0,'center')
    canvas.text('Б',(mid_start-4,cy+31),3); canvas.text('Б',(mid_end+2,cy+31),3)
    canvas.line((mid_start,cy+28),(mid_end,cy+28),'DIM')


def draw_flange(canvas, params: dict | None = None) -> None:
    p = _params({'outer_diameter':140,'inner_diameter':52,'bolt_circle_diameter':106,'bolt_hole_diameter':12,'bolt_count':8,'thickness':14,'scale':'1:2','material':'Сталь 20'}, params)
    frame(canvas,'Фланець','ФЛ-04.00.001',str(p['scale']),str(p['material']))
    caption(canvas,'Параметричне креслення фланцевої плити')
    cx,cy=115,108; s=.78
    Ro=float(p['outer_diameter'])/2*s; Ri=float(p['inner_diameter'])/2*s
    Rb=float(p['bolt_circle_diameter'])/2*s; rb=float(p['bolt_hole_diameter'])/2*s; n=int(p['bolt_count'])
    canvas.circle((cx,cy),Ro); canvas.circle((cx,cy),Ri); canvas.circle((cx,cy),Rb,'CENTER')
    center_mark(canvas,(cx,cy),Ro+8)
    for i in range(n):
        a=math.radians(90+i*360/n)
        hc=(cx+Rb*math.cos(a),cy+Rb*math.sin(a))
        canvas.circle(hc,rb); center_mark(canvas,hc,rb+3)
    dim_horizontal(canvas,cx-Ro,cx+Ro,cy+Ro,cy+Ro+14,f'Ø{int(p["outer_diameter"])}')
    diameter_leader(canvas,(cx,cy),Ri,f'Ø{int(p["inner_diameter"])}',(cx+24,cy+10),25)
    diameter_leader(canvas,(cx,cy),Rb,f'Ø{int(p["bolt_circle_diameter"])}',(cx+Ro+20,cy+25),15)
    leader(canvas,(cx+Rb,cy),(cx+Ro+18,cy-15),f'{n} отв. Ø{int(p["bolt_hole_diameter"])}',(cx+Ro+22,cy-13),2.9)
    # Section
    sx,sy=220,94; W=52; H=float(p['thickness'])
    canvas.text('Переріз А-А',(sx+W/2,sy+42),3,'TEXT',0,'center')
    canvas.rectangle(sx,sy,W,H)
    canvas.rectangle(sx+18,sy,16,H)
    canvas.hatch_rect(sx,sy,18,H,2.6); canvas.hatch_rect(sx+34,sy,18,H,2.6)
    dim_horizontal(canvas,sx,sx+W,sy,sy-12,'товщина')
    dim_vertical(canvas,sy,sy+H,sx+W,sx+W+12,f'{int(p["thickness"])}')
    canvas.line((cx-Ro-8,cy),(cx+Ro+8,cy),'DIM'); canvas.text('А',(cx-Ro-14,cy+4),3); canvas.text('А',(cx+Ro+10,cy+4),3)


def _save_pair(draw_func, out_dir: Path, stem: str, params: dict | None):
    dxf=DXFCanvas(); draw_func(dxf, params); dxf_path=out_dir/(stem+'.dxf'); dxf.save(dxf_path)
    svg=SVGCanvas(); draw_func(svg, params); svg_path=out_dir/(stem+'.svg'); svg.save(svg_path)
    return dxf_path, svg_path

def create_bracket(out_dir: str | Path, params: dict | None = None):
    return _save_pair(draw_bracket, Path(out_dir), 'support_bracket_multiview', params)

def create_disk(out_dir: str | Path, params: dict | None = None):
    return _save_pair(draw_disk, Path(out_dir), 'slotted_disk_parametric', params)

def create_shaft(out_dir: str | Path, params: dict | None = None):
    return _save_pair(draw_shaft, Path(out_dir), 'stepped_shaft_parametric', params)

def create_flange(out_dir: str | Path, params: dict | None = None):
    return _save_pair(draw_flange, Path(out_dir), 'flange_plate_parametric', params)
