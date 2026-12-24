# -*- coding: utf-8 -*-
"""
Baut aus tools/gutschein-vorlage.html die fertige Datei tools/gutschein.html.

Aufruf aus dem Projektordner:
    python3 tools/gutschein-bauen.py

Was dabei passiert: Schriften und Logo wandern als base64 in die Datei
hinein. Danach ist gutschein.html in sich geschlossen und laesst sich per
Doppelklick oeffnen, weitergeben oder sich selbst mailen — ohne dass
Schriften oder Logo verlorengehen.

Warum ueberhaupt zwei Dateien: Mit base64 drin ist die Datei rund 200 KB
Zeichensalat und von Hand nicht mehr zu aendern. Geaendert wird deshalb
immer gutschein-vorlage.html, gutschein.html entsteht daraus neu.
Dasselbe Prinzip wie build.py im Projekt eltwistoacademy Business.

Gebraucht wird nur Python selbst, keine Zusatzpakete.
"""

import base64
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
QUELLE = os.path.join(HIER, "gutschein-vorlage.html")
ZIEL = os.path.join(HIER, "gutschein.html")

# Was ersetzt wird: der Pfad, wie er in der Vorlage steht, und der
# zugehoerige MIME-Typ. Kommt eine Schrift dazu, hier eintragen.
EINBETTEN = [
    ("../assets/fonts/bricolage-grotesque-400-800-latin.woff2", "font/woff2"),
    ("../assets/fonts/inter-400-700-latin.woff2", "font/woff2"),
    ("../assets/fonts/space-mono-700-latin.woff2", "font/woff2"),
    ("../assets/logo.png", "image/png"),
]


def datenadresse(pfad, mime):
    with open(pfad, "rb") as f:
        roh = f.read()
    return "data:%s;base64,%s" % (mime, base64.b64encode(roh).decode("ascii")), len(roh)


def bauen():
    if not os.path.exists(QUELLE):
        sys.exit("Fehlt: %s" % QUELLE)

    with open(QUELLE, "r", encoding="utf-8") as f:
        html = f.read()

    gesamt = 0
    for rel, mime in EINBETTEN:
        pfad = os.path.normpath(os.path.join(HIER, rel))
        if not os.path.exists(pfad):
            sys.exit("Fehlt: %s" % pfad)
        if rel not in html:
            sys.exit("Kommt in der Vorlage nicht vor: %s" % rel)
        adresse, groesse = datenadresse(pfad, mime)
        html = html.replace(rel, adresse)
        gesamt += groesse
        print("  eingebettet: %-58s %6.1f KB" % (os.path.basename(pfad), groesse / 1024.0))

    # Der Hinweis auf die Schriften aus ../assets gilt in der fertigen
    # Datei nicht mehr — dort stecken sie ja drin.
    html = html.replace(
        "  Die Schriften werden aus ../assets/fonts geladen. Verschiebt man\n"
        "  die Datei aus dem tools-Ordner heraus, greift die Ersatzschrift —\n"
        "  der Gutschein sieht dann etwas anders aus, bleibt aber heil.",
        "  ACHTUNG: Diese Datei ist erzeugt. Nicht von Hand aendern —\n"
        "  beim naechsten Bauen ist alles wieder weg. Geaendert wird\n"
        "  gutschein-vorlage.html, danach: python3 tools/gutschein-bauen.py\n\n"
        "  Schriften und Logo stecken als base64 mit drin. Die Datei\n"
        "  funktioniert deshalb ueberall — auch per Doppelklick oder\n"
        "  an eine Mail gehaengt.")

    with open(ZIEL, "w", encoding="utf-8") as f:
        f.write(html)

    print("\ngeschrieben: %s" % ZIEL)
    print("Groesse: %.1f KB (davon %.1f KB Schriften und Logo)"
          % (os.path.getsize(ZIEL) / 1024.0, gesamt / 1024.0))


if __name__ == "__main__":
    bauen()
