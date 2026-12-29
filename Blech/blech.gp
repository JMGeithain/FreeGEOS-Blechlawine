##############################################################################
#
#  PROJEKT:   Blechlawine 1.0.2 fuer FreeGEOS
#  DATEI:     blech.gp  -  Geode-Parameter fuer den GLUE-Linker
#
##############################################################################

name     blech.app
longname "Blechlawine"

# Kennung BLEC mit eigener Hersteller-ID 16506 (Programm und Icon)
tokenchars "BLEC"
tokenid    16506

type   appl, process, single
class  BLProcessClass
appobj BLApp

heapspace 9000
stack     4000

library geos
library ui
library ansic
library sound

resource AppResource  ui-object
resource Interface    ui-object
# Das Spielfeld laeuft im UI-Thread; der Prozess-Thread spielt die Klaenge.
resource Content      ui-object
resource ICONRESOURCE ui-object
resource StringsUI    lmem read-only shared
# Die Parkplaetze, erzeugt von tools/level.c
resource Levels       lmem read-only shared
# Bilder, erzeugt von tools/make_sprites.py (Namen siehe blsprite.goh).
# Die Zeilen zwischen den Marken schreibt das Werkzeug selbst.
# >>> Bilder
resource Spr000       lmem read-only shared
resource Spr001       lmem read-only shared
resource Spr002       lmem read-only shared
resource Spr003       lmem read-only shared
resource Spr004       lmem read-only shared
resource Spr005       lmem read-only shared
resource Spr006       lmem read-only shared
resource Spr007       lmem read-only shared
resource Spr008       lmem read-only shared
resource Spr009       lmem read-only shared
resource Spr010       lmem read-only shared
resource Spr011       lmem read-only shared
resource Spr012       lmem read-only shared
resource Spr013       lmem read-only shared
resource Spr014       lmem read-only shared
resource Spr015       lmem read-only shared
resource Spr100       lmem read-only shared
resource Spr101       lmem read-only shared
resource Spr102       lmem read-only shared
resource Spr103       lmem read-only shared
resource Spr104       lmem read-only shared
resource Spr105       lmem read-only shared
resource Spr106       lmem read-only shared
resource Spr107       lmem read-only shared
resource Spr108       lmem read-only shared
resource Spr109       lmem read-only shared
resource Spr110       lmem read-only shared
resource Spr111       lmem read-only shared
resource Spr112       lmem read-only shared
resource Spr113       lmem read-only shared
resource Spr114       lmem read-only shared
resource Spr115       lmem read-only shared
resource Spr116       lmem read-only shared
resource Spr117       lmem read-only shared
resource Spr118       lmem read-only shared
resource Spr119       lmem read-only shared
resource Spr200       lmem read-only shared
resource Spr201       lmem read-only shared
resource Spr202       lmem read-only shared
resource Spr203       lmem read-only shared
resource Spr204       lmem read-only shared
resource Spr205       lmem read-only shared
resource Spr206       lmem read-only shared
resource Spr207       lmem read-only shared
resource Spr208       lmem read-only shared
resource Spr209       lmem read-only shared
resource Spr210       lmem read-only shared
resource Spr211       lmem read-only shared
resource Spr212       lmem read-only shared
resource Spr213       lmem read-only shared
resource Spr214       lmem read-only shared
resource Spr215       lmem read-only shared
resource Spr216       lmem read-only shared
resource Spr217       lmem read-only shared
resource Spr218       lmem read-only shared
resource Spr219       lmem read-only shared
resource Spr220       lmem read-only shared
resource Spr221       lmem read-only shared
resource Spr222       lmem read-only shared
resource Spr223       lmem read-only shared
resource Spr224       lmem read-only shared
resource Spr225       lmem read-only shared
resource Spr226       lmem read-only shared
resource Spr227       lmem read-only shared
resource Spr300       lmem read-only shared
resource Spr301       lmem read-only shared
resource Spr302       lmem read-only shared
resource Spr303       lmem read-only shared
resource Spr304       lmem read-only shared
resource Spr305       lmem read-only shared
resource Spr306       lmem read-only shared
resource Spr307       lmem read-only shared
resource Spr308       lmem read-only shared
resource Spr309       lmem read-only shared
resource Spr310       lmem read-only shared
resource Spr311       lmem read-only shared
resource Spr312       lmem read-only shared
resource Spr313       lmem read-only shared
resource Spr314       lmem read-only shared
resource Spr315       lmem read-only shared
resource Spr316       lmem read-only shared
resource Spr317       lmem read-only shared
resource Spr318       lmem read-only shared
resource Spr319       lmem read-only shared
resource Spr320       lmem read-only shared
resource Spr321       lmem read-only shared
resource Spr322       lmem read-only shared
resource Spr323       lmem read-only shared
resource Spr324       lmem read-only shared
resource Spr325       lmem read-only shared
resource Spr326       lmem read-only shared
resource Spr327       lmem read-only shared
resource Spr328       lmem read-only shared
resource Spr329       lmem read-only shared
resource Spr330       lmem read-only shared
resource Spr331       lmem read-only shared
resource Spr332       lmem read-only shared
resource Spr333       lmem read-only shared
resource Spr334       lmem read-only shared
resource Spr335       lmem read-only shared
resource Spr336       lmem read-only shared
resource Spr337       lmem read-only shared
resource Spr338       lmem read-only shared
resource Spr339       lmem read-only shared
resource Spr340       lmem read-only shared
resource Spr341       lmem read-only shared
resource Spr342       lmem read-only shared
resource Spr343       lmem read-only shared
resource SprTexGrass  lmem read-only shared
resource SprTexSand   lmem read-only shared
resource SprTexRoad   lmem read-only shared
# <<< Bilder
resource DatCode      code read-only shared
resource RuleCode     code read-only shared
resource CarCode      code read-only shared
resource LandCode     code read-only shared
resource DrawCode     code read-only shared
resource HudCode      code read-only shared
resource MoveCode     code read-only shared
resource LogicCode    code read-only shared

export BLContentClass
export BLFieldClass
