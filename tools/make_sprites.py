#!/usr/bin/env python3
"""Zeichnet die Bilder von Blechlawine (Autos, Dachs, Katze, Landschaft) und
schreibt Blech/blsprite.goh sowie die Liste der Bloecke in blech.gp.

Alle Bilder benutzen eine eigene Palette aus 16 Reihen zu 16 Helligkeiten:
Farbe = 16 * Reihe + Helligkeit. Schatten und Licht sind damit einfach ein paar
Stufen weniger oder mehr. Fuer Bildschirme mit 256 oder 16 Farben stehen
Umrechnungstabellen dabei. Der Lack der Autos steht in der Reihe SAND; das
Spiel setzt beim Malen die Reihe der Wagenfarbe ein.

Aufruf: python3 tools/make_sprites.py    (braucht numpy, pillow, cairocffi, gcc)
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
import subprocess, tempfile
from pathlib import Path
from PIL import Image
from zeichnen import *

SCALES = (8, 10, 12, 16)                   # ein Feld des Platzes = 3 * Massstab

# ------------------------------------------------------------- Die Palette
# je Reihe: dunkel, mittel, hell
RAMPS = [('000000','7f7f7f','ffffff'),    # 0 grau
         ('24262e','6c707c','b8bcc4'),    # 1 Asphalt
         ('4c0a12','dc3038','ffb0a4'),    # 2 rot      \\
         ('5a2406','f08420','ffdca0'),    # 3 orange    |
         ('5c4004','f4c820','fff8b0'),    # 4 gelb      | Lack
         ('0c3c18','3cb04c','c8f4a4'),    # 5 gruen     |
         ('0c1c5c','3474dc','b4dcff'),    # 6 blau      |
         ('34104c','9c50c8','f0ccff'),    # 7 violett   |
         ('4a4650','d8d2c8','ffffff'),    # 8 weiss    /
         ('1c0e08','84543a','ecc49c'),    # 9 Holz, Umriss
         ('0c3444','4cb0c8','e4fcff'),    # 10 Glas
         ('1c5420','64b040','c4e878'),    # 11 Gras
         ('8c6c3c','e4c88c','fff4d0'),    # 12 Sand; bei Autos: der Lack
         ('08281e','2c7444','8ccc80'),    # 13 Laub
         ('7088b4','d4e2f4','ffffff'),    # 14 Schnee
         ('54143c','e868a0','ffd4e8')]    # 15 rosa: Lack
def ramps():
    p = []
    for r in RAMPS:
        a, b, c = (np.array(hexc(h))*255 for h in r)
        for i in range(16): t = i/15; p.append(a+(b-a)*t*2 if t < .5 else b+(c-b)*(t*2-1))
    return np.round(np.array(p)).astype(int)
PAL = ramps()
def topal(rgb):
    v = rgb.reshape(-1, 3); wt = np.array([.8, 1.1, .7]); u, inv = np.unique(np.round(v).astype(int), axis=0, return_inverse=True)
    d = (((u[:, None]-PAL[None])*wt)**2).sum(2); return d.argmin(1)[inv.reshape(-1)].reshape(rgb.shape[:2])

# ---------------------------------------------------------- Der Dachs, Parkwaechter
FUR, FURL, WHT, BLK, SKIN = hexc('6c6870'), hexc('8c8890'), hexc('fff8ee'), hexc('2c2830'), hexc('f0a8a0')
VEST, VESTL, REFL, BLUE, BLUEL, PANTS = hexc('f08420'), hexc('ffac50'), hexc('fff490'), hexc('2c5cb8'), hexc('5c94e8'), hexc('3c4870')
def kelle(g, x, y, a):
    """Winkerkelle: Griff bei x, y, Richtung a Grad (0 = nach oben)"""
    g.c.save(); g.c.translate(x, y); g.c.rotate(math.radians(a))
    g.poly([(-1.4,2),(1.4,2),(1.4,-13),(-1.4,-13)], WHT, OUT, .9); g.ell(0, -20, 8.4, 8.4, hexc('dc3038'), OUT, 1.1); g.ell(0, -20, 5.6, 5.6, WHT, None); g.ell(0, -20, 3.4, 3.4, hexc('dc3038'), None)
    g.c.restore()
def arm(g, pts, hand=True):
    g.blob(pts, None, OUT, 11.5, False); g.blob(pts, None, FUR, 8.8, False)
    if hand: g.ell(*pts[-1], 5, 4.8, BLK, OUT, .8)
def dachs(z, pose):
    """Bezugspunkt: Fuesse"""
    g = C(100, 124, 50, 119, z); x = 50
    g.blob([(x+18,98),(x+31,99),(x+37,88),(x+33,84),(x+25,90)], FURL, OUT, 1.2)       # Schwanz
    for s in (-1, 1):                                                  # Beine
        g.blob([(x+s*3,90),(x+s*17,90),(x+s*16,113),(x+s*4,113)], PANTS, OUT, 1.2); g.ell(x+s*11, 115.5, 9.5, 4.6, BLK, OUT, 1)
    if pose == 'STAND': arm(g, [(x+22,69),(x+30,80),(x+27,91)])
    g.blob([(x-17,62),(x,58),(x+17,62),(x+25,80),(x+21,97),(x,101),(x-21,97),(x-25,80)], VEST, OUT, 1.4)
    g.blob([(x-9,60),(x,59),(x+9,60),(x+3,74),(x,78),(x-3,74)], WHT, None)
    g.poly([(x,76),(x,99.5)], None, OUT, 1, False)
    for s in (-1, 1): g.poly([(x+s*2,86),(x+s*23,84),(x+s*23,89),(x+s*2,91)], REFL, None); g.poly([(x+s*11,63),(x+s*15,63),(x+s*14,84.5),(x+s*9.5,85.4)], REFL, None)
    g.blob([(x-20,70),(x-16,66),(x-15,80),(x-20,92)], VESTL, None)
    if pose == 'STAND': arm(g, [(x-20,69),(x-30,78),(x-33,84)]); kelle(g, x-34, 84, -14)
    if pose == 'WAVE0': arm(g, [(x-20,69),(x-31,66),(x-37,54)]); kelle(g, x-37, 52, -4); arm(g, [(x+21,69),(x+29,80),(x+23,89)])
    if pose == 'WAVE1': arm(g, [(x-20,69),(x-32,68),(x-39,60)]); kelle(g, x-39, 58, 12); arm(g, [(x+21,69),(x+29,80),(x+23,89)])
    # Kopf
    for s in (-1, 1): g.ell(x+s*24, 27, 5, 5.6, WHT, OUT, 1.1); g.ell(x+s*23, 28.4, 2.8, 3.6, BLK, None)
    g.blob([(x,13),(x+17,17),(x+25,34),(x+20,49),(x+9,60),(x,63.5),(x-9,60),(x-20,49),(x-25,34),(x-17,17)], WHT, OUT, 1.4)
    for s in (-1, 1):                                                  # Streifen vom Ohr zur Nase
        g.blob([(x+s*7,20),(x+s*17,19),(x+s*18.5,32),(x+s*15,44),(x+s*9,55.5),(x+s*5.6,56),(x+s*4.6,46),(x+s*5,34)], BLK, None)
        g.ell(x+s*18.6, 47, 2.8, 2.2, hexc('ffb8b0'), None)
    g.ell(x, 55, 5.6, 4, BLK, OUT, .6); g.ell(x-1.7, 53.5, 1.7, 1, WHT, None)
    # Muetze
    g.blob([(x-21,20),(x-24,9),(x-13,3),(x,1.6),(x+13,3),(x+24,9),(x+21,20),(x,17)], BLUE, OUT, 1.3); g.blob([(x-19,10),(x-9,5),(x+3,4.6),(x-8,9)], BLUEL, None)
    g.blob([(x-21,19),(x,15),(x+21,19),(x+18,25),(x,22.4),(x-18,25)], BLK, OUT, 1)
    g.ell(x, 10.4, 4.8, 4.8, hexc('f4c820'), OUT, .8); g.poly([(x-1.3,13.2),(x-1.3,7.8),(x+1,7.8),(x+1.7,9.4),(x+1,10.8),(x-1.3,10.8)], None, OUT, 1.2, False)
    if pose == 'OHR':
        for s in (-1, 1): arm(g, [(x+s*20,69),(x+s*34,58),(x+s*30,40),(x+s*22,28)])
    if pose == 'JUBEL':
        for s in (-1, 1): arm(g, [(x+s*20,69),(x+s*35,58),(x+s*40,36)])
        kelle(g, x-40, 34, 10)
    return g
def eyes(z, kind):
    """Bezugspunkt: Mitte zwischen den Augen"""
    g = C(40, 22, 20, 11, z); d = 11; dark = hexc('140c10')
    for sx in (-1, 1):
        x = 20+sx*d
        if kind in 'LMRDU':
            g.ell(x, 11, 5.6, 6.8, (1,1,1), None); px = x+{'L':-2.2,'R':2.2}.get(kind, 0); py = 11+{'D':2.5,'U':-2.3}.get(kind, .4)
            g.ell(px, py, 3.3, 4.1, dark, None); g.ell(px-1.2, py-1.6, 1.3, 1.3, (1,1,1), None)
        elif kind == 'B': g.blob([(x-5,11),(x-2.4,13.4),(x+2.4,13.4),(x+5,11)], None, WHT, 1.9, False)
        elif kind == 'H': g.blob([(x-5,13.5),(x-2.6,8.8),(x+2.6,8.8),(x+5,13.5)], None, WHT, 2.4, False)
        else: g.poly([(x-4.5,7.5),(x+4.5,14.5)] if sx < 0 else [(x+4.5,7.5),(x-4.5,14.5)], None, WHT, 2.1, False); g.poly([(x-4.5,14.5),(x+4.5,11.5)] if sx < 0 else [(x+4.5,14.5),(x-4.5,11.5)], None, WHT, 2.1, False)
    return g
def mund(z, k):
    g = C(18, 12, 9, 2, z)
    if k == 'N': g.blob([(4,3),(6.5,5),(9,3.4),(11.5,5),(14,3)], None, OUT, 1.3, False)
    else: g.blob([(3.5,2),(9,3.2),(14.5,2),(12,8),(9,10),(6,8)], hexc('8c2030'), OUT, 1); g.ell(9, 7.6, 2.6, 1.7, hexc('f08c90'), None)
    return g

# ------------------------------------------------------------------ Die Katze
CAT, CATD, CATL = hexc('f09c3c'), hexc('c06818'), hexc('ffe0b0')
def katze(z, k):
    """sitzt auf einem Autodach; Bezugspunkt unten Mitte. 0, 1 sitzen, 2 schlaeft, 3 springt (nach rechts)"""
    g = C(30, 26, 15, 24, z)
    if k == 3:
        g.blob([(5,12),(1.5,7),(2.5,3)], None, OUT, 4, False); g.blob([(5,12),(1.5,7),(2.5,3)], None, CAT, 2.2, False)
        for a in ([(8,15),(3,20)], [(10,16),(6,22)], [(19,14),(25,18)], [(21,13),(27,15)]): g.poly(a, None, OUT, 4.2, False); g.poly(a, None, CAT, 2.4, False)
        g.blob([(4,13),(12,9),(21,9),(22,14),(12,17),(6,17)], CAT, OUT, 1); hx, hy = 23, 8
    elif k == 2:
        g.blob([(5,20),(8,14),(16,12),(23,15),(25,21),(18,24),(9,24)], CAT, OUT, 1); hx, hy = 10, 17
        g.blob([(24,20),(20,24),(12,24)], None, OUT, 4, False); g.blob([(24,20),(20,24),(12,24)], None, CATD, 2.2, False)
        for q in (15, 19): g.poly([(q,13.5),(q+1,17)], None, CATD, 1.3, False)
    else:
        t = [(20,22),(26,21),(27,15),(25,11)] if k == 0 else [(20,22),(26,22),(28.4,17),(28,12)]
        g.blob(t, None, OUT, 4, False); g.blob(t, None, CATD, 2.2, False)
        g.blob([(15,11),(20,15),(21.5,22),(18,24.4),(12,24.4),(8.5,22),(10,15)], CAT, OUT, 1); g.blob([(15,15),(17.4,20),(15,23.4),(12.6,20)], CATL, None); hx, hy = 15, 9
    for s in (-1, 1): g.poly([(hx+s*2,hy-4.5),(hx+s*6.4,hy-7.6),(hx+s*6.2,hy-1.5)], CAT, OUT, .9)
    g.ell(hx, hy, 6.8, 5.7, CAT, OUT, 1); g.ell(hx, hy+2.4, 3, 2.2, CATL, None); g.poly([(hx,hy-5),(hx,hy-2.6)], None, CATD, 1.3, False)
    for s in (-1, 1):
        if k == 2: g.poly([(hx+s*4,hy+.4),(hx+s*1.6,hy+.4)], None, OUT, 1, False)
        else: g.ell(hx+s*2.8, hy-.2, 1.25, 1.6, OUT, None)
    g.ell(hx, hy+1.6, .9, .7, hexc('e05060'), None); return g

# ------------------------------------------------------------- Rund um den Platz
def haus(z):
    """Waerterhaeuschen; Bezugspunkt unten Mitte"""
    g = C(66, 78, 33, 73, z); W1, W2 = hexc('e8d4a8'), hexc('c4a878')
    g.poly([(10,30),(56,30),(56,73),(10,73)], W1, OUT, 1.4); g.poly([(47,30),(56,30),(56,73),(47,73)], W2, None)
    for y in (38, 46, 54, 62, 70): g.poly([(10,y),(56,y)], None, W2, .8, False)
    g.poly([(15,38),(37,38),(37,55),(15,55)], hexc('7cd4e8'), OUT, 1.4); g.poly([(17,53),(26,40),(31,40),(22,53)], hexc('d8f8ff'), None); g.poly([(13,55),(39,55),(39,59),(13,59)], hexc('84543a'), OUT, 1)
    g.poly([(42,42),(53,42),(53,73),(42,73)], hexc('3474dc'), OUT, 1.2); g.ell(44.8, 58, 1.1, 1.1, hexc('f4c820'), None)
    g.poly([(3,33),(12,15),(54,15),(63,33)], hexc('dc3038'), OUT, 1.5); g.poly([(12,17),(54,17),(56,21),(10,21)], hexc('f87068'), None)
    for q in (18, 28, 38, 48): g.poly([(q,16),(q+(q-33)*.28,32)], None, hexc('a02030'), 1, False)
    g.poly([(24,2),(42,2),(42,20),(24,20)], hexc('3474dc'), (1,1,1), 1.6); g.poly([(30,17.5),(30,5.5),(35,5.5),(37.4,8.6),(35,11.8),(30,11.8)], None, (1,1,1), 2.4, False); return g
def baum(z, k):
    """0 Laubbaum, 1 Palme, 2 Tanne im Schnee; Bezugspunkt: Stamm unten"""
    if k == 0:
        g = C(66, 78, 33, 73, z); g.poly([(29,52),(37,52),(39,73),(27,73)], hexc('84543a'), OUT, 1.3); g.poly([(29,52),(32,52),(31,72),(28,72)], hexc('b07c54'), None)
        for x, y, r in ((18,38,14),(48,38,14),(33,46,15),(22,22,14),(44,22,14),(33,14,13)): g.ell(x, y, r, r*.93, hexc('2c7444'), OUT, 1.5)
        for x, y, r in ((18,37,13),(48,37,13),(33,45,14),(22,21,13),(44,21,13),(33,13,12),(33,30,14)): g.ell(x, y, r, r*.93, hexc('3c8c48'), None)
        for x, y, r in ((16,32,7),(30,37,7),(46,32,7),(20,16,8),(34,9,7),(43,17,6)): g.ell(x, y, r, r*.75, hexc('64b050'), None)
        for x, y in ((14,30),(32,7),(19,14),(45,30)): g.ell(x, y, 3.2, 2.2, hexc('98d870'), None)
        for x, y in ((24,42),(42,43),(36,24),(12,42),(50,24)): g.ell(x, y, 2, 2, hexc('dc3038'), OUT, .6)
        return g
    if k == 1:
        g = C(74, 84, 36, 79, z); p = [(36,79),(33,60),(35,42),(40,27)]
        g.blob(p, None, OUT, 9, False); g.blob(p, None, hexc('a87848'), 6.4, False)
        for y in range(34, 78, 7): x = np.interp(y, [27,42,60,79], [40,35,33,36]); g.poly([(x-3,y),(x+3,y+1.4)], None, hexc('6c4428'), 1.2, False)
        for a, l in ((-170,31),(-130,27),(-95,22),(-50,26),(-12,30),(25,27),(155,29)):
            w = math.radians(a); ex, ey = 40+l*math.cos(w), 26+l*math.sin(w)*.8+7; mx_, my_ = 40+l*.55*math.cos(w), 26+l*.55*math.sin(w)*.8-5; nx, ny = -math.sin(w)*4.6, math.cos(w)*4.6
            g.blob([(40,26),(mx_+nx,my_+ny),(ex,ey),(mx_-nx,my_-ny)], hexc('3c9c48') if a % 2 else hexc('2c8440'), OUT, 1.2); g.blob([(40,26),(mx_,my_),(ex,ey)], None, hexc('8cd068'), 1, False)
        for x, y in ((37,29),(43,30),(40,33)): g.ell(x, y, 3.2, 3.2, hexc('84543a'), OUT, .9)
        return g
    g = C(60, 84, 30, 79, z); g.poly([(26,66),(34,66),(35,79),(25,79)], hexc('84543a'), OUT, 1.3)
    for y, w in ((70,27),(54,23),(38,18),(24,12)):
        g.blob([(30,y-28 if y > 24 else y-20),(30+w*.55,y-9),(30+w,y),(30+w*.4,y+1.5),(30,y+3),(30-w*.4,y+1.5),(30-w,y),(30-w*.55,y-9)], hexc('2c7444'), OUT, 1.4)
        g.blob([(30,y-26 if y > 24 else y-19),(30+w*.5,y-9),(30+w*.86,y-2),(30+w*.35,y-6),(30+w*.1,y-3),(30-w*.3,y-6),(30-w*.86,y-2),(30-w*.5,y-9)], WHT, None)
    return g
def deko(z, k):
    """Bezugspunkt unten; 0..2 Wiese, 3..5 Strand, 6..8 Winter"""
    if k < 3: return bluete(z, k if k < 2 else 3)
    if k == 3:                                      # Seestern
        g = C(20, 20, 10, 17, z); p = []
        for i in range(10): a = math.pi*i/5; r = 8.2 if not i & 1 else 3.8; p.append((10+r*math.sin(a), 10-r*math.cos(a)))
        g.blob(p, hexc('f08420'), OUT, 1); [g.ell(10+4*math.sin(math.tau*i/5), 10-4*math.cos(math.tau*i/5), .8, .8, hexc('ffdca0'), None) for i in range(5)]; return g
    if k == 4:                                      # Sandburg
        g = C(38, 32, 19, 28, z); s, d = hexc('e4c88c'), hexc('b89858')
        g.poly([(4,28),(6,14),(32,14),(34,28)], s, OUT, 1.2); g.poly([(26,14),(32,14),(34,28),(27,28)], d, None)
        for x in (6, 27): g.poly([(x-2,14),(x-2,9),(x,9),(x,11),(x+2,11),(x+2,9),(x+5,9),(x+5,11),(x+7,11),(x+7,14)], s, OUT, 1)
        g.blob([(15,28),(16,20),(19,18),(22,20),(23,28)], hexc('6c4c28'), OUT, .8); g.poly([(19,14),(19,2)], None, OUT, 1.2, False); g.poly([(19,2),(28,4.6),(19,7.4)], hexc('dc3038'), OUT, .9); return g
    if k == 5:                                      # Sonnenschirm von oben
        g = C(46, 40, 23, 34, z); g.poly([(23,20),(25,34)], None, OUT, 2.6, False)
        for i in range(8):
            a, b = math.tau*i/8, math.tau*(i+1)/8; g.poly([(23,14),(23+20*math.cos(a),16+13*math.sin(a)),(23+21*math.cos((a+b)/2),16+14*math.sin((a+b)/2)),(23+20*math.cos(b),16+13*math.sin(b))], hexc('3474dc') if i & 1 else WHT, OUT, .9)
        g.ell(23, 14, 2, 1.6, hexc('f4c820'), OUT, .7); return g
    if k == 6:                                      # Schneemann
        g = C(40, 50, 20, 46, z); w, s = WHT, hexc('b8cce8')
        g.ell(20, 36, 12, 10.5, w, OUT, 1.3); g.blob([(29,30),(31.4,37),(26,45),(17,45.6),(26,41)], s, None); g.ell(20, 19, 8.6, 8.2, w, OUT, 1.3)
        g.poly([(12,12),(28,12),(28,10),(25,10),(25,2),(15,2),(15,10),(12,10)], BLK, OUT, 1); g.poly([(15,8.8),(25,8.8)], None, hexc('dc3038'), 1.8, False)
        for x in (17, 23): g.ell(x, 17.4, 1.1, 1.4, OUT, None)
        g.poly([(20,19.4),(28,21.6),(20,22.4)], hexc('f08420'), OUT, .7); g.blob([(12.4,25.4),(20,28),(27.6,25.4)], None, hexc('3cb04c'), 3.4, False)
        for y in (33, 38): g.ell(20, y, 1.1, 1.1, OUT, None)
        for s2 in (-1, 1): g.poly([(20+s2*11,33),(20+s2*18,26)], None, hexc('84543a'), 1.6, False)
        return g
    if k == 7: g = C(32, 20, 16, 16, z); g.blob([(3,16),(5,8),(13,3),(24,5),(29,16)], hexc('98948c'), OUT, 1.2); g.blob([(4.4,9),(13,3.4),(24,5.4),(28,12),(21,8.6),(12,9.4)], WHT, None); return g
    g = C(28, 16, 14, 12, z); g.blob([(2,12),(7,5),(14,3),(22,6),(26,12)], WHT, None); g.blob([(4,12),(14,9),(25,12)], hexc('b8cce8'), None); return g
def kuebel(z, k):
    """steht auf einem Feld; Bezugspunkt: Feldmitte"""
    g = C(30, 42, 15, 27, z); h = hexc('c87848') if k < 2 else hexc('a0a4b0')
    g.blob([(4,24),(26,24),(24,36),(15,38.5),(6,36)], h, OUT, 1.3); g.poly([(20,25),(26,25),(23.6,36),(18,38)], hexc('985030') if k < 2 else hexc('74788c'), None); g.ell(15, 24, 12, 4.4, hexc('e09868') if k < 2 else hexc('c8ccd8'), OUT, 1.2); g.ell(15, 24, 9.4, 3, hexc('4c3020'), None)
    if k == 0:
        g.blob([(4,22),(5,13),(15,9),(25,13),(26,22),(15,26)], hexc('3c8c48'), OUT, 1.2)
        for x, y, c in ((9,16,'dc3038'),(16,12,'f4c820'),(22,17,'e868a0'),(14,20,'ffffff'),(7,21,'9c50c8'),(21,22,'dc3038')): g.ell(x, y, 3, 2.7, hexc(c), OUT, .7); g.ell(x, y, 1.1, 1, hexc('f4c820' if c != 'f4c820' else 'b06010'), None)
    elif k == 1:
        g.blob([(11,24),(10,11),(15,5),(20,11),(19,24)], hexc('3cb04c'), OUT, 1.2)
        for s in (-1, 1): g.blob([(15+s*4,18),(15+s*9,18),(15+s*10,11)], None, OUT, 5.6, False); g.blob([(15+s*4,18),(15+s*9,18),(15+s*10,11)], None, hexc('3cb04c'), 3.6, False)
        for x in (13, 17): g.poly([(x,8.5),(x,22)], None, hexc('0c5c28'), .8, False)
        g.ell(15, 5, 3, 2.2, hexc('e868a0'), OUT, .7)
    else:
        for y, w in ((23,10),(16,7.6),(10,5)): g.poly([(15,y-12+(y<11)*3),(15+w,y),(15,y+2),(15-w,y)], hexc('2c7444'), OUT, 1.1); g.poly([(15,y-11+(y<11)*3),(15+w*.7,y-2.4),(15,y-3),(15-w*.7,y-2.4)], WHT, None)
    return g
def pfeil(z, d, c):
    """Fahrtrichtung d (0 Ost, 1 Sued, 2 West, 3 Nord); Bezugspunkt: Mitte"""
    g = C(22, 22, 11, 11, z); g.c.translate(11, 11); g.c.rotate(math.pi/2*d)
    g.poly([(-7,-3),(0,-3),(0,-7.6),(8.6,0),(0,7.6),(0,3),(-7,3)], c, OUT, 1.5); return g
def laune(z, k):
    """kleine Blase ueber einem Auto: 0 Aerger, 1 Hupe, 2 Herz"""
    g = C(28, 28, 14, 26, z)
    g.blob([(3,11),(7,3.5),(14,1.6),(21,3.5),(25,11),(20,18.6),(16,19.6),(13,25.4),(12,19.6),(8,18.6)], (1,1,1), OUT, 1.2)
    if k == 0:
        r = hexc('dc3038')
        for a in range(4): g.c.save(); g.c.translate(14, 10.6); g.c.rotate(math.pi/2*a); g.blob([(1.6,-7),(1.9,-1.9),(7,-1.6)], None, r, 2.1, False); g.c.restore()
    elif k == 1:
        for x in (9.4, 17): g.poly([(x+1.8,14),(x+1.8,6)], None, OUT, 1.6, False); g.ell(x, 14, 2.6, 2.1, OUT, None)
        g.poly([(11.2,6),(18.8,5)], None, OUT, 2.4, False)
    else: g.blob([(14,17),(6.6,10.4),(8,5.6),(12,5.4),(14,8),(16,5.4),(20,5.6),(21.4,10.4)], hexc('e84870'), None)
    return g
def goldstern(z, on):
    g = C(34, 34, 17, 17, z); p = []
    for i in range(10): a = math.pi*i/5; r = 14.6 if not i & 1 else 6.6; p.append((17+r*math.sin(a), 18-r*math.cos(a)))
    g.poly(p, hexc('f4c820' if on else 'a8a8a8'), OUT if on else hexc('707070'), 1.6)
    if on: g.poly([(17+(a-17)*.6, 17+(b-18)*.6) for a, b in p], hexc('fff080'), None)
    return g
def puff(z, r):
    g = C(26, 22, 13, 13, z)
    for x, y, q in ((9,14,5),(17,14,5.4),(13,10,6)): g.ell(13+(x-13)*r, 13+(y-13)*r, q*r, q*r*.9, hexc('e4e4ea'), None)
    for x, y, q in ((9,13,3),(13,8.6,4)): g.ell(13+(x-13)*r, 13+(y-13)*r, q*r, q*r*.8, (1,1,1), None)
    return g

class Feld:
    """fertige Punkte aus tools/autos.c, auf das Noetige zugeschnitten"""
    def __init__(s, pix, ax, ay):
        ys, xs = np.where(pix >= 0); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
        s.pix = pix[y0:y1, x0:x1]; s.h, s.w = s.pix.shape; s.ax, s.ay = ax-x0, ay-y0
def autos(z, prog):
    raw = subprocess.run([prog, str(3*z)], capture_output=True, check=True).stdout; S = {}; p = 0
    while p < len(raw):
        e = raw.index(b'\n', p); n, w, h, ax, ay = raw[p:e].decode().split(); w, h = int(w), int(h); p = e+1
        S[n] = Feld(np.frombuffer(raw[p:p+w*h*2], np.int16).reshape(h, w).astype(int), int(ax), int(ay)); p += w*h*2
    return S

def sprites(z, prog):
    S = autos(z, prog)
    for k in ('STAND','WAVE0','WAVE1','OHR','JUBEL'): S[k] = dachs(z, k)
    for k in 'LMRDUBHS': S['EYE_'+k] = eyes(z, k)
    for k in 'NO': S['MUND_'+k] = mund(z, k)
    for k in range(4): S['CAT%d'%k] = katze(z, k)
    S['HAUS'] = haus(z)
    for k in range(3): S['BAUM%d'%k] = baum(z, k)
    for k in range(9): S['DEKO%d'%k] = deko(z, k)
    for k in range(3): S['TOPF%d'%k] = kuebel(z, k)
    for d in range(4): S['PFEIL%d'%d] = pfeil(z, d, (1,1,1))
    for d in range(4): S['TIPP%d'%d] = pfeil(z, d, hexc('fcdc30'))
    for k in range(3): S['LAUNE%d'%k] = laune(z, k)
    S['GOLD'] = goldstern(z, True); S['GREY'] = goldstern(z, False)
    for i, r in enumerate((3, 5, 7.4)): S['STAR%d'%i] = stern(z, r)
    for i, r in enumerate((.5, .8, 1.1)): S['PUFF%d'%i] = puff(z, r)
    for i, o in enumerate((1, .62, .25)): S['BFLY%d'%i] = falter(z, o)
    return S

# ---------------------------------------------- Muster 128 x 64, Stufen 0..15
def asphalt():
    rng = np.random.default_rng(5); f = 7.5+rng.normal(0, .55, (64, 128))
    for _ in range(260): f[rng.integers(64), rng.integers(128)] += rng.choice([-2.4, 2.2])
    return np.clip(np.round(f), 0, 15).astype(int)
def sand():
    rng = np.random.default_rng(9); y, x = np.mgrid[0:64, 0:128]
    f = 8+1.5*np.sin(math.tau*(4*y/64+.35*np.sin(math.tau*2*x/128)+.12*np.sin(math.tau*5*x/128)))+rng.normal(0, .4, (64, 128))
    for _ in range(90): f[rng.integers(64), rng.integers(128)] -= 3
    return np.clip(np.round(f), 0, 15).astype(int)

# ------------------------------------------- Umrechnung fuer 256 und 16 Farben
# 16 Farben von Hand gemischt; je Reihe: (bis zu dieser Helligkeit, Farbe, Farbe)
EGAMIX = [[(1,0,0),(4,0,8),(6,8,8),(8,8,7),(10,7,7),(13,7,15),(15,15,15)],      # grau
          [(2,0,8),(8,8,8),(10,8,7),(15,7,7)],                                  # Asphalt
          [(1,0,0),(4,0,4),(7,4,4),(9,4,12),(12,12,12),(15,12,15)],             # rot
          [(2,0,6),(5,6,6),(9,6,12),(12,12,14),(15,14,15)],                     # orange
          [(2,0,6),(4,6,6),(6,6,14),(12,14,14),(15,14,15)],                     # gelb
          [(1,0,0),(4,0,2),(7,2,2),(9,2,10),(12,10,10),(15,10,15)],             # gruen
          [(1,0,0),(4,0,1),(6,1,1),(8,1,9),(12,9,9),(15,11,15)],                # blau
          [(1,0,0),(4,0,5),(7,5,5),(9,5,13),(12,13,13),(15,13,15)],             # violett
          [(1,0,0),(3,8,8),(6,8,7),(8,7,15),(15,15,15)],                        # weiss
          [(2,0,0),(4,0,6),(8,6,6),(11,6,7),(15,6,14)],                         # Holz
          [(2,0,3),(5,3,3),(8,3,11),(12,11,11),(15,11,15)],                     # Glas
          [(3,0,2),(9,2,2),(12,2,10),(15,10,10)],                               # Gras
          [(3,6,6),(6,6,14),(10,14,7),(12,14,15),(15,15,15)],                   # Sand
          [(2,0,0),(6,0,2),(9,2,2),(15,2,10)],                                  # Laub
          [(3,9,7),(6,7,15),(8,11,15),(15,15,15)],                              # Schnee
          [(1,0,0),(4,0,5),(7,5,12),(10,13,12),(12,13,13),(15,13,15)]]          # rosa
def tables():
    """je Farbe zwei Nummern, die sich schachbrettartig abwechseln"""
    lv = np.arange(6)*51; cube = np.array([(r, g, b) for r in lv for g in lv for b in lv], float); num = np.arange(216)+40
    gray = np.array([(17*i,)*3 for i in range(1, 15)], float); cube = np.vstack([cube, gray]); num = np.append(num, np.arange(17, 31))
    num = np.where(num == 40, 0, np.where(num == 255, 15, num)); wt = np.array([.9, 1.15, .7])
    def best(P, N, c, pen):
        i, j = np.triu_indices(len(P)); m = (P[i]+P[j])/2; q = ((P[i]-P[j])**2).sum(1)*pen; k = ((((m-c)*wt)**2).sum(1)+q).argmin(); return N[i[k]], N[j[k]]
    a = [best(cube, num, c, .10) for c in PAL]
    b = [EGAMIX[r][next(k for k in range(len(EGAMIX[r])) if i <= EGAMIX[r][k][0])][1:] for r in range(16) for i in range(16)]
    return [[p[0] for p in a], [p[1] for p in a], [p[0] for p in b], [p[1] for p in b]]

HEAD = """/***********************************************************************
 *
 *  PROJEKT:   Blechlawine 1.0 fuer FreeGEOS
 *  DATEI:     blsprite.goh  -  Palette und alle Bilder
 *
 *  ERZEUGT von tools/make_sprites.py - nicht von Hand aendern.
 *
 *  Jeder Chunk beginnt mit der Lage seiner Zeilen (je ein Wort), dann
 *  folgen die Zeilen als Lauflaengen; Aufbau siehe DrawRuns in blmal.goh.
 *  Die Ziffer im Namen ist die Groesse 0 .. 3.
 *
 *  CARk_n: Bauart k in 13 Richtungen, n * 15 Grad von Nord ueber Ost nach
 *  Sued. Tex...: Muster von 128 x 64 Punkten mit den Helligkeiten 0 .. 15.
 *
 ***********************************************************************/

