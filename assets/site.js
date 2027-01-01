/* Gemeinsames Skript fuer index.html, calisthenics.html und tricking.html.
   Lag bis Dezember 2026 inline am Ende von index.html. Alles hier muss
   damit rechnen, dass es die angesprochenen Elemente auf einer Seite gar
   nicht gibt — auf den Unterseiten fehlen Kontaktformular, Karten und
   Rechtstexte. Darum ueberall erst pruefen, dann anfassen. */
  // Alte Lesezeichen und Suchtreffer zeigen noch auf Anker, die es so nicht mehr gibt:
  // #einzeltraining heisst inzwischen #personal-training, und die Airtrack Class ist
  // ganz entfallen — die landet bei der Kursuebersicht. Hash still umbiegen.
  const ALTE_ANKER = {
    '#einzeltraining': 'personal-training',
    '#airtrack-class': 'kurse'
  };
  let letztesZiel = '';
  function zumAnker(id){
    const ziel = document.getElementById(id);
    // Direkt springen wie bei einem normalen Anker, nicht ueber die ganze Seite gleiten.
    if(ziel) ziel.scrollIntoView({behavior:'instant', block:'start'});
  }
  function altenAnkerUmleiten(){
    const neu = ALTE_ANKER[location.hash];
    if(!neu) return;
    letztesZiel = neu;
    zumAnker(neu);
    // Adresszeile aufraeumen; schlaegt das fehl, bleibt der Sprung trotzdem stehen.
    try{ history.replaceState(null, '', '#' + neu); }catch(e){}
  }
  altenAnkerUmleiten();
  window.addEventListener('hashchange', altenAnkerUmleiten);
  // Bilder aendern die Seitenhoehe noch nach dem Skript — danach nachjustieren.
  window.addEventListener('load', function(){ if(letztesZiel) zumAnker(letztesZiel); });

  const io = new IntersectionObserver((entries)=>{
    entries.forEach(e=>{ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } });
  }, {threshold:0.12});
  document.querySelectorAll('.reveal').forEach(el=>io.observe(el));

  /* ===================== Trainingsclips =====================
     Kurze stumme Clips in der Skill-Reihe. Solange hier nichts eingetragen
     ist, sehen die Karten genau so aus wie jetzt — es wird dann auch nichts
     geladen.

     So kommt ein Clip rein:
       1. Datei nach assets/videos/ legen (Vorgaben: assets/videos/LIESMICH.txt).
       2. Unten beim passenden Element den Dateinamen statt null eintragen.
     Mehr ist nicht noetig. Fehlt eine Datei oder stimmt der Name nicht,
     zeigt die Karte von selbst wieder das, was ohne Clip dasteht: bei den
     Akrobatik-Skills ihr Symbol, auf den Unterseiten Nummer und Name. */
  /* ================= TRAININGSPAUSEN =================
     Einzige Pflegestelle: diese Liste. Sie gilt fuer alles: Kurse,
     Personal Training und Online Personal Training. Daten als JJJJ-MM-TT, "bis"
     zaehlt als letzter Tag ohne Kurs mit. Abgelaufene Eintraege
     verschwinden von selbst, deshalb muss hier nichts aufgeraeumt
     werden. Ist die Liste leer oder alles vorbei, faellt das Band weg.
     Im Markup stehen die Pausen zusaetzlich ausgeschrieben, damit sie
     auch ohne JavaScript und fuer Suchmaschinen dastehen. */
  const TRAININGSPAUSEN = [
    { von: '2027-03-02', bis: '2027-03-16' },
    { von: '2027-06-01', bis: '2027-06-30' }
  ];

  const MONATE = ['Januar','Februar','März','April','Mai','Juni','Juli',
                  'August','September','Oktober','November','Dezember'];

  // Bewusst nicht new Date('2027-03-02'): das waere UTC-Mitternacht und
  // laege in Deutschland am Vortag.
  function tagAus(iso){
    const [j,m,t] = iso.split('-').map(Number);
    return new Date(j, m - 1, t);
  }
  function datumText(d){
    return d.getDate() + '. ' + MONATE[d.getMonth()] + ' ' + d.getFullYear();
  }
  function zeitraumText(von, bis){
    const a = tagAus(von), b = tagAus(bis);
    if(a.getFullYear() === b.getFullYear()){
      if(a.getMonth() === b.getMonth()){
        return a.getDate() + '.–' + b.getDate() + '. ' + MONATE[b.getMonth()] + ' ' + b.getFullYear();
      }
      return a.getDate() + '. ' + MONATE[a.getMonth()] + ' – ' + datumText(b);
    }
    return datumText(a) + ' – ' + datumText(b);
  }

  // Ankersprunge sollen unter Nav und Band landen, nicht dahinter.
  function hoehenMelden(){
    const site = document.getElementById('site');
    if(!site) return;
    const nav  = document.querySelector('.nav');
    const band = document.getElementById('pausen');
    if(nav) site.style.setProperty('--nav-h', nav.offsetHeight + 'px');
    const sichtbar = band && band.isConnected && !band.hidden;
    site.style.setProperty('--pausen-h', sichtbar ? band.offsetHeight + 'px' : '0px');
  }

  function pausenAnzeigen(heute){
    const band = document.getElementById('pausen');
    const jetzt = heute || new Date();
    const stichtag = new Date(jetzt.getFullYear(), jetzt.getMonth(), jetzt.getDate());

    const offen = TRAININGSPAUSEN
      .filter(pz => tagAus(pz.bis) >= stichtag)
      .sort((a,b) => tagAus(a.von) - tagAus(b.von));

    // Die Saetze in der FAQ und beim Personal Training kommen aus
    // derselben Liste, damit sie nicht auseinanderlaufen koennen.
    const liste = offen.map(pz => zeitraumText(pz.von, pz.bis)).join(' und ');
    const saetze = {
      'faq-pausen': 'Aktuell geplant: ' + liste + '. In dieser Zeit findet gar kein '
                  + 'Training statt — weder die Kurse noch Personal Training, '
                  + 'online genauso wenig.',
      'pt-pausen':  'In den Trainingspausen (' + liste + ') biete ich auch kein '
                  + 'Personal Training an — vor Ort nicht und online nicht.',
      'calis-pausen': 'In den Trainingspausen (' + liste + ') gibt es auch kein '
                  + 'Calisthenics- und kein Tricking-Training — vor Ort nicht '
                  + 'und online nicht.'
    };
    Object.keys(saetze).forEach(function(id){
      const el = document.getElementById(id);
      if(!el) return;
      if(offen.length){ el.textContent = saetze[id]; el.hidden = false; }
      else { el.hidden = true; }
    });

    if(!band) return { sichtbar:false, grund:'kein Band' };
    if(!offen.length){
      band.remove(); hoehenMelden();
      return { sichtbar:false, grund:'nichts offen', offen:0 };
    }

    const laeuft = tagAus(offen[0].von) <= stichtag;
    const stuecke = offen.slice(0,2).map(function(pz, i){
      return (i === 0 && laeuft) ? ('bis ' + datumText(tagAus(pz.bis)))
                                 : zeitraumText(pz.von, pz.bis);
    });
    if(offen.length > 2) stuecke.push('+' + (offen.length - 2) + ' weitere');

    const label = laeuft ? 'Gerade Trainingspause'
                         : (offen.length > 1 ? 'Trainingspausen' : 'Trainingspause');
    document.getElementById('pausen-label').textContent = label;
    document.getElementById('pausen-liste').textContent = stuecke.join(' · ');

    // Weggeklickt gilt pro Pause: eine neue Pause zeigt sich wieder.
    const schluessel = 'pauseWeg:' + offen[0].von;
    let weg = false;
    try{ weg = sessionStorage.getItem(schluessel) === '1'; }catch(e){}
    band.hidden = weg;

    const zu = document.getElementById('pausen-zu');
    if(zu && !zu.dataset.bereit){
      zu.dataset.bereit = '1';
      zu.addEventListener('click', function(){
        band.hidden = true;
        hoehenMelden();
        try{ sessionStorage.setItem(schluessel, '1'); }catch(e){}
      });
    }

    hoehenMelden();
    return { sichtbar: !weg, label: label, text: stuecke.join(' · '), offen: offen.length, laeuft: laeuft };
  }

  pausenAnzeigen();
  if(window.ResizeObserver){
    const beobachter = new ResizeObserver(hoehenMelden);
    const nav = document.querySelector('.nav');
    const band = document.getElementById('pausen');
    if(nav) beobachter.observe(nav);
    if(band && band.isConnected) beobachter.observe(band);
  }
  window.addEventListener('resize', hoehenMelden);

  const TRAININGSCLIPS = {
    'rad':         null,   // z. B. 'rad.mp4'
    'handstand':   null,
    'bogengang':   null,
    'flick-flack': null,
    'salto':       null,

    // calisthenics.html — hier steht bis auf Weiteres nur Nummer und Name,
    // der Clip ist das Bild dazu.
    'calis-handstand':     null,
    'calis-l-sit':         null,
    'calis-back-lever':    null,
    'calis-front-lever':   null,
    'calis-muscle-up':     null,

    // tricking.html
    'trick-butterfly-kick':  null,
    'trick-aerial':          null,
    'trick-540-kick':        null,
    'trick-raiz':            null,
    'trick-touchdown-raiz':  null,
    'trick-cheat-gainer':    null,
    'trick-cork':            null
  };

  function clipsEinsetzen(){
    const karten = document.querySelectorAll('.skill[data-skill]');
    if(!karten.length) return;
    // Wer Bewegung abgestellt hat, bekommt den Clip mit Bedienleiste statt
    // automatisch laufend.
    const ruhig = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const sichtbar = new IntersectionObserver((eintraege)=>{
      eintraege.forEach(e=>{
        const v = e.target;
        if(e.isIntersecting){
          if(!v.src && v.dataset.src) v.src = v.dataset.src;
          if(!ruhig) v.play().catch(()=>{});
        }else if(!v.paused){
          v.pause();
        }
      });
    }, {threshold:0.25});

    karten.forEach(karte=>{
      const datei = TRAININGSCLIPS[karte.dataset.skill];
      if(!datei) return;

      const box = document.createElement('div');
      box.className = 'skill-clip';

      const v = document.createElement('video');
      v.muted = true; v.loop = true; v.playsInline = true;
      // Attribute zusaetzlich setzen: iOS verlangt sie im Markup, sonst
      // oeffnet sich der Vollbildspieler.
      v.setAttribute('muted',''); v.setAttribute('playsinline','');
      v.preload = ruhig ? 'metadata' : 'none';
      if(ruhig) v.controls = true;
      v.dataset.src = 'assets/videos/' + datei;

      v.addEventListener('error', ()=>{
        sichtbar.unobserve(v);
        box.remove();
        karte.classList.remove('has-clip');
        reiheNachfuehren();
      });

      box.appendChild(v);
      karte.insertBefore(box, karte.firstChild);
      karte.classList.add('has-clip');
      sichtbar.observe(v);
    });

    reiheNachfuehren();
  }

  // Die Reihe nur dann auf Inhaltshoehe stellen, wenn wirklich ein Clip
  // drinsteckt — auch nachtraeglich, falls einer wegfaellt.
  function reiheNachfuehren(){
    document.querySelectorAll('.skill-row').forEach(reihe=>{
      reihe.classList.toggle('mit-clip', !!reihe.querySelector('.skill.has-clip'));
    });
  }

  clipsEinsetzen();

  // Mobiles Menue: Panel und Backdrop zusammen schalten, Seite dahinter sperren.
  function setMenu(open){
    document.getElementById('mmenu').classList.toggle('open', open);
    document.getElementById('mbackdrop').classList.toggle('open', open);
    document.getElementById('mmenu').setAttribute('aria-hidden', open ? 'false' : 'true');
    document.querySelector('.burger').setAttribute('aria-expanded', open ? 'true' : 'false');
    document.body.classList.toggle('menu-open', open);
  }
  function toggleMenu(){ setMenu(!document.getElementById('mmenu').classList.contains('open')); }
  function closeMenu(){ setMenu(false); }

  document.querySelectorAll('#mmenu a').forEach(link=>{
    link.addEventListener('click', closeMenu);
  });

  // ===== Google Maps erst auf Klick laden =====
  // Vor dem Klick steht nur ein Platzhalter in der Karte - es geht keine einzige
  // Anfrage an Google raus. Die Einwilligung gilt fuer beide Karten und nur fuer
  // diesen Besuch: sessionStorage wird beim Schliessen des Tabs geleert.
  function karteEinsetzen(box){
    if(box.dataset.geladen) return;
    box.dataset.geladen = '1';
    const rahmen = document.createElement('iframe');
    rahmen.src = box.dataset.mapSrc;
    rahmen.title = box.dataset.mapTitle;
    rahmen.loading = 'lazy';
    rahmen.referrerPolicy = 'no-referrer-when-downgrade';
    box.replaceChildren(rahmen);
  }
  function kartenLaden(){
    // Privates Surfen kann sessionStorage sperren - die Karten sollen trotzdem laden.
    try{ sessionStorage.setItem('kartenOk','1'); }catch(e){}
    document.querySelectorAll('.loc-map[data-map]').forEach(karteEinsetzen);
  }
  try{
    if(sessionStorage.getItem('kartenOk') === '1') kartenLaden();
  }catch(e){}

  function openLegal(e, id){
    e.preventDefault();
    rechtstextOeffnen(id);
  }
  function rechtstextOeffnen(id){
    const m = document.getElementById(id);
    if(m) m.classList.add('open');
  }
  function closeLegal(id){
    const m = document.getElementById(id);
    if(m) m.classList.remove('open');
  }
  /* Die Rechtstexte stehen nur in index.html. Die Fusszeilen der Unterseiten
     verlinken deshalb auf index.html#impressum bzw. #datenschutz — hier wird
     daraus wieder das Fenster. Nebenbei sind die beiden damit ueberhaupt
     erst verlinkbar, bisher ging das nur ueber den Klick in der Fusszeile. */
  function rechtstextAusHash(){
    const id = location.hash.slice(1);
    if(id === 'datenschutz' || id === 'impressum') rechtstextOeffnen(id);
  }
  rechtstextAusHash();
  window.addEventListener('hashchange', rechtstextAusHash);
  document.addEventListener('keydown', function(e){
    if(e.key === 'Escape'){
      document.querySelectorAll('.legal-modal.open').forEach(m => m.classList.remove('open'));
      closeMenu();
    }
  });

  // SimplyForms nimmt die Anfrage entgegen und leitet sie per Mail weiter.
  // Der Dienst speichert nichts; leer lassen faellt auf das E-Mail-Programm zurueck.
  const FORM_ENDPOINT = 'https://api.simplyforms.app/v1/forms/rZ1_KMinTYGx7huMgvStYA';

  // Wer aus einer Kurskarte kommt, findet die Anfrage schon vorformuliert vor.
  // Eigenen Text des Besuchers nie ueberschreiben, eine unveraenderte Vorlage schon.
  let kursVorlage = '';
  // Steht hier etwas, traegt die Mail diesen Betreff statt "Kontaktanfrage".
  // Gesetzt wird er aus data-betreff am angeklickten Knopf; Knoepfe ohne das
  // Attribut raeumen ihn wieder weg.
  let betreffVorlage = '';
  const EINZEL_VORLAGEN = {
    'Personal Training':
      'Hallo Marco, ich interessiere mich für ein Personal Training. Wann hättest du Zeit?',
    'Online Personal Training':
      'Hallo Marco, ich interessiere mich für ein Online Personal Training. Wann hättest du Zeit?',
    'Gutschein Personal Training':
      'Hallo Marco, ich möchte einen Gutschein für 1 Einzelstunde Personal Training verschenken. Bitte schick mir dazu die Rechnung.',
    'Calisthenics 1:1':
      'Hallo Marco, ich interessiere mich für Calisthenics-Training. Wann hättest du Zeit?',
    'Calisthenics online':
      'Hallo Marco, ich interessiere mich für Calisthenics online. Wann hättest du Zeit?',
    'Tricking 1:1':
      'Hallo Marco, ich interessiere mich für Tricking-Training. Wann hättest du Zeit?',
    'Tricking online':
      'Hallo Marco, ich interessiere mich für Tricking online. Wann hättest du Zeit?'
  };

  document.querySelectorAll('[data-kurs]').forEach(function(btn){
    btn.addEventListener('click', function(){
      betreffVorlage = btn.dataset.betreff || '';
      const msg = document.getElementById('cf-message');
      if(!msg) return;
      const aktuell = msg.value.trim();
      if(aktuell === '' || aktuell === kursVorlage){
        const k = btn.dataset.kurs;
        // Einzelangebote haben einen eigenen Satz; alles andere ist ein
        // Gruppenkurs und bekommt den Probetrainings-Satz. Ohne diese Liste
        // stuende bei neuen Angeboten "... Probetraining in der Online
        // Personal Training" im Formular.
        kursVorlage = EINZEL_VORLAGEN[k]
          || ('Hallo Marco, ich interessiere mich für ein kostenloses Probetraining in der '
              + k + '. Wann wäre das möglich?');
        msg.value = kursVorlage;
      }
    });
  });

  /* Auf calisthenics.html und tricking.html gibt es kein Formular. Die Knoepfe
     dort fuehren mit ?anfrage=<Angebot> hierher, die Vorlage muss also ueber
     die Adresse mitkommen. Nur bekannte Angebote werden uebernommen — sonst
     koennte man sich per Link einen beliebigen Betreff zusammenbauen. */
  (function(){
    let p = null;
    try{ p = new URLSearchParams(location.search).get('anfrage'); }catch(e){}
    if(!p || !EINZEL_VORLAGEN[p]) return;
    const msg = document.getElementById('cf-message');
    if(!msg || msg.value.trim() !== '') return;
    // Nur den Text vorbelegen, nicht den Betreff: der bleibt wie bei den
    // Knoepfen auf der Startseite "Kontaktanfrage".
    kursVorlage = EINZEL_VORLAGEN[p];
    msg.value = kursVorlage;
  })();

  const cf = document.getElementById('contactForm');
  if(cf){
    const status   = document.getElementById('formStatus');
    const fallback = document.getElementById('formFallback');
    const copyBtn  = document.getElementById('formCopy');
    let lastText = '';

    cf.addEventListener('submit', async function(e){
      e.preventDefault();
      const name    = document.getElementById('cf-name').value.trim();
      const email   = document.getElementById('cf-email').value.trim();
      const message = document.getElementById('cf-message').value.trim();
      lastText = 'Name: ' + name + '\nE-Mail: ' + email + '\n\nNachricht:\n' + message;

      // Spamfalle: ausgefuellt heisst Bot. Nichts senden, aber auch nichts verraten.
      const hp = document.getElementById('cf-hp');
      if(hp && hp.value){
        cf.reset();
        status.textContent = 'Danke! Deine Nachricht ist angekommen — ich melde mich zeitnah.';
        return;
      }

      // Betreff, damit die Mail zuordenbar im Postfach liegt
      const subj = document.getElementById('cf-subject');
      if(subj){
        const thema = betreffVorlage || 'Kontaktanfrage';
        subj.value = name ? (thema + ' von ' + name) : (thema + ' über die Website');
      }

      if(FORM_ENDPOINT){
        status.textContent = 'Wird gesendet …';
        try{
          const res = await fetch(FORM_ENDPOINT, {
            method:'POST',
            headers:{'Accept':'application/json'},
            body:new FormData(cf)
          });
          if(!res.ok) throw new Error(res.status);
          cf.reset();
          status.textContent = 'Danke! Deine Nachricht ist angekommen — ich melde mich zeitnah.';
          fallback.hidden = true;
          return;
        }catch(err){
          status.textContent = 'Das hat gerade nicht geklappt.';
          fallback.hidden = false;
          return;
        }
      }

      // Kein Endpoint hinterlegt: E-Mail-Programm oeffnen und Notausgang anbieten
      const subject = encodeURIComponent((betreffVorlage || 'Kontaktanfrage') + ' von ' + name);
      window.location.href = 'mailto:eltwisto.marco@gmail.com?subject=' + subject
                           + '&body=' + encodeURIComponent(lastText);
      status.textContent = 'Öffnet dein E-Mail-Programm …';
      setTimeout(()=>{ fallback.hidden = false; }, 1500);
    });

    if(copyBtn){
      copyBtn.addEventListener('click', async function(){
        const text = lastText || '';
        try{
          await navigator.clipboard.writeText(text);
          copyBtn.textContent = 'Kopiert ✓';
        }catch(err){
          // Aeltere Browser bzw. fehlende Zwischenablage-Freigabe
          const tmp = document.createElement('textarea');
          tmp.value = text;
          tmp.setAttribute('readonly','');
          tmp.style.cssText = 'position:absolute;left:-9999px;top:0;';
          document.body.appendChild(tmp);
          tmp.select();
          const ok = document.execCommand('copy');
          document.body.removeChild(tmp);
          copyBtn.textContent = ok ? 'Kopiert ✓' : 'Bitte von Hand kopieren';
        }
        setTimeout(()=>{ copyBtn.textContent = 'Nachricht kopieren'; }, 2500);
      });
    }
  }
