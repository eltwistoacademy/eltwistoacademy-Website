# -*- coding: utf-8 -*-
"""
Erzeugt tools/widerrufsbelehrung.pdf zum Anhaengen an die Rechnungs-Mail.

Aufruf aus dem Projektordner:
    python3 tools/widerrufsbelehrung-pdf.py

Gebraucht wird nur Python selbst. Kein reportlab: das verlangt Python
3.10+, auf diesem Rechner laeuft 3.9. Das PDF wird deshalb von Hand
geschrieben, genau wie js/pdf.js im Projekt eltwistoacademy Business.

Was reinkommt: NUR Baustein A (Widerrufsbelehrung) und Baustein B
(Muster-Widerrufsformular) aus widerrufsbelehrung.txt. Die Bausteine C
und D und alle Hinweise sind Notizen an Marco und haben im Dokument
fuer den Kunden nichts zu suchen.

Einzige Pflegestelle bleibt damit widerrufsbelehrung.txt. Aendert sich
dort ein Satz, hier nur neu bauen - nichts doppelt pflegen.

Schrift: Helvetica, in jedem PDF-Betrachter vorhanden, muss also nicht
eingebettet werden. Umlaute und das Paragrafzeichen gehen ueber
WinAnsiEncoding, deshalb wird der Text nach cp1252 kodiert.
"""

import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.join(HIER, "widerrufsbelehrung.txt")
ZIEL = os.path.join(HIER, "widerrufsbelehrung.pdf")

# --------------------------------------------------------------- Seite
SEITE_B, SEITE_H = 595.28, 841.89          # A4 in Punkt
RAND = 56.0                                # rundum, etwa 20 mm
BREITE = SEITE_B - 2 * RAND
UNTEN = 72.0                               # wo der Text aufhoert

FLIESS, FLIESS_H = 10.0, 14.5              # Schriftgrad und Zeilenabstand
H1, H1_H = 17.0, 24.0
H2, H2_H = 11.5, 17.0
FUSS = 7.5

# Zeilen, die als Ueberschrift gesetzt werden. Alles andere ist Fliesstext.
GROSS = ("Widerrufsbelehrung", "Muster-Widerrufsformular")
KLEIN = ("Widerrufsrecht", "Folgen des Widerrufs")
# Vor dieser Zeile faengt eine neue Seite an.
UMBRUCH_VOR = "Muster-Widerrufsformular"

FUSSZEILE = ("eltwistoacademy \xb7 Marco Ranaldi \xb7 Wiesbadener Stra\xdfe 50C, "
             "14197 Berlin \xb7 eltwisto.marco@gmail.com")

# ------------------------------------------------- Zeichenbreiten
# Standardwerte der Helvetica aus den Adobe-Metriken, in 1/1000 Punkt.
# Nur damit laesst sich ausrechnen, wo eine Zeile umbrechen muss.
_N = ("278 278 355 556 556 889 667 191 333 333 389 584 278 333 278 278 "
      "556 556 556 556 556 556 556 556 556 556 278 278 584 584 584 556 "
      "1015 667 667 722 722 667 611 778 722 278 500 667 556 833 722 778 "
      "667 778 722 667 611 722 667 944 667 667 611 278 278 278 469 556 "
      "333 556 556 500 556 556 278 556 556 222 222 500 222 833 556 556 "
      "556 556 333 500 278 556 500 722 500 500 500 334 260 334 584")
_F = ("278 333 474 556 556 889 722 238 333 333 389 584 278 333 278 278 "
      "556 556 556 556 556 556 556 556 556 556 333 333 584 584 584 611 "
      "975 722 722 722 722 667 611 778 722 278 556 722 611 833 722 778 "
      "667 778 722 667 611 722 667 944 667 667 611 333 278 333 584 556 "
      "333 556 611 556 611 556 333 611 611 278 278 556 278 889 611 611 "
      "611 611 389 556 333 611 556 778 556 556 500 389 280 389 584")


def _tabelle(roh):
    """Breiten fuer die Zeichen 32 bis 126, dazu was wir sonst brauchen."""
    werte = [int(x) for x in roh.split()]
    t = {}
    for i, w in enumerate(werte):
        t[chr(32 + i)] = w
    # Umlaute und Sonderzeichen erben die Breite ihres Grundbuchstabens.
    for zeichen, vorbild in (("\xe4", "a"), ("\xf6", "o"), ("\xfc", "u"),
                             ("\xc4", "A"), ("\xd6", "O"), ("\xdc", "U"),
                             ("\xdf", "B"), ("\xa7", "S"), ("\xb7", "."),
                             ("\u2013", "n"), ("\u2014", "m"),
                             ("\u201e", "'"), ("\u201c", "'"),
                             ("\u20ac", "0")):
        t[zeichen] = t[vorbild]
    return t


