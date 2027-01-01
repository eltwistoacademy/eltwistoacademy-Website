# -*- coding: utf-8 -*-
"""Baut calisthenics.html und tricking.html aus index.html neu.

Warum es dieses Skript gibt: die Seite hat seit Dezember 2026 drei HTML-Dateien,
aber nur eine Navigationsleiste, ein Mobilmenue, eine Fusszeile und einen
WhatsApp-Knopf — und die stehen in index.html. Statt sie dreimal von Hand zu
pflegen, holt dieses Skript sie dort ab und setzt die Unterseiten daraus
zusammen.

    python3 tools/unterseiten.py

Nach JEDER Aenderung an Navigation, Mobilmenue, Fusszeile oder Kopfbereich von
index.html noch einmal laufen lassen, sonst laufen die Seiten auseinander.

Der eigene Inhalt der Unterseiten liegt in tools/unterseiten/:
  <name>.part.html  — der Abschnitt mit Skill-Karten und Preiskarten
  <name>.kopf.txt   — drei Zeilen: Augenbraue, Ueberschrift, Einleitungssatz
Alles andere (Titel, Beschreibung, JSON-LD) steht unten in SEITEN.
"""

import io, json, os, re, sys

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASIS  = "https://www.eltwistoacademy.de/"

SEITEN = {
    "calisthenics": {
        "klasse": "calis",
        "titel": u"Calisthenics Training in Teltow & Berlin — eltwistoacademy",
        "beschreibung": (u"Calisthenics-Einzeltraining bei der eltwistoacademy: Handstand, "
                         u"L-Sit, Front Lever, Back Lever und Muscle-up. Vor Ort in "
                         u"Teltow und Berlin oder online per Videoanruf."),
        "knopf": u"Calisthenics anfragen",
        "anfrage": u"Calisthenics 1:1",
        "dienste": [
            (u"Calisthenics Einzeltraining", u"Calisthenics Personal Training", "90.00", u"Pro Einheit",
             u"Calisthenics-Einzeltraining nach Absprache — Kraft mit dem eigenen Körpergewicht an "
             u"Boden und an der Stange. Ziele wie Handstand, Front Lever, Back Lever und Muscle-up "
             u"werden über saubere Vorstufen aufgebaut.", False),
            (u"Calisthenics online", u"Online Personal Training Calisthenics", "40.00", u"Pro Einheit (45 Minuten)",
             u"Calisthenics-Einzeltraining per Videoanruf, 45 Minuten — Zugkraft, Stützkraft, "
             u"Körperspannung und Technik. Für Front Lever, Back Lever und Muscle-up wird zu Hause "
             u"eine Klimmzugstange gebraucht.", True),
        ],
    },
    "tricking": {
        "klasse": "tricking",
        "titel": u"Tricking Training in Teltow & Berlin — eltwistoacademy",
        "beschreibung": (u"Tricking-Einzeltraining bei der eltwistoacademy: Butterfly Kick, Aerial, "
                         u"540 Kick, Raiz, Touchdown Raiz, Cheat Gainer und Cork. Vor Ort in Teltow und Berlin "
                         u"oder online per Videoanruf."),
        "knopf": u"Tricking anfragen",
        "anfrage": u"Tricking 1:1",
        "dienste": [
            (u"Tricking Einzeltraining", u"Tricking Personal Training", "90.00", u"Pro Einheit",
             u"Tricking-Einzeltraining nach Absprache — Kicks aus dem Kampfsport, Flips aus dem "
             u"Turnen und Twists, zu Kombinationen zusammengesetzt. Aufbau über Grundkicks, Rad und "
             u"Sprungkraft, trainiert auf der Matte mit Sicherung.", False),
            (u"Tricking online", u"Online Personal Training Tricking", "40.00", u"Pro Einheit (45 Minuten)",
             u"Tricking-Einzeltraining per Videoanruf, 45 Minuten — Kicktechnik, Beweglichkeit für "
             u"hohe Kicks, Sprungkraft und Timing. Bereits beherrschte Tricks werden online an "
             u"Form, Höhe und Landung verfeinert; neu gelernt werden Flips und Twists vor Ort "
             u"auf der Matte mit Sicherung.", True),
        ],
    },
}


