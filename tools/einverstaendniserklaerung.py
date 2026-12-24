# -*- coding: utf-8 -*-
"""
Erzeugt assets/einverstaendniserklaerung.pdf.

Warum als Skript und nicht als Word-Datei: so bleibt nachvollziehbar, was im
Formular steht, und eine Aenderung ist ein Einzeiler statt einer neuen
Layout-Runde.

Aufruf aus dem Projektordner:
    python3 tools/einverstaendniserklaerung.py

Gebraucht wird reportlab (>= 4.0). Falls nicht vorhanden:
    python3 -m venv .venv && .venv/bin/pip install reportlab
    .venv/bin/python tools/einverstaendniserklaerung.py

Aufbau: Die Gesundheitserklaerung ist Voraussetzung fuer die Teilnahme, die
Einwilligung in Aufnahmen ist es ausdruecklich nicht. Beide haben deshalb eine
eigene Unterschrift, und die Aufnahmen haben zusaetzlich ein Ja/Nein-Feld.
Waeren beide an einer Unterschrift haengen, waere die Einwilligung an die
Teilnahme gekoppelt und damit nicht freiwillig.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Table, TableStyle, Image, KeepTogether)

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
LOGO = os.path.join(WURZEL, "assets", "logo.png")
ZIEL = os.path.join(WURZEL, "assets", "einverstaendniserklaerung.pdf")

MARKE = colors.HexColor("#FE5751")   # exakt die Farbe aus assets/logo.png
TINTE = colors.HexColor("#1A1A1A")
LINIE = colors.HexColor("#8A8A8A")

RAND = 20 * mm

titel = ParagraphStyle("titel", fontName="Helvetica-Bold", fontSize=17,
                       textColor=TINTE, spaceAfter=2, leading=21)
abschnitt = ParagraphStyle("abschnitt", fontName="Helvetica-Bold", fontSize=11.5,
                           textColor=TINTE, spaceBefore=0, spaceAfter=3, leading=15)
hinweis = ParagraphStyle("hinweis", fontName="Helvetica-Oblique", fontSize=9,
                         textColor=colors.HexColor("#555555"), spaceAfter=8, leading=12)
fliess = ParagraphStyle("fliess", fontName="Helvetica", fontSize=9.3, leading=13.4,
                        alignment=TA_JUSTIFY, textColor=TINTE, spaceAfter=7)
klein = ParagraphStyle("klein", fontName="Helvetica", fontSize=8, leading=11,
                       textColor=colors.HexColor("#555555"), spaceAfter=0)
wahl = ParagraphStyle("wahl", fontName="Helvetica-Bold", fontSize=9.8, leading=13,
                      textColor=TINTE)


SEITEN_GESAMT = 2   # wird von bauen() nach dem ersten Durchlauf korrigiert


def kopf(canvas, doc):
    """Logo auf Seite 1, Fusszeile auf jeder Seite.

    Das Logo steht nur auf der ersten Seite: auf Folgeseiten beginnt der Text
    ganz oben und liefe sonst in die Wortmarke hinein."""
    canvas.saveState()
    breite, hoehe = A4
    if doc.page == 1 and os.path.exists(LOGO):
        lb = 17 * mm
        lh = lb * 120.0 / 111.0          # Seitenverhaeltnis der Datei
        canvas.drawImage(LOGO, breite - RAND - lb, hoehe - RAND - lh,
                         width=lb, height=lh, mask="auto")
        canvas.setFillColor(MARKE)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawRightString(breite - RAND, hoehe - RAND - lh - 11, "ELTWISTOACADEMY")
    elif doc.page > 1:
        canvas.setFillColor(colors.HexColor("#8A8A8A"))
        canvas.setFont("Helvetica", 7.5)
        canvas.drawRightString(breite - RAND, hoehe - RAND + 4,
                               "Einverständniserklärung · eltwistoacademy")
    canvas.setFillColor(colors.HexColor("#8A8A8A"))
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(RAND, 12 * mm, "eltwistoacademy · Marco Ranaldi · Ruhlsdorfer Straße 32, 14513 Teltow · eltwisto.marco@gmail.com")
    canvas.drawRightString(breite - RAND, 12 * mm, "Seite %d von %d" % (doc.page, SEITEN_GESAMT))
    canvas.restoreState()


def feldzeile(felder, breiten):
    """Eine Zeile Formularfelder: Beschriftung plus Linie zum Ausfuellen."""
    zellen, stil, spalte = [], [], 0
    for text in felder:
        zellen += [Paragraph(text, klein), ""]
        stil.append(("LINEBELOW", (spalte + 1, 0), (spalte + 1, 0), 0.6, LINIE))
        spalte += 2
    t = Table([zellen], colWidths=breiten, rowHeights=[15 * mm])
    stil += [("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
             ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
             ("LEFTPADDING", (0, 0), (-1, -1), 0),
             ("RIGHTPADDING", (0, 0), (-1, -1), 6)]
    t.setStyle(TableStyle(stil))
    return t


def ankreuz(text):
    """Kaestchen zum Ankreuzen plus Text. Gezeichnet, nicht als Zeichen —
       Helvetica hat kein Kaestchen-Glyph."""
    t = Table([["", Paragraph(text, wahl)]],
              colWidths=[5 * mm, None], rowHeights=[5 * mm])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (0, 0), 1.0, TINTE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING", (1, 0), (1, 0), 4 * mm),
    ]))
    return t


def unterschrift(beschriftung, zusatz="", breite=0):
    """Datum und Unterschrift nebeneinander."""
    t = Table([["", ""],
               [Paragraph("Datum, Ort", klein), Paragraph(beschriftung, klein)]],
              colWidths=[breite * 0.34, breite * 0.66], rowHeights=[13 * mm, None])
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (0, 0), 0.6, LINIE),
        ("LINEBELOW", (1, 0), (1, 0), 0.6, LINIE),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), 8 * mm),
        ("TOPPADDING", (1, 0), (1, 1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    teile = [t]
    if zusatz:
        teile += [Spacer(1, 2), Paragraph(zusatz, klein)]
    return teile


def bauen():
    doc = BaseDocTemplate(ZIEL, pagesize=A4,
                          title="Einverständniserklärung — eltwistoacademy",
                          author="Marco Ranaldi", subject="Einverständniserklärung",
                          leftMargin=RAND, rightMargin=RAND,
                          topMargin=RAND + 20 * mm, bottomMargin=20 * mm)
    rahmen = Frame(RAND, 20 * mm, A4[0] - 2 * RAND, A4[1] - RAND - 20 * mm - 20 * mm,
                   id="haupt", leftPadding=0, rightPadding=0,
                   topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="seite", frames=[rahmen], onPage=kopf)])
    B = A4[0] - 2 * RAND
    s = []

    s.append(Paragraph("Einverständniserklärung", titel))
    s.append(Paragraph("Bitte vollständig ausfüllen und zum ersten Training mitbringen.", hinweis))
    s.append(Spacer(1, 4 * mm))

    # ---------------------------------------------------------- Personen
    s.append(Paragraph("Teilnehmende Person", abschnitt))
    s.append(feldzeile(["Vorname", "Nachname"], [20 * mm, B / 2 - 20 * mm, 22 * mm, B / 2 - 22 * mm]))
    s.append(feldzeile(["Geburtsdatum", "Telefon"], [26 * mm, B / 2 - 26 * mm, 18 * mm, B / 2 - 18 * mm]))
    s.append(feldzeile(["Adresse"], [18 * mm, B - 18 * mm]))
    s.append(feldzeile(["E-Mail"], [18 * mm, B - 18 * mm]))
    s.append(Spacer(1, 3 * mm))

    s.append(Paragraph("Erziehungsberechtigte Person", abschnitt))
    s.append(Paragraph("Nur auszufüllen, wenn die teilnehmende Person noch nicht volljährig ist.", hinweis))
    s.append(feldzeile(["Vorname", "Nachname"], [20 * mm, B / 2 - 20 * mm, 22 * mm, B / 2 - 22 * mm]))
    s.append(Spacer(1, 5 * mm))

    # ---------------------------------------------------------- 1. Gesundheit
    s.append(Paragraph("1. Gesundheitserklärung", abschnitt))
    s.append(Paragraph("Erforderlich für die Teilnahme am Training.", hinweis))
    s.append(Paragraph(
        "Hiermit übernehme ich beziehungsweise eine erziehungsberechtigte Person die persönlichen, "
        "<b>potentiellen Risiken</b>, die bei einer Teilnahme an einem Training mit Marco Ranaldi "
        "entstehen können. Das Training findet ausdrücklich <b>auf eigene Gefahr</b> statt. Bei noch "
        "nicht volljährigen Teilnehmenden trägt eine erziehungsberechtigte Person die Verantwortung.", fliess))
    s.append(Paragraph(
        "<b>Trampolinspringen, Turnen, Akrobatik und Tricking</b> sind bei korrektem Verhalten und "
        "vernünftiger Anwendung der richtigen Techniken sichere Sportarten. Wenn jedoch die vorhandenen "
        "Sicherheitsregeln nicht befolgt werden, bestehen, wie bei jeder Sportart, erhöhte Gefahren.", fliess))
    s.append(Paragraph(
        "Um sicher teilnehmen zu können, sollten Kreislauf und Atmung gesund sein. Personen mit einer "
        "Herzerkrankung, einer akuten Erkältung, Magen-Darm-Problemen, Epilepsie oder anderen ernsten "
        "gesundheitlichen Problemen <b>dürfen nicht teilnehmen</b>. Auch Personen, die unter Einfluss von "
        "<b>Drogen, Medikamenten oder Betäubungsmitteln</b> stehen, ist das Training nicht gestattet. Bei "
        "Asthma, einer Herzerkrankung oder chronischen Krankheiten sowie bei regelmäßiger Einnahme von "
        "Medikamenten sollte vor der Teilnahme ein Arzt aufgesucht werden.", fliess))
    s.append(Spacer(1, 4 * mm))
    for teil in unterschrift("Unterschrift (bei Minderjährigen die erziehungsberechtigte Person)", breite=B):
        s.append(teil)

    # ---------------------------------------------------------- 2. Aufnahmen
    s.append(Spacer(1, 8 * mm))
    s.append(KeepTogether([
        Paragraph("2. Bild-, Video- und Tonaufnahmen", abschnitt),
        Paragraph("Freiwillig. Die Teilnahme am Training ist davon unabhängig — ohne diese "
                  "Einwilligung ändert sich am Training nichts.", hinweis),
        Spacer(1, 1 * mm),
        ankreuz("Ja, ich bin einverstanden."),
        Spacer(1, 2 * mm),
        ankreuz("Nein, ich bin nicht einverstanden."),
        Spacer(1, 4 * mm),
        Paragraph(
            "Bei <b>Ja</b> bin ich damit einverstanden, dass im Training Bild-, Video- und Tonaufnahmen der oben "
            "genannten teilnehmenden Person angefertigt und von der eltwistoacademy (Marco Ranaldi) "
            "veröffentlicht werden:", fliess),
    ]))
    s.append(Paragraph(
        "&bull;&nbsp; auf der Website www.eltwistoacademy.de<br/>"
        "&bull;&nbsp; auf den Social-Media-Kanälen der eltwistoacademy, zum Beispiel Instagram<br/>"
        "&bull;&nbsp; in gedruckten Werbematerialien wie Flyern und Plakaten", fliess))
    s.append(Paragraph(
        "Die Aufnahmen werden nicht an Dritte für deren eigene Zwecke weitergegeben und nicht verkauft. "
        "Bei einer Veröffentlichung auf Social-Media-Kanälen können die Daten auch außerhalb der "
        "Europäischen Union verarbeitet werden, wo unter Umständen kein gleichwertiges Datenschutzniveau "
        "besteht. Einmal im Internet veröffentlichte Aufnahmen können von Dritten kopiert werden; eine "
        "vollständige Löschung ist deshalb nicht in jedem Fall möglich.", fliess))
    s.append(Paragraph(
        "Die Einwilligung ist freiwillig und kann jederzeit ohne Angabe von Gründen mit Wirkung für die "
        "Zukunft widerrufen werden, formlos per E-Mail an eltwisto.marco@gmail.com. Nach einem Widerruf "
        "werden die Aufnahmen von der Website und den Social-Media-Kanälen entfernt. Bereits gedruckte "
        "Materialien können nicht zurückgerufen werden. Die Rechtmäßigkeit der bis zum Widerruf erfolgten "
        "Verarbeitung bleibt unberührt. Rechtsgrundlage ist Artikel 6 Absatz 1 Buchstabe a DSGVO sowie "
        "§ 22 KunstUrhG. Einzelheiten stehen in der Datenschutzerklärung auf www.eltwistoacademy.de.", fliess))
    s.append(Spacer(1, 4 * mm))
    for teil in unterschrift("Unterschrift der erziehungsberechtigten Person", breite=B):
        s.append(teil)
    s.append(Spacer(1, 6 * mm))
    for teil in unterschrift("Unterschrift der teilnehmenden Person",
                             "Ab 14 Jahren unterschreibt die teilnehmende Person zusätzlich selbst. "
                             "Bei gemeinsamem Sorgerecht unterschreiben bitte beide erziehungsberechtigten Personen.",
                             breite=B):
        s.append(teil)

    # Erst zaehlen, dann endgueltig bauen: sonst stuende im Fuss eine fest
    # verdrahtete Gesamtzahl, die bei Textaenderungen falsch wird.
    global SEITEN_GESAMT
    import copy
    doc.build(copy.copy(s))
    if doc.page != SEITEN_GESAMT:
        SEITEN_GESAMT = doc.page
        doc = BaseDocTemplate(ZIEL, pagesize=A4,
                              title="Einverständniserklärung — eltwistoacademy",
                              author="Marco Ranaldi", subject="Einverständniserklärung",
                              leftMargin=RAND, rightMargin=RAND,
                              topMargin=RAND + 20 * mm, bottomMargin=20 * mm)
        doc.addPageTemplates([PageTemplate(id="seite", frames=[rahmen], onPage=kopf)])
        doc.build(s)
    print("geschrieben: %s (%d Seiten)" % (ZIEL, SEITEN_GESAMT))


if __name__ == "__main__":
    bauen()