BREITEN = {"n": _tabelle(_N), "f": _tabelle(_F)}


def textbreite(text, schnitt, grad):
    t = BREITEN[schnitt]
    summe = sum(t.get(z, 556) for z in text)
    # Zwei Prozent Sicherheit: lieber eine Zeile frueher umbrechen, als
    # dass ein Wort in den Rand laeuft.
    return summe * grad / 1000.0 * 1.02


def umbrechen(text, schnitt, grad, breite):
    """Wortweise umbrechen. Gibt immer mindestens eine Zeile zurueck."""
    worte = text.split()
    if not worte:
        return [""]
    zeilen, zeile = [], worte[0]
    for wort in worte[1:]:
        versuch = zeile + " " + wort
        if textbreite(versuch, schnitt, grad) <= breite:
            zeile = versuch
        else:
            zeilen.append(zeile)
            zeile = wort
    zeilen.append(zeile)
    return zeilen


# ------------------------------------------------- Text aus der txt holen
def baustein(inhalt, ueberschrift):
    """Holt den Text zwischen den beiden Trennlinien nach der Ueberschrift."""
    zeilen = inhalt.splitlines()
    start = None
    for i, z in enumerate(zeilen):
        if z.startswith(ueberschrift):
            start = i
            break
    if start is None:
        sys.exit("Nicht gefunden in widerrufsbelehrung.txt: %s" % ueberschrift)

    grenzen = [i for i in range(start, len(zeilen)) if zeilen[i].startswith("= = =")]
    if len(grenzen) < 2:
        sys.exit("Keine zwei Trennlinien nach %s" % ueberschrift)
    block = zeilen[grenzen[0] + 1:grenzen[1]]

    # Fuehrende und abschliessende Leerzeilen weg.
    while block and not block[0].strip():
        block.pop(0)
    while block and not block[-1].strip():
        block.pop()
    return block


# ------------------------------------------------- PDF schreiben
def escape(text):
    return text.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")


def zeile_setzen(x, y, text, schnitt, grad):
    return "BT /%s %.1f Tf 1 0 0 1 %.2f %.2f Tm (%s) Tj ET\n" % (
        "Fb" if schnitt == "f" else "Fn", grad, x, y, escape(text))


def absaetze_bilden(zeilen):
    """Fasst zusammenhaengende Zeilen zu Absaetzen zusammen.

    Die Textdatei ist von Hand auf etwa 72 Zeichen umbrochen, damit sie
    sich in TextEdit gut liest. Uebernaehme man diese Umbrueche ins PDF,
    stuenden dort lauter kurze, ausgefranste Zeilen - das PDF ist aber
    breiter. Also erst wieder zu Absaetzen zusammenfuegen und dann neu
    umbrechen.

    Eingerueckte Zeilen (Anschrift) und Zeilen mit einer Ausfuelllinie
    bleiben einzeln: bei denen ist der Umbruch Absicht. Ohne diese
    Ausnahme landet die Unterschriftenlinie in derselben Zeile wie ihre
    Beschriftung.
    """
    fertig, offen = [], []

    def abschliessen():
        if offen:
            fertig.append(" ".join(offen))
            offen.clear()

    for roh in zeilen:
        text = roh.strip()
        if not text:
            abschliessen()
            fertig.append("")
        elif (roh.startswith("  ") or "_____" in text
                or text in GROSS or text in KLEIN):
            abschliessen()
            fertig.append(roh.rstrip())
        else:
            offen.append(text)
    abschliessen()
    return fertig


def seiten_bauen(bloecke):
    """Verteilt die Zeilen auf Seiten. Liefert je Seite eine Liste von
       (x, y, text, schnitt, grad)."""
    seiten, aktuell = [], []
    y = SEITE_H - RAND - 26

    def neue_seite():
        nonlocal aktuell, y
        if aktuell:
            seiten.append(aktuell)
        aktuell = []
        y = SEITE_H - RAND

    # Kopfzeile nur auf Seite 1
    aktuell.append((SEITE_B - RAND - textbreite("ELTWISTOACADEMY", "f", 8),
                    SEITE_H - RAND, "ELTWISTOACADEMY", "f", 8))

    for roh in bloecke:
        text = roh.strip()

        if text == UMBRUCH_VOR and aktuell:
            neue_seite()

        if not text:
            y -= FLIESS_H * 0.55
            continue

        if text in GROSS:
            schnitt, grad, hoehe = "f", H1, H1_H
            y -= 10
        elif text in KLEIN:
            schnitt, grad, hoehe = "f", H2, H2_H
            y -= 8
        else:
            schnitt, grad, hoehe = "n", FLIESS, FLIESS_H

        # Eingerueckte Zeilen (Anschrift, Formularfelder) nicht umbrechen:
        # ihre Form ist Teil der Aussage.
        eingerueckt = roh.startswith("  ")
        x = RAND + (14 if eingerueckt else 0)
        # Ausfuelllinien nie umbrechen - eine halbe Linie in der naechsten
        # Zeile saehe aus wie ein Fehler.
        starr = eingerueckt or "_____" in text
        stuecke = [text] if starr else umbrechen(text, schnitt, grad,
                                                 BREITE - (x - RAND))

        for stueck in stuecke:
            if y - hoehe < UNTEN:
                neue_seite()
            y -= hoehe
            aktuell.append((x, y, stueck, schnitt, grad))

    if aktuell:
        seiten.append(aktuell)
    return seiten


