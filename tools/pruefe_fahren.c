/* Laesst auf allen Parkplaetzen die Autos hinausfahren, mit derselben
 * Verkehrsregelung wie im Spiel (blregel.goh, blfahr.goh), und prueft, dass
 * niemand steckenbleibt und keine zwei Autos auf der Strasse ineinander
 * fahren.
 *
 *   gcc -O2 -w -o /tmp/fahren tools/pruefe_fahren.c -lm && /tmp/fahren < Blech/bllevel.goh
 *
 * Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned char byte; typedef signed char sbyte; typedef unsigned short word, Boolean; typedef short sword; typedef unsigned dword; typedef int sdword;
#define TRUE 1
#define FALSE 0
#include "../Blech/blregel.goh"
#define UNIT 256
#define ROAD_D 280
#define ROAD_W 205
#define ROAD_R 330
#define BAR_Y (-590)
#define BAR_OPEN 9000
#define ABOVE 760
enum { CS_PARK, CS_SLIDE, CS_LEAVE, CS_WAIT, CS_MERGE, CS_TURN, CS_ROAD, CS_GONE };
enum { EMO_ANGRY, EMO_HORN }; enum { SND_BUMP, SND_THUD, SND_PLOP };
typedef struct { byte st, dir, back, soft; word ang; sword x, y, v, tx, ty, s, t, s1, x0, y0, x1, y1, x2, y2; word a0; sword da; byte shake, shakeDir, power, drop, emo, emoT, bump; } Drive;
static Drive drv[MAX_CARS]; static struct { sword up; Boolean moved; } bar;
static unsigned long long seed = 1; static word Rnd(word n) { seed = seed*6364136223846793005ULL+1442695040888963407ULL; return (seed >> 33) % n; }
static sword Sin(word a) { return (sword) lrint(16384*sin(a*M_PI/32768)); }
#define Cos(a) Sin((word)((a)+0x4000))
#define Mul14(a, b) ((sword)(((int)(a)*(b)) >> 14))
static sword Ease(sword t, sword d) { return t >= d ? 256 : 128-(Cos((word)(32768L*t/d)) >> 7); }
static int passed; static void Bang(sword x, sword y) {} static void PuffAt(sword x, sword y) {} static void Passed(word n) { passed++; } static void Snd(word s) {} static void SndSoft(word s) {}
#include "../Blech/blfahr.goh"
/* Mitten dreier Kreise je Auto: Abstand zweier Autos */
static double gap(int a, int b) {
    double best = 1e9; int i, k;
    for (i = -2; i <= 2; i++) for (k = -2; k <= 2; k++) {
        double la = (HLEN(a)-95)*i/2., lb = (HLEN(b)-95)*k/2., aa = drv[a].ang*M_PI/32768, ab = drv[b].ang*M_PI/32768;
        double d = hypot(drv[a].x+la*cos(aa)-drv[b].x-lb*cos(ab), drv[a].y+la*sin(aa)-drv[b].y-lb*sin(ab)); if (d < best) best = d; }
    return best-190;
}
int main(int ac, char **av) {       /* mit Argument: jede Annaeherung melden */
    static char line[4000]; byte d[200], hit; int n = 0, on = 0, nr = 0, bad = 0, i, k, run, steps, max = 0; double tight = 1e9; word m;
    while (fgets(line, sizeof line, stdin)) {
        char *p = line;
        if (strstr(line, "@chunk byte Lot")) { on = 1; n = 0; continue; }
        while (on && line[0] != '}' && (p = strpbrk(p, "0123456789"))) d[n++] = strtol(p, &p, 10);
        if (!on || line[0] != '}') continue;
        on = 0; nr++;
        for (run = 0; run < 40; run++) {
            LoadLot(d); memset(drv, 0, sizeof drv); for (i = 0; i < lot.nCar; i++) ParkCar(i);
            SetRoad(ABOVE); bar.up = 0; passed = 0; m = NO_MOVE;
            for (steps = 0; steps < 20000 && !AllGone(); steps++) {
                for (i = 0; i < lot.nCar; i++) StepCar(i); StepBar();
                if (m == NO_MOVE && lot.left && Rnd(run % 4 * 8 + 1) == 0) m = FindMove(Rnd(lot.nCar));
                if (m != NO_MOVE) { i = m & 255; k = Scan(i, m >> 8, &hit);
                    if (drv[i].st == CS_PARK && LaneClear(i, m >> 8, k)) { if (hit == G_EXIT) TakeOut(i); else Shift(i, m >> 8, k); StartCar(i, m >> 8, hit == G_EXIT); m = NO_MOVE; } }
                for (i = 0; i < lot.nCar; i++) for (k = 0; k < i; k++) { if (drv[i].st == CS_GONE || drv[k].st == CS_GONE || (drv[i].st < CS_MERGE && drv[k].st < CS_MERGE)) continue;
                    double g = gap(i, k); if (g < tight) { tight = g; if (ac > 1) fprintf(stderr, "Platz %d Schritt %d: Autos %d(%d) %d(%d) Abstand %.0f, s %d v %d (%d,%d) und s %d v %d (%d,%d), Kreuzung %d\n", nr, steps, i, drv[i].st, k, drv[k].st, g, drv[i].s, drv[i].v, drv[i].x, drv[i].y, drv[k].s, drv[k].v, drv[k].x, drv[k].y, sPathJ); } }
            }
            if (!AllGone() || passed != lot.nCar) { bad++; printf("Platz %d: Stau!\n", nr); }
            if (steps > max) max = steps;
        }
    }
    printf("%d Parkplaetze je 40-mal geraeumt, %d Staus, laengste Fahrt %d s, engster Abstand %.0f (256 = ein Feld)\n", nr, bad, max/30, tight);
    return bad != 0;
}
