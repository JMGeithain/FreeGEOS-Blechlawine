/* Denkt sich die Parkplaetze von Blechlawine aus, prueft sie mit denselben
 * Regeln wie das Spiel (blregel.goh) und schreibt Blech/bllevel.goh.
 *
 *   gcc -O3 -w -o /tmp/level tools/level.c && /tmp/level > Blech/bllevel.goh
 *   /tmp/level pruefe        nur die Parkplaetze aus bllevel.goh pruefen
 *
 * Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char byte; typedef signed char sbyte;
typedef unsigned short word; typedef short sword;
#include "../Blech/blregel.goh"

static unsigned long long seed = 20261227;
static unsigned rnd(unsigned n) { seed = seed*6364136223846793005ULL+1442695040888963407ULL; return (unsigned)(seed >> 33) % n; }

typedef struct { byte d[160]; int n; } Desc;
/* lot -> Beschreibung */
static void pack(Desc *o) {
    byte *p = o->d; int i;
    *p++ = lot.cols; *p++ = lot.rows; *p++ = lot.theme; *p++ = lot.par;
    for (i = 0; i < 4; i++) { *p++ = lot.wall[i] & 255; *p++ = lot.wall[i] >> 8; }
    *p++ = lot.nBlock; for (i = 0; i < lot.nBlock; i++) *p++ = lot.bx[i] | lot.by[i] << 4;
    *p++ = lot.nCar; for (i = 0; i < lot.nCar; i++) { Car *c = &lot.car[i]; *p++ = c->x | c->y << 4; *p++ = c->dir | c->kind << 2 | c->color << 4; }
    o->n = p - o->d;
}
/* Einmal durchspielen, mess = so viele zufaellige Zuege vorweg.
 * RUECKGABE: Zuege, 0 = festgefahren */
static int play(const Desc *o, int mess, int *shunts) {
    int moves = 0, s = 0; word m, n, d, k; byte hit;
    LoadLot(o->d);
    while (mess--) {
        n = rnd(lot.nCar); d = lot.car[n].dir ^ (rnd(2)*2); if (lot.car[n].gone) continue;
        k = Scan(n, d, &hit); if (hit == G_EXIT) TakeOut(n); else if (k) Shift(n, d, k);
    }
    while (lot.left) {
        m = FindMove(rnd(lot.nCar)); if (m == NO_MOVE || ++moves > 150) return 0;
        n = m & 255; d = m >> 8; k = Scan(n, d, &hit);
        if (hit == G_EXIT) TakeOut(n); else { Shift(n, d, k); s++; }
    }
    if (shunts) *shunts = s;
    return moves ? moves : 1;
}
/* Wie viele Runden, wenn je Runde alle freien hinausfahren? *open = freie am Anfang */
static int rounds(const Desc *o, int *open) {
    int r = 0, i, k, any; byte hit, go[MAX_CARS]; word m;
    LoadLot(o->d); *open = 0;
    while (lot.left && r < 60) {
        r++; any = 0;
        for (i = 0; i < lot.nCar; i++) { go[i] = 0; if (lot.car[i].gone) continue;
            for (k = 0; k < 2; k++) { Scan(i, lot.car[i].dir ^ (k*2), &hit); if (hit == G_EXIT) go[i] = 1; } }
        for (i = 0; i < lot.nCar; i++) if (go[i]) { TakeOut(i); any++; }
        if (r == 1) *open = any;
        if (!any) { m = FindMove(0); if (m == NO_MOVE) return 0; k = Scan(m & 255, m >> 8, &hit); Shift(m & 255, m >> 8, k); }
    }
    return r;
}
/* Autos an freie Stellen setzen, bis want erreicht ist */
static void fill(int want, int longs) {
    int t, i; Car *c;
    for (t = 0; t < 900 && lot.nCar < want; t++) {
        c = &lot.car[lot.nCar]; c->dir = rnd(4); c->kind = rnd(100) < longs ? 2+rnd(2) : rnd(2); c->len = c->kind >= 2 ? 3 : 2; c->gone = 0;
        int h = !(c->dir & 1), w = h ? c->len : 1, v = h ? 1 : c->len;
        if (w > lot.cols || v > lot.rows) continue;
        c->x = rnd(lot.cols-w+1); c->y = rnd(lot.rows-v+1);
        for (i = 0; i < c->len; i++) if (grid[CELL(c->x+(h?i:0), c->y+(h?0:i))]) break;
        if (i < c->len) continue;
        MarkCar(lot.nCar, lot.nCar+1); lot.nCar++;
    }
    lot.left = lot.nCar;
}
static void colors(void) {      /* Nachbarn moeglichst verschieden */
    int i, k, x, y, t;
    for (i = 0; i < lot.nCar; i++) { int best = 0, bs = 1<<30, c0 = rnd(8);
        for (k = 0; k < 8; k++) { int c = (c0+k)&7, s = 0;
            for (t = 0; t < i; t++) if (lot.car[t].color == c) { x = abs(lot.car[t].x-lot.car[i].x); y = abs(lot.car[t].y-lot.car[i].y); s += 100/(1+x*x+y*y)+1; }
            if (s < bs) { bs = s; best = c; } }
        lot.car[i].color = best; }
}
static int bits(int v) { return __builtin_popcount(v); }