/* Die eigene Palette: 16 Reihen (Nummern CR_... in blech.goc) zu 16
 * Helligkeiten, je Farbe Rot, Gruen, Blau */
"""
def main():
    root = Path(__file__).resolve().parent.parent
    prog = tempfile.mkdtemp()+'/autos'; subprocess.run(['gcc','-O3','-ffast-math','-w','-o',prog,str(root/'tools/autos.c'),'-lm'], check=True)
    sets = [sprites(z, prog) for z in SCALES]; names = list(sets[0]); arr = lambda d, n=20: ',\n'.join('    '+','.join(map(str, d[i:i+n])) for i in range(0, len(d), n))
    out = [HEAD, 'static const byte palRGB[768] = {\n'+arr([int(v) for v in PAL.reshape(-1)], 24)+'\n};\n\n']
    T = tables()
    out.append('/* Ersatzfarben: [0], [1] = 256-Farben-Palette von GEOS, [2], [3] = die 16\n * Standardfarben; beide wechseln sich schachbrettartig ab */\nstatic const byte palMap[4][256] = {\n'+',\n'.join('  {\n'+arr([int(v) for v in t], 24)+'\n  }' for t in T)+'\n};\n\n')
    out.append('/* Nummern der Bilder (Index in sprTab und sprSize) */\n'); out += ['#define SP_%-10s %d\n'%(n, i) for i, n in enumerate(names)]
    out.append('#define SP_NUM        %d\n\n'%len(names)); res = []; prev = {}; total = 0
    for i in range(4):
        blk, size, body = 0, 0, []
        def flush():
            nonlocal blk, size, body
            if not body: return
            nm = 'Spr%d%02d'%(i, blk); res.append(nm); out.append('@start %s, data;\n\n'%nm+''.join(body)+'@end %s;\n\n'%nm); blk += 1; size = 0; body = []
        for n in names:
            o = sets[i][n]
            if isinstance(o, Feld): pix = o.pix
            else: rgb, al = o.rgba(); pix = np.where(al >= .5, topal(rgb), -1)
            assert max(o.w, o.h) < 256, (n, o.w, o.h); prev[i, n] = pix; d = packed(pix); total += len(d)
            if size+len(d) > 8000: flush()          # GEOS mag kleine Bloecke
            body.append('@chunk byte B%d_%s[] = {\n%s\n};\n\n'%(i, n, arr(d))); size += len(d)
        flush()
    for nm, f in (('TexGrass', grass), ('TexSand', sand), ('TexRoad', asphalt)):
        res.append('Spr'+nm); out.append('@start Spr%s, data;\n\n@chunk byte %s[] = {\n%s\n};\n\n@end Spr%s;\n\n'%(nm, nm, arr([int(v) for v in f().reshape(-1)], 32), nm)); total += 8192
    out.append('/* Verweise auf die Bilder: [szi] */\nstatic const optr sprTab[4][SP_NUM] = {\n')
    for i in range(4): out.append('  {\n'+',\n'.join('    '+', '.join('@B%d_%s'%(i, n) for n in names[k:k+5]) for k in range(0, len(names), 5))+'\n  },\n')
    out.append('};\n\n/* Breite, Hoehe und Bezugspunkt, damit zum Rechnen kein Bild geladen\n * werden muss */\nstatic const byte sprSize[4][SP_NUM][4] = {\n')
    for i in range(4): out.append('  {\n'+',\n'.join('    '+', '.join('{%d,%d,%d,%d}'%(sets[i][n].w, sets[i][n].h, sets[i][n].ax, sets[i][n].ay) for n in names[k:k+5]) for k in range(0, len(names), 5))+'\n  },\n')
    out.append('};\n'); (root/'Blech/blsprite.goh').write_text(''.join(out), newline='\n')
    gp = root/'Blech/blech.gp'
    if gp.exists():
        a, rest = gp.read_text().split('# >>> Bilder\n'); _, e = rest.split('# <<< Bilder\n')
        gp.write_text(a+'# >>> Bilder\n'+''.join('resource %-12s lmem read-only shared\n'%r for r in res)+'# <<< Bilder\n'+e, newline='\n')
    print(len(names), 'Bilder,', len(res), 'Bloecke,', total, 'Bytes', max(max(c.w, c.h) for c in sets[3].values()))
    # Uebersicht
    im = np.full((9000, 1400, 3), (128, 134, 144), np.uint8); y = m = 0; P8 = PAL.astype(np.uint8)
    for mode in (0, 1):
        i = 2 if mode == 0 else 0; x = 4; y += m+6; m = 0
        for n in names:
            p = prev[i, n]; h, w = p.shape
            if x+w > 1400: x = 4; y += m+4; m = 0
            col = P8[np.maximum(p, 0)]
            if mode: ch = (np.add.outer(np.arange(h), np.arange(w)) & 1); q = np.where(ch, np.array(T[3])[np.maximum(p, 0)], np.array(T[2])[np.maximum(p, 0)]); col = np.array(EGA, np.uint8)[q]
            t = im[y:y+h, x:x+w]; t[:] = np.where(p[..., None] < 0, t, col); x += w+4; m = max(m, h)
    y += m+8
    for r in range(16):
        for i in range(16): im[y+r*12:y+r*12+12, 4+i*20:24+i*20] = P8[r*16+i]
    Image.fromarray(im[:y+200]).save(root/'bilder/figuren.png')
if __name__ == '__main__': main()