def bauen():
    if not os.path.exists(QUELLE):
        sys.exit("Fehlt: %s" % QUELLE)
    with open(QUELLE, "r", encoding="utf-8") as f:
        inhalt = f.read()

    bloecke = baustein(inhalt, "BAUSTEIN A") + [""] + baustein(inhalt, "BAUSTEIN B")

    # Kontrolle, dass wirklich das Richtige drinsteht.
    text = "\n".join(bloecke)
    for pflicht in ("vierzehn Tagen", "Muster-Widerrufsformular",
                    "eltwisto.marco@gmail.com"):
        if pflicht not in text:
            sys.exit("Im Text fehlt: %s" % pflicht)
    for verboten in ("Marco", "Baustein", "Rechtsrat"):
        if verboten in text.replace("Marco Ranaldi", ""):
            sys.exit("Interne Notiz im Kundentext: %s" % verboten)

    seiten = seiten_bauen(absaetze_bilden(bloecke))
    gesamt = len(seiten)

    inhalte = []
    for nr, elemente in enumerate(seiten, start=1):
        s = ""
        for x, y, t, schnitt, grad in elemente:
            s += zeile_setzen(x, y, t, schnitt, grad)
        s += zeile_setzen(RAND, 42, FUSSZEILE, "n", FUSS)
        seitentext = "Seite %d von %d" % (nr, gesamt)
        s += zeile_setzen(SEITE_B - RAND - textbreite(seitentext, "n", FUSS),
                          42, seitentext, "n", FUSS)
        inhalte.append(s.encode("cp1252", "replace"))

    # ---- Objekte zusammensetzen
    objekte = []

    def fuege(roh):
        objekte.append(roh)
        return len(objekte)          # Objektnummern beginnen bei 1

    nr_katalog = fuege(b"")          # 1
    nr_seitenbaum = fuege(b"")       # 2
    nr_fn = fuege(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                  b"/Encoding /WinAnsiEncoding >>")
    nr_fb = fuege(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
                  b"/Encoding /WinAnsiEncoding >>")

    seiten_nr = []
    for daten in inhalte:
        nr_strom = fuege(b"<< /Length %d >>\nstream\n" % len(daten) + daten
                         + b"\nendstream")
        nr_seite = fuege(b"")
        objekte[nr_seite - 1] = (
            b"<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] "
            b"/Resources << /Font << /Fn %d 0 R /Fb %d 0 R >> >> "
            b"/Contents %d 0 R >>"
            % (nr_seitenbaum, SEITE_B, SEITE_H, nr_fn, nr_fb, nr_strom))
        seiten_nr.append(nr_seite)

    objekte[nr_katalog - 1] = (b"<< /Type /Catalog /Pages %d 0 R >>"
                               % nr_seitenbaum)
    objekte[nr_seitenbaum - 1] = (
        b"<< /Type /Pages /Count %d /Kids [%s] >>"
        % (len(seiten_nr), b" ".join(b"%d 0 R" % n for n in seiten_nr)))

    # ---- Datei schreiben
    teile = [b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"]
    stellen = []
    pos = len(teile[0])
    for i, roh in enumerate(objekte, start=1):
        stueck = b"%d 0 obj\n" % i + roh + b"\nendobj\n"
        stellen.append(pos)
        teile.append(stueck)
        pos += len(stueck)

    xref = pos
    tabelle = [b"xref\n0 %d\n" % (len(objekte) + 1), b"0000000000 65535 f \n"]
    for stelle in stellen:
        tabelle.append(b"%010d 00000 n \n" % stelle)
    teile += tabelle
    teile.append(b"trailer\n<< /Size %d /Root %d 0 R >>\nstartxref\n%d\n%%%%EOF\n"
                 % (len(objekte) + 1, nr_katalog, xref))

    with open(ZIEL, "wb") as f:
        f.write(b"".join(teile))

    print("geschrieben: %s" % ZIEL)
    print("%d Seiten, %.1f KB" % (gesamt, os.path.getsize(ZIEL) / 1024.0))


if __name__ == "__main__":
    bauen()
