/* Rechnet die Autos von Blechlawine aus kleinen Raummodellen (Abstands-
 * funktionen, "ray marching") und gibt sie an make_sprites.py weiter.
 *
 * Blick schraeg von vorn oben: Der Boden bleibt unverkuerzt, Hoehe verschiebt
 * nach oben (Faktor TILT). So passen Autos in jeder Richtung auf das Raster.
 * Licht ohne Seitenanteil, darum genuegen die Richtungen von Nord ueber Ost
 * nach Sued; der Rest entsteht im Spiel durch Spiegeln.
 *
 * Aufruf: autos FELD   (Groesse eines Feldes in Punkten)
 * Ausgabe: je Bild "Name w h ax ay\n", dann w*h Worte Farbe, -1 = frei
 * Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define TILT .62f
#define SS 5
enum { ASPH=1, RED=2, YELLOW=4, WHITE=8, BARK=9, GLASS=10, PAINT=12, GRAY=0 };
typedef struct { float x, y, z; } V;
static float mx(float a, float b) { return a > b ? a : b; } static float mn(float a, float b) { return a < b ? a : b; }
/* gerundeter Kasten, Mitte c, halbe Masse b, Rundung r */
static float box(V p, float cx, float cy, float cz, float bx, float by, float bz, float r) {
    float x = fabsf(p.x-cx)-bx+r, y = fabsf(p.y-cy)-by+r, z = fabsf(p.z-cz)-bz+r;
    return sqrtf(mx(x,0)*mx(x,0)+mx(y,0)*mx(y,0)+mx(z,0)*mx(z,0))+mn(mx(x,mx(y,z)),0)-r;
}
static float wheel(V p, float cx, float cy, float r, float w) {
    float d = sqrtf((p.x-cx)*(p.x-cx)+(p.z-r)*(p.z-r))-r, h = fabsf(fabsf(p.y)-cy)-w;
    return mn(mx(d,h),0)+sqrtf(mx(d,0)*mx(d,0)+mx(h,0)*mx(h,0))-.015f;
}
static float smin(float a, float b, float k) { float h = mx(k-fabsf(a-b),0)/k; return mn(a,b)-h*h*k*.25f; }
static int kind;
/* Kuppel: Kasten, der nach oben schmaler wird */
static float cab(V p, float cx, float hx, float hy, float z0, float h, float in, float r) {
    float t = (p.z-z0)/h; if (t < 0) t = 0; if (t > 1) t = 1; float s = 1-in*t; V q = p; q.x = cx+(p.x-cx)/s; q.y = p.y/s;
    return box(q, cx, 0, z0+h/2, hx, hy, h/2, r)*.72f;
}
/* vorn ist +x. mat bekommt das Material */
static float scene(V p, int *mat) {
    float d, e, b; int m = PAINT; float ay = fabsf(p.y);
#define ADD(f, k) { e = (f); if (e < d) { d = e; m = (k); } }
    if (kind == 0) {                                /* Kugelauto */
        b = box(p, 0,0,.25f, .84f,.37f,.15f, .14f); d = smin(b, cab(p, -.1f, .50f,.335f, .33f,.30f, .26f, .13f), .10f);
        { V w = p; e = cab(w, -.1f, .515f,.352f, .37f,.215f, .24f, .06f); if (p.z > .40f && p.z < .585f && e < d+.012f) m = GLASS;
          if (m == GLASS && fabsf(p.x+.12f) < .035f && ay > .2f) m = PAINT; if (m == GLASS && ay > .235f && fabsf(p.x) > .3f) m = PAINT; }
        ADD(wheel(p, .50f,.33f,.15f,.05f), ASPH) ADD(wheel(p, -.50f,.33f,.15f,.05f), ASPH)
        ADD(box(p, .80f,0,.17f, .06f,.33f,.045f,.03f), GRAY) ADD(box(p, -.80f,0,.17f, .06f,.33f,.045f,.03f), GRAY)
        ADD(sqrtf((p.x-.77f)*(p.x-.77f)+(ay-.23f)*(ay-.23f)+(p.z-.31f)*(p.z-.31f))-.085f, YELLOW)
        ADD(box(p, -.80f,p.y>0?.25f:-.25f,.30f, .055f,.07f,.05f,.03f), RED)
    } else if (kind == 1) {                         /* Kombi mit Dachgepaecktraeger */
        b = box(p, 0,0,.26f, .88f,.38f,.16f, .09f); d = smin(b, cab(p, -.22f, .60f,.35f, .36f,.27f, .15f, .08f), .05f);
        e = cab(p, -.22f, .62f,.368f, .41f,.185f, .15f, .04f); if (p.z > .43f && p.z < .575f && e < d+.014f) m = GLASS;
        if (m == GLASS && (fabsf(p.x+.05f) < .03f || fabsf(p.x+.47f) < .03f) && ay > .24f) m = PAINT; if (m == GLASS && ay > .27f && (p.x > .27f || p.x < -.72f)) m = PAINT;
        if (m == PAINT && p.z < .22f && ay > .3f) m = WHITE;
        ADD(box(p, -.25f,p.y>0?.21f:-.21f,.655f, .42f,.02f,.02f,.01f), GRAY) ADD(box(p, -.05f,0,.655f, .02f,.23f,.02f,.01f), GRAY) ADD(box(p, -.45f,0,.655f, .02f,.23f,.02f,.01f), GRAY)
        ADD(wheel(p, .54f,.34f,.16f,.05f), ASPH) ADD(wheel(p, -.54f,.34f,.16f,.05f), ASPH)
        ADD(box(p, .86f,0,.17f, .05f,.34f,.045f,.03f), GRAY) ADD(box(p, -.86f,0,.17f, .05f,.34f,.045f,.03f), GRAY)
        ADD(box(p, .855f,p.y>0?.26f:-.26f,.31f, .04f,.08f,.055f,.03f), YELLOW) ADD(box(p, -.865f,p.y>0?.31f:-.31f,.36f, .03f,.045f,.09f,.02f), RED)
    } else if (kind == 2) {                         /* Bus */
        d = box(p, 0,0,.42f, 1.36f,.39f,.33f, .10f);
        if (p.z > .43f && p.z < .63f) { float q = p.x+1.4f; q -= .36f*floorf(q/.36f); if (ay > .34f && fabsf(p.x) < 1.24f && q > .05f) m = GLASS; if (ay < .32f && fabsf(p.x) > 1.28f) m = GLASS; }
        if (p.z > .66f || (p.z < .37f && p.z > .29f)) m = WHITE; if (p.z > .70f && ay < .20f && fabsf(p.x) < 1.15f) m = PAINT;
        ADD(box(p, .55f,0,.76f, .20f,.15f,.03f,.02f), GRAY) ADD(box(p, -.55f,0,.76f, .20f,.15f,.03f,.02f), GRAY)
        ADD(wheel(p, .86f,.35f,.17f,.05f), ASPH) ADD(wheel(p, -.86f,.35f,.17f,.05f), ASPH)
        ADD(box(p, 1.35f,0,.17f, .04f,.36f,.045f,.03f), GRAY) ADD(box(p, -1.35f,0,.17f, .04f,.36f,.045f,.03f), GRAY)
        ADD(box(p, 1.35f,p.y>0?.27f:-.27f,.31f, .035f,.07f,.05f,.03f), YELLOW) ADD(box(p, -1.35f,p.y>0?.29f:-.29f,.31f, .03f,.05f,.06f,.02f), RED)
    } else {                                        /* Laster mit Baumstaemmen */
        d = smin(box(p, .98f,0,.40f, .38f,.38f,.30f, .11f), box(p, 1.0f,0,.24f, .40f,.38f,.14f,.07f), .04f);
        if (p.z > .43f && p.z < .62f) { if (p.x > 1.2f && ay < .33f) m = GLASS; if (ay > .33f && p.x > .82f && p.x < 1.2f) m = GLASS; if (p.x < .66f && ay < .25f) m = GLASS; }
        ADD(box(p, -.38f,0,.24f, .98f,.38f,.07f,.03f), PAINT)
        ADD(box(p, -.38f,0,.25f, .94f,.34f,.075f,.02f), GRAY)
        { int k; for (k = -1; k <= 1; k++) ADD(mx(sqrtf((p.y-k*.23f)*(p.y-k*.23f)+(p.z-.43f)*(p.z-.43f))-.125f, fabsf(p.x+.38f)-.90f), BARK)
          for (k = 0; k < 2; k++) ADD(mx(sqrtf((p.y+.115f-k*.23f)*(p.y+.115f-k*.23f)+(p.z-.62f)*(p.z-.62f))-.12f, fabsf(p.x+.38f)-.86f), BARK) }
        if (m == BARK && (p.x > .50f || p.x < -1.22f)) m = 100;     /* Schnittflaeche */
        ADD(box(p, .10f,0,.40f, .025f,.39f,.18f,.02f), GRAY) ADD(box(p, -.86f,0,.40f, .025f,.39f,.18f,.02f), GRAY)
        ADD(wheel(p, .92f,.34f,.17f,.05f), ASPH) ADD(wheel(p, -.50f,.34f,.17f,.05f), ASPH) ADD(wheel(p, -.92f,.34f,.17f,.05f), ASPH)
        ADD(box(p, 1.37f,0,.17f, .04f,.36f,.045f,.03f), GRAY)
        ADD(box(p, 1.36f,p.y>0?.27f:-.27f,.31f, .035f,.07f,.05f,.03f), YELLOW) ADD(box(p, -1.36f,p.y>0?.29f:-.29f,.22f, .03f,.06f,.05f,.02f), RED)
    }
    if (m == ASPH) { float cx = p.x > 0 ? (kind==0?.50f:kind==1?.54f:kind==2?.86f:.92f) : (kind==0?-.50f:kind==1?-.54f:kind==2?-.86f:(p.x>-.71f?-.50f:-.92f)); float r = kind ? .165f : .15f;
        if (ay > .36f && (p.x-cx)*(p.x-cx)+(p.z-r)*(p.z-r) < .0065f) m = GRAY; }
    *mat = m; return d;
}
int main(int ac, char **av) {
    int c = atoi(av[1]), n, w, h, ax, ay, x, y, i, j;
    for (kind = 0; kind < 4; kind++) for (n = 0; n <= 12; n++) {
        float a = (-90+15*n)*M_PI/180, cs = cosf(a), sn = sinf(a);
        w = (kind < 2 ? 2.3f : 3.1f)*c; h = (kind < 2 ? 2.6f : 3.5f)*c; w |= 1; ax = w/2; ay = h*.58f;
        printf("CAR%d_%d %d %d %d %d\n", kind, n, w, h, ax, ay);
        short *o = malloc(w*h*2);
        for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
            int cnt[16] = {0}, tot = 0; float sum[16] = {0};
            for (j = 0; j < SS; j++) for (i = 0; i < SS; i++) {
                float sx = (x-ax+(i+.5f)/SS)/c, sy = (y-ay+(j+.5f)/SS)/c, t = 0, d; int m = 0, k; V p, q, g;
                float L = sqrtf(1+TILT*TILT), dy = -TILT/L, dz = -1/L; float z0 = 1.0f;
                /* Welt: x rechts, y nach vorn (unten im Bild), z hoch */
                for (k = 0; k < 90; k++) {
                    float X = sx, Y = sy+TILT*z0+dy*t, Z = z0+dz*t;
                    p.x = X*cs+Y*sn; p.y = -X*sn+Y*cs; p.z = Z; d = scene(p, &m); if (d < .002f || Z < 0) break; t += d*.9f; }
                if (z0+dz*t < 0 || k == 90) continue;
                { int z; float e = .004f; q = p; q.x += e; g.x = scene(q,&z)-d; q = p; q.y += e; g.y = scene(q,&z)-d; q = p; q.z += e; g.z = scene(q,&z)-d; }
                { float l = 1/sqrtf(g.x*g.x+g.y*g.y+g.z*g.z+1e-12f); float ny = (g.x*sn+g.y*cs)*l, nx = (g.x*cs-g.y*sn)*l, nz = g.z*l; float lam = mx(0, ny*.42f+nz*.907f), s; int r = m;
                  float hy = .42f+TILT/L, hz = .907f+1/L, hl = sqrtf(hy*hy+hz*hz), sp = powf(mx(0,(ny*hy+nz*hz)/hl), 40);
                  s = 2.4f+8.0f*lam+2.6f*sp; (void) nx;
                  if (m == GLASS) s = 3.5f+7*powf(mx(0,ny),1.5f)+5*powf(nz,3);
                  else if (m == ASPH) { r = GRAY; s = 1.2f+2.2f*lam; } else if (m == GRAY) s = 4+7*lam; else if (m == YELLOW) s = 9+6*lam; else if (m == WHITE) s = 5+9*lam;
                  else if (m == RED) s = 5+5*lam; else if (m == BARK) { s = 3+7*lam; if (sinf(p.x*31+p.y*50) > .72f) s -= 1.6f; }
                  else if (m == 100) { r = BARK; s = 11+3*lam; }
                  if (p.z < .13f && m != ASPH) s -= 1.5f;
                  cnt[r]++; sum[r] += s; tot++; }
            }
            { int b = 0, k; for (k = 1; k < 16; k++) if (cnt[k] > cnt[b]) b = k; k = -1;
              if (tot*2 >= SS*SS) { float s = sum[b]/cnt[b]+.5f; k = b*16+(s < 0 ? 0 : s > 15 ? 15 : (int)s); } o[y*w+x] = k; }
        }
        /* dunkler Umriss */
        short *u = malloc(w*h*2);
        for (y = 0; y < h; y++) for (x = 0; x < w; x++) { int v = o[y*w+x], e = 0;
            if (v >= 0) { e = !x || !y || x == w-1 || y == h-1 || o[y*w+x-1] < 0 || o[y*w+x+1] < 0 || o[y*w-w+x] < 0 || o[y*w+w+x] < 0; if (e) v = (v >> 4) == PAINT ? PAINT*16+1 : 1; } u[y*w+x] = v; }
        fwrite(u, 2, w*h, stdout); free(o); free(u);
    }
    return 0;
}
