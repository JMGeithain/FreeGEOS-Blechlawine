/***********************************************************************
 *
 *  PROJEKT:   Blechlawine 1.0 fuer FreeGEOS
 *  DATEI:     blasm.h  -  kleine Assembler-Funktionen fuer Watcom
 *
 *  Sie fuellen und kopieren Speicher wortweise. Beim Zusammensetzen der
 *  Bilder steckt fast die ganze Rechenzeit in diesen Funktionen. Dazu
 *  kommt Mul14, die Multiplikation mit einem Sinus.
 *
 ***********************************************************************/

/* n Bytes ab d fuellen: abwechselnd unteres und oberes Byte von pair */
extern void FillPair(byte *d, word pair, word n);
#pragma aux FillPair =          \
    "shr cx,1"                  \
    "rep stosw"                 \
    "adc cx,cx"                 \
    "rep stosb"                 \
    parm [es di] [ax] [cx]      \
    modify exact [cx di];

/* n Bytes von s nach d kopieren, vorwaerts */
extern void CopyFwd(byte *d, const byte *s, word n);
#pragma aux CopyFwd =           \
    "push ds"                   \
    "mov ds,dx"                 \
    "shr cx,1"                  \
    "rep movsw"                 \
    "adc cx,cx"                 \
    "rep movsb"                 \
    "pop ds"                    \
    parm [es di] [dx si] [cx]   \
    modify exact [cx si di];

/* n Bytes ab d durch eine Tabelle mit 256 Eintraegen schicken (Schatten
 * und Leuchten) */
extern void MapBytes(byte *d, const byte *tab, word n);
#pragma aux MapBytes =          \
    "push ds"                   \
    "mov ds,dx"                 \
    "next: mov al,es:[di]"      \
    "xlatb"                     \
    "stosb"                     \
    "loop next"                 \
    "pop ds"                    \
    parm [es di] [dx bx] [cx]   \
    modify exact [ax cx di];

/* n Punkte eines Autos von s nach d kopieren. Steht ein Punkt in der Reihe
 * 12 der Palette (Lack), kommt add dazu: das ergibt die Wagenfarbe.
 * dir = 1 vorwaerts, 0xffff rueckwaerts (gespiegelte Bilder) */
extern void CopyPaint(byte *d, const byte *s, word n, word add, word dir);
#pragma aux CopyPaint =         \
    "push ds"                   \
    "mov ds,dx"                 \
    "mov dx,ax"                 \
    "next: lodsb"               \
    "mov ah,al"                 \
    "and ah,0f0h"               \
    "cmp ah,0c0h"               \
    "jne same"                  \
    "add al,bl"                 \
    "same: mov es:[di],al"      \
    "add di,dx"                 \
    "loop next"                 \
    "pop ds"                    \
    parm [es di] [dx si] [cx] [bx] [ax] \
    modify exact [ax cx dx si di];

/* a * b / 16384, also mal einem Sinus aus blmal.goh */
extern sword Mul14(sword a, sword b);
#pragma aux Mul14 =             \
    "imul dx"                   \
    "shl ax,1"                  \
    "rcl dx,1"                  \
    "shl ax,1"                  \
    "rcl dx,1"                  \
    parm [ax] [dx]              \
    value [dx]                  \
    modify exact [ax dx];