def stueck(text, von, bis, name):
    """Schneidet [von, bis) aus text heraus."""
    try:
        a = text.index(von)
        b = text.index(bis, a)
    except ValueError:
        sys.exit("Baustein '%s' nicht gefunden — Marker in index.html geaendert?" % name)
    return text[a:b].rstrip() + "\n"


def jsonld(name, seite):
    graph = [{
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u"Startseite", "item": BASIS},
            {"@type": "ListItem", "position": 2, "name": seite["titel"].split(" —")[0],
             "item": BASIS + name + ".html"},
        ],
    }]
    for i, (dname, art, preis, kat, besch, online) in enumerate(seite["dienste"]):
        knoten = {
            "@type": "Service",
            "@id": BASIS + name + ".html#angebot" + str(i + 1),
            "name": dname,
            "serviceType": art,
            "description": besch,
            "provider": {"@id": BASIS + "#organisation"},
            "url": BASIS + name + ".html",
            "offers": {
                "@type": "Offer", "price": preis, "priceCurrency": "EUR",
                "category": kat, "availability": "https://schema.org/InStock",
                "url": BASIS + name + ".html",
            },
        }
        if online:
            knoten["availableChannel"] = {
                "@type": "ServiceChannel", "name": u"Videoanruf",
                "serviceUrl": BASIS + name + ".html"}
            knoten["areaServed"] = {"@type": "Country", "name": "DE"}
        else:
            knoten["areaServed"] = [{"@id": BASIS + "#teltow"}, {"@id": BASIS + "#berlin"}]
        graph.append(knoten)
    return json.dumps({"@context": "https://schema.org", "@graph": graph},
                      indent=2, ensure_ascii=False)