typedef struct { int c, r, cars, longs, walls, blocks, depth, shunt; } Want;
static const Want first[6] = {       /* zum Kennenlernen */
    {5,5,3,0,0,0,2,0}, {5,5,5,0,0,0,3,0}, {6,5,6,15,0,0,3,0}, {6,6,8,20,25,0,4,0}, {7,6,10,20,30,0,4,0}, {7,6,11,20,30,1,4,1} };

static double judge(const Desc *o, const Want *w, int *par) {
    int open, r, i, s, best = 999, bs = 0, m; double q;
    r = rounds(o, &open); if (!r) return -1;
    for (i = 0; i < 12; i++) { m = play(o, 0, &s); if (!m) return -1; if (m < best) best = m, bs = s; }
    for (i = m = 0; i < 8; i++) if (!play(o, 8, 0) && m++) return -1;
    *par = best;
    q = -3.0*abs(r-w->depth) - 9.0*abs(bs-w->shunt) - 1.2*open;
    LoadLot(o->d); q += 1.5*lot.nCar;
    return q;
}
static int final(Desc *o, int *par) {      /* gruendlich: so darf es ins Spiel */
    int i, m, s, bad = 0; *par = 999;
    for (i = 0; i < 1500; i++) { m = play(o, 0, &s); if (!m) return 0; if (m < *par) *par = m; }
    for (i = 0; i < 1000; i++) if (!play(o, 1+rnd(25), 0)) bad++;
    return bad <= 60;
}
static void make(int n, Desc *out) {
    Want w; int t, i, par, tp; Desc best, d; double q, bq;
    if (n < 6) w = first[n];
    else { double f = (n-6)/41.0; int wob = (n % 4 == 1) ? -1 : 0;     /* ab und zu ein leichterer */
        w.c = 7+(int)(5.4*f+.3)+wob; w.r = 6+(int)(2.9*f+.2); if (w.c > 12) w.c = 12; if (w.r > 8) w.r = 8;
        w.cars = (int)(w.c*w.r*(.27+.07*f)); if (w.cars > 34) w.cars = 34;
        w.longs = 20+15*f; w.walls = 35+20*f; w.blocks = 1+(n%3)+(int)(2.5*f); w.depth = 4+(int)(7*f)+wob; w.shunt = 1+(int)(5*f); }
again:
    bq = -1e9;
    for (t = 0; t < 400000 && bq < -1e8 || t < 30; t++) {        /* Anfang */
        memset(&lot, 0, sizeof lot); lot.cols = w.c; lot.rows = w.r; lot.theme = n/16;
        for (i = 0; i < 4; i++) { int len = i & 1 ? w.c : w.r, k; for (k = 0; k < len; k++) if ((int)rnd(100) < w.walls) lot.wall[i] |= 1<<k; }
        lot.nBlock = w.blocks; for (i = 0; i < w.blocks; i++) { lot.bx[i] = rnd(w.c); lot.by[i] = rnd(w.r); for (int k = 0; k < i; k++) if (lot.bx[k]==lot.bx[i]&&lot.by[k]==lot.by[i]) { i--; break; } }
        pack(&d); LoadLot(d.d); fill(w.cars, w.longs); pack(&d);
        q = judge(&d, &w, &tp); if (q > bq && q > -1) bq = q, best = d; else if (q > bq && q != -1) bq = q, best = d;
        if (t > 60000) goto again2;
    }
    if (0) { again2: w.cars -= 1; goto again; }
    for (t = 0; t < (n < 6 ? 1500 : 25000); t++) {               /* verbessern */
        LoadLot(best.d); int k = 1+rnd(3);
        while (k-- && lot.nCar > 2) { int v = rnd(lot.nCar); MarkCar(v, 0); lot.car[v] = lot.car[lot.nCar-1]; if (v != lot.nCar-1) MarkCar(v, v+1); lot.nCar--; }
        if (rnd(4) == 0 && w.walls) { int s = rnd(4); lot.wall[s] ^= 1<<rnd(s & 1 ? w.c : w.r); if (bits(lot.wall[s]) > (s & 1 ? w.c : w.r)*3/4) continue; }
        pack(&d); LoadLot(d.d); fill(w.cars, w.longs); pack(&d);
        q = judge(&d, &w, &tp); if (q == -1) continue;
        if (q >= bq) { bq = q; best = d; }
    }
    if (!final(&best, &par)) goto again;
    LoadLot(best.d); colors(); lot.par = par; pack(out);
}
int main(int ac, char **av) {
    enum { N = 48 }; static Desc L[N]; int i, k, o, s, r;
    if (ac > 1) {                       /* vorhandene pruefen */
        static char line[4000]; int nr = 0, bad = 0, on = 0; Desc d;
        while (fgets(line, sizeof line, stdin)) {
            char *p = line;
            if (strstr(line, "@chunk byte Lot")) { on = 1; d.n = 0; continue; }
            if (on && line[0] == '}') { on = 0; nr++;
                for (i = 0, k = 1; i < 3000; i++) if (!play(&d, 0, 0)) k = 0;
                LoadLot(d.d); if (!k) bad++, printf("Platz %d geht nicht auf!\n", nr); }
            while (on && (p = strpbrk(p, "0123456789"))) d.d[d.n++] = strtol(p, &p, 10);
        }
        printf("%d Parkplaetze geprueft, %d fehlerhaft\n", nr, bad); return bad != 0;
    }
    printf("/***********************************************************************\n *\n *  PROJEKT:   Blechlawine 1.0 fuer FreeGEOS\n"
        " *  DATEI:     bllevel.goh  -  die Parkplaetze\n *\n *  ERZEUGT von tools/level.c - nicht von Hand aendern.\n"
        " *  Aufbau der Daten: siehe LoadLot in blregel.goh.\n *\n ***********************************************************************/\n\n"
        "#define NUM_LEVELS  %d\n\n@start Levels, data;\n\n", N);
    for (i = 0; i < N; i++) {
        make(i, &L[i]); r = rounds(&L[i], &o); play(&L[i], 0, &s); LoadLot(L[i].d);
        fprintf(stderr, "%2d: %dx%d %2d Autos, Vorgabe %2d, frei %2d, Runden %2d\n", i+1, lot.cols, lot.rows, lot.nCar, lot.par, o, r);
        printf("@chunk byte Lot%d[] = {\n    ", i+1);
        for (k = 0; k < L[i].n; k++) printf("%d%s", L[i].d[k], k == L[i].n-1 ? "\n" : k % 20 == 19 ? ",\n    " : ",");
        printf("};\n"); fflush(stdout);
    }
    printf("\n@end Levels;\n\nstatic const optr levelTab[NUM_LEVELS] = {\n");
    for (i = 0; i < N; i++) printf("%s@Lot%d%s", i % 8 ? " " : "    ", i+1, i == N-1 ? "\n};\n" : i % 8 == 7 ? ",\n" : ",");
    return 0;
}
