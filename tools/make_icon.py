#!/usr/bin/env python3
"""Programmsymbol von Blechlawine: zugeparkte Autos und ein Parkschild. Benutzt die Zeichenfunktionen aus make_sprites.py.

Erzeugt Blech/blicon.goh (64x40, 48x30, 32x20, 15x15 - 4 Bit mit Maske),
icon/blech-64x40.pcx zum Nachbearbeiten im Icon-Editor und icon/vorschau.png.
Aufruf: python3 tools/make_icon.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
from PIL import Image
import numpy as np
import make_sprites as m
from zeichnen import C, EGA

E = [tuple(v/255 for v in c) for c in EGA]
BLACK, RED, LRED, BROWN, LGREY, DGREY, YEL, WHITE, GREEN, LGREEN = (E[i] for i in (0, 4, 12, 6, 7, 8, 14, 15, 2, 10)); BLUE, LCYAN = E[1], E[11]

def auto(g, x, y, s, col, light):
    """Auto von vorn, Mitte unten bei x, y"""
    p = lambda *q: [(x+a*s, y+b*s) for a, b in q]
    for k in (-1, 1): g.poly(p((k*.62,-.35),(k*.95,-.35),(k*.95,.06),(k*.62,.06)), BLACK, BLACK, .6)
    g.blob(p((-.62,-1.0),(-.45,-1.62),(.45,-1.62),(.62,-1.0)), col, BLACK, 1.1)
    g.poly(p((-.5,-.98),(-.36,-1.46),(.36,-1.46),(.5,-.98)), LCYAN, BLACK, .8)
    g.blob(p((-.98,-.18),(-.98,-.78),(-.72,-1.0),(.72,-1.0),(.98,-.78),(.98,-.18)), col, BLACK, 1.1)
    g.poly(p((-.6,-.86),(.6,-.86)), None, light, .16*s, False)
    g.poly(p((-.94,-.34),(.94,-.34),(.94,-.14),(-.94,-.14)), LGREY, BLACK, .7)
    for k in (-1, 1): g.ell(x+k*.68*s, y-.6*s, .2*s, .2*s, YEL, BLACK, .7)
    g.poly(p((-.28,-.58),(.28,-.58)), None, BLACK, .12*s, False)
def icon(w, h):
    if w == 15: g = C(15, 15, 0, 0, 8); auto(g, 7.5, 13.6, 6.6, LRED, WHITE)
    else:
        g = C(64, 40, 0, 0, h/5)
        g.poly([(2,24),(62,24),(62,38.5),(2,38.5)], DGREY, BLACK, 1)                # Asphalt
        g.poly([(21,26),(21,38)], None, WHITE, 1.4, False); g.poly([(42,26),(42,38)], None, WHITE, 1.4, False)
        auto(g, 12, 30, 9, YEL, WHITE); auto(g, 34, 28.6, 8.4, LGREEN, WHITE); auto(g, 24, 37, 11.4, LRED, WHITE)
        g.poly([(53,16),(53,37)], None, BLACK, 4, False); g.poly([(53,16),(53,37)], None, LGREY, 2, False)
        g.poly([(44,2),(62,2),(62,20),(44,20)], BLUE, BLACK, 1.1)                    # Parkschild
        g.poly([(50,17),(50,5.6),(55,5.6),(57,8.4),(55,11.4),(50,11.4)], None, WHITE, 2.8, False)
    rgb, al = g.rgba(); d = ((rgb[..., None, :]-np.array(EGA, float)[None, None])**2).sum(3)
    return np.where(al >= .5, d.argmin(2), -1)

def raw(p):
    """unkomprimiertes 4-Bit-Bitmap mit Maske, je Zeile Maske und Punkte"""
    out = []; h, w = p.shape
    for r in p:
        out += [int(''.join('1' if v >= 0 else '0' for v in r[x:x+8]).ljust(8, '0'), 2) for x in range(0, w, 8)]
        v = [max(int(q), 0) for q in r]+[0]*(w & 1); out += [v[i] << 4 | v[i+1] for i in range(0, len(v), 2)]
    return out

root = Path(__file__).resolve().parent.parent
out = ['/* Erzeugt von tools/make_icon.py - Blechlawine-Symbol */\n\n']; pics = []
for name, size, style, w, h in (('BLLargeIconMoniker', 'large', 'icon', 64, 40), ('BLSmallIconMoniker', 'standard', 'icon', 48, 30),
                                ('BLTinyIconMoniker', 'tiny', 'icon', 32, 20), ('BLMiniIconMoniker', 'tiny', 'tool', 15, 15)):
    p = icon(w, h); assert p.shape == (h, w), p.shape; pics.append(p); d = raw(p)
    out.append('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n    color = color4;\n'
               '    cachedSize = %d, %d;\n    gstring {\n\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
               '%s,\n\tGSEndString()\n    }\n}\n\n' % (name, size, style, w, h, len(d)+6, w, h,
               ',\n'.join('\t\t'+', '.join('0x%02x' % v for v in d[i:i+16]) for i in range(0, len(d), 16))))
(root/'Blech/blicon.goh').write_text(''.join(out), newline='\n')
im = Image.fromarray(np.where(pics[0] < 0, 15, pics[0]).astype(np.uint8), 'P'); im.putpalette(sum(map(list, EGA), [])+[0]*720)
im.save(root/'icon/blech-64x40.pcx')
sheet = Image.new('RGB', (840, 176), (170, 170, 170)); x = 8
for p in pics:
    a = np.array(EGA, np.uint8)[np.maximum(p, 0)]; a[p < 0] = 170
    i = Image.fromarray(a).resize((p.shape[1]*4, p.shape[0]*4), 0); sheet.paste(i, (x, 8)); x += i.width+20
sheet.crop((0, 0, x, 176)).save(root/'icon/vorschau.png')