def bauen(name, seite, index):
    kopfdatei = os.path.join(WURZEL, "tools/unterseiten", name + ".kopf.txt")
    teildatei = os.path.join(WURZEL, "tools/unterseiten", name + ".part.html")
    zeilen = io.open(kopfdatei, encoding="utf-8").read().splitlines()
    if len(zeilen) < 3:
        sys.exit(kopfdatei + ": erwartet drei Zeilen (Augenbraue, Ueberschrift, Einleitung)")
    augenbraue, ueberschrift, einleitung = zeilen[0], zeilen[1], zeilen[2]
    inhalt = io.open(teildatei, encoding="utf-8").read()

    # --- gemeinsame Bausteine aus index.html ---
    kopf_oben = stueck(index, "<!DOCTYPE html>", '<meta name="description"', "Dokumentkopf")
    # Bis zum JSON-LD, nicht bis </head>: der Graph der Startseite gehoert
    # nicht auf die Unterseite, die bekommt unten ihren eigenen.
    symbole   = stueck(index, '<link rel="icon"', '<script type="application/ld+json">',
                       "Symbole und Schriften")
    nav       = stueck(index, "        <!-- ===== NAV ===== -->",
                       "        <!-- ===== HERO ===== -->", "Navigation")
    fuss      = stueck(index, "        <!-- ===== FOOTER ===== -->", "        </footer>", "Fusszeile")
    fuss     += "        </footer>\n"
    wa        = stueck(index, "  <!-- WhatsApp-Button", "<script src=", "WhatsApp-Knopf")

    # Auf der Unterseite zeigen alle Anker der Startseite dorthin zurueck.
    nav = nav.replace('<a class="logo" href="#top"', '<a class="logo" href="index.html"')
    nav = nav.replace('href="#', 'href="index.html#')
    nav = nav.replace('href="%s.html"' % name, 'href="%s.html" aria-current="page"' % name)
    # Impressum und Datenschutz stehen nur in index.html; dort oeffnet der
    # Hash das Fenster (siehe rechtstextAusHash in assets/site.js).
    fuss = re.sub(r'<a href="#" onclick="openLegal\(event,\'(\w+)\'\)">',
                  lambda m: '<a href="index.html#%s">' % m.group(1), fuss)
    if "openLegal" in fuss:
        sys.exit("Fusszeile: openLegal nicht ersetzt")

    seite_url = BASIS + name + ".html"
    kopf = (kopf_oben
            + '<meta name="description" content="%s">\n\n' % seite["beschreibung"]
            + '<link rel="canonical" href="%s">\n' % seite_url
            + '<meta name="robots" content="index, follow, max-image-preview:large">\n'
            + '<meta name="author" content="Marco Ranaldi">\n'
            + '<meta name="geo.region" content="DE-BB">\n'
            + '<meta name="geo.placename" content="Teltow, Berlin">\n'
            + '<meta property="og:type" content="website">\n'
            + '<meta property="og:site_name" content="eltwistoacademy">\n'
            + '<meta property="og:locale" content="de_DE">\n'
            + '<meta property="og:url" content="%s">\n' % seite_url
            + '<meta property="og:title" content="%s">\n' % seite["titel"]
            + '<meta property="og:description" content="%s">\n' % seite["beschreibung"]
            + '<meta property="og:image" content="%sassets/share.png">\n' % BASIS
            + '<meta property="og:image:width" content="1200">\n'
            + '<meta property="og:image:height" content="630">\n'
            + '<meta name="twitter:card" content="summary_large_image">\n'
            + '<title>%s</title>\n' % seite["titel"]
            + symbole
            + '<script type="application/ld+json">\n%s\n</script>\n' % jsonld(name, seite))

    hero = (u'''        <!-- ===== KOPF DER SEITE ===== -->
        <header class="hero">
          <div class="hero-inner">
            <p class="eyebrow reveal">%s</p>
            <h1 class="reveal">%s</h1>
            <p class="hero-sub reveal">%s</p>
            <div class="cta-row reveal">
              <a class="btn btn-primary" href="index.html?anfrage=%s#kontakt">%s</a>
            </div>
          </div>
        </header>
''' % (augenbraue, ueberschrift, einleitung,
       seite["anfrage"].replace(" ", "%20").replace(":", "%3A"), seite["knopf"]))

    schluss = (u'''        <!-- ===== ZURUECK ZUM KONTAKT ===== -->
        <!-- Das Formular steht nur auf der Startseite. Der Knopf nimmt das
             Angebot in der Adresse mit und fuellt es dort vor. -->
        <section class="cta-band zurueck">
          <p class="eyebrow reveal">Kontakt</p>
          <h2 class="reveal">Klingt nach dir?</h2>
          <p class="reveal">Schreib mir, ruf an oder schick eine WhatsApp — wir finden einen Termin, der passt.</p>
          <div class="cta-row reveal" style="justify-content:center;">
            <a class="btn btn-primary" href="index.html?anfrage=%s#kontakt">%s</a>
            <a class="btn btn-ghost" href="mailto:eltwisto.marco@gmail.com">eltwisto.marco@gmail.com</a>
            <a class="btn btn-ghost" href="tel:+4915161525298">0151 61525298</a>
          </div>
        </section>
''' % (seite["anfrage"].replace(" ", "%20").replace(":", "%3A"), seite["knopf"]))

    html = (kopf + "</head>\n<body>\n\n  <div class=\"site\" id=\"site\">\n\n"
            + nav + "\n" + hero + "\n" + inhalt + "\n" + schluss + "\n" + fuss
            + "\n  </div>\n\n" + wa + '<script src="assets/site.js"></script>\n\n</body>\n</html>\n')

    ziel = os.path.join(WURZEL, name + ".html")
    io.open(ziel, "w", encoding="utf-8").write(html)
    return ziel, len(html)


def main():
    index = io.open(os.path.join(WURZEL, "index.html"), encoding="utf-8").read()
    kopf = (u"<!-- ERZEUGT VON tools/unterseiten.py — NICHT VON HAND AENDERN.\n"
            u"     Inhalt: tools/unterseiten/%s.part.html und %s.kopf.txt\n"
            u"     Danach: python3 tools/unterseiten.py -->\n")
    for name, seite in SEITEN.items():
        ziel, n = bauen(name, seite, index)
        t = io.open(ziel, encoding="utf-8").read()
        t = t.replace("<!DOCTYPE html>\n", "<!DOCTYPE html>\n" + (kopf % (name, name)), 1)
        io.open(ziel, "w", encoding="utf-8").write(t)
        print("%-20s %6d Bytes" % (os.path.basename(ziel), len(t)))


if __name__ == "__main__":
    main()
