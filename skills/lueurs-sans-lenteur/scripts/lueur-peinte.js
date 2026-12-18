// Lueurs peintes une fois (PROMPT-20261207-004, 2026-12-16), chargé par toutes les pages (`gabarit.page`, `defer`).
// Les lueurs blanches des textes (`text-shadow`, 8 ombres héritées de la racine des artboards) et des boîtes que l'export n'a pas
// cuites (`box-shadow` à flou : boîtes zoomées des écrans 1 et 3, pilules qui passent à la ligne) se recalculaient à chaque image
// sous WebKit : la page restait figée au défilement. Ici, une fois les polices chargées, chacune est dessinée une seule fois dans un
// `<canvas>` gardé, enfant de son élément (`position:absolute; z-index:-1`, élément en `isolation:isolate`) : peint au-dessus du fond
// de l'élément et sous son texte, comme l'ombre de texte ; l'ombre de boîte n'existe que hors de la boîte, la boîte y est donc
// découpée. L'élément perd alors son `text-shadow` et ses ombres extérieures en ligne ; le texte reste un vrai texte. Sans
// JavaScript, la page garde ses lueurs CSS. Repeint quand la largeur change (temporisé), quand une police arrive ; un élément
// peint qui change de taille est redessiné seul, aussitôt (`changees`).
// Densité : textes à 1 pixel de canevas par pixel CSS de l'écran (la lueur est lisse) ; boîtes à la densité de l'écran, bornée à 2
// (à 1, la découpe de la boîte laissait un liseré clair de 1 px tout autour). Mesuré (rapport du 2026-12-16) : PNG en
// `border-image` 3 à 8 s et jusqu'à 43 Mo par page, canevas gardés 0,1 à 0,3 s.
// Écarts acceptés (choix du client, 2026-12-16) : un texte de plusieurs lignes dont la lueur d'une ligne passait sur les jambages
// de la précédente ; halo à peine différent du flou CSS.
// Laissés en CSS : élément tourné, ombre animée ou qui change au survol (règle `:hover`, transition), boîte qui rogne son contenu
// (`overflow`), élément statique qui contient un élément posé en absolu (le passer en `relative` le déplacerait), élément vide
// (`input`, `img`), élément dans une mise en colonnes (`columns`).
(function () {
  if (!window.CanvasRenderingContext2D || !window.Promise) return;
  var BUDGET = 96e6;        // octets de canevas au plus (4 par pixel) ; au-delà, les éléments restants gardent leur lueur CSS
  var COTE_MAX = 4096;      // côté d'un canevas (limite de Safari sur iPhone)
  var VIDES = /^(INPUT|IMG|TEXTAREA|SELECT|HR|BR|VIDEO|IFRAME|CANVAS|OBJECT|EMBED|AUDIO)$/;
  var poses = [];           // { el, avant: {prop: [valeur, priorité]}, canevas: [] }
  var parPose = new Map(), octetsPoses = 0;
  var enCours = false, encore = false, minuteur = 0, largeurVue = 0, observateur = null;

  // ── lecture des ombres calculées ─────────────────────────────────────────────────────────────────────────────────────────
  function ombres(v) {
    if (!v || v === 'none') return [];
    return v.split(/,(?![^(]*\))/).map(function (s) {
      s = s.trim();
      var couleur = (s.match(/rgba?\([^)]*\)|#[0-9a-f]{3,8}|transparent/i) || ['rgb(0,0,0)'])[0];
      var reste = s.replace(couleur, ' ');
      var n = (reste.match(/-?[\d.]+(?:e-?\d+)?px|-?[\d.]+(?=\s|$)/g) || []).map(parseFloat);
      return { couleur: couleur, x: n[0] || 0, y: n[1] || 0, flou: n[2] || 0, etendue: n[3] || 0, inset: /\binset\b/.test(reste) };
    });
  }
  function visibleCouleur(c) { return !/^transparent$/i.test(c) && !/rgba\([^)]*,\s*0\)$/.test(c); }

  // Sélecteurs dont une règle d'état (:hover…) change une ombre : ces éléments gardent la leur.
  function sensibles() {
    var liste = [], etat = /:(hover|focus|focus-visible|focus-within|active|checked|target)\b|\[open\]/;
    function parcourir(regles) {
      for (var i = 0; i < regles.length; i++) {
        var r = regles[i];
        if (r.cssRules && !r.selectorText) { try { parcourir(r.cssRules); } catch (e) {} continue; }
        if (!r.selectorText || !r.style) continue;
        if (!(r.style.boxShadow || r.style.textShadow || r.style.getPropertyValue('box-shadow') || r.style.getPropertyValue('text-shadow'))) continue;
        r.selectorText.split(/,(?![^(]*\))/).forEach(function (sel) {
          if (!etat.test(sel)) return;
          var nu = sel.replace(/:(hover|focus|focus-visible|focus-within|active|checked|target)\b/g, '').replace(/\[open\]/g, '').trim();
          try { document.querySelector(nu || '*'); liste.push(nu || '*'); } catch (e) {}
        });
      }
    }
    for (var i = 0; i < document.styleSheets.length; i++) { try { parcourir(document.styleSheets[i].cssRules); } catch (e) {} }
    return liste;
  }
  function anime(el, s) {
    if (/(^|,\s*)(all|box-shadow|text-shadow)\b/.test(s.transitionProperty) && s.transitionDuration.split(',').some(function (d) { return parseFloat(d) > 0; })) return true;
    if (s.animationName === 'none' || !el.getAnimations) return false;
    return el.getAnimations().some(function (a) {
      return a.effect && a.effect.getKeyframes && a.effect.getKeyframes().some(function (k) { return 'boxShadow' in k || 'textShadow' in k; });
    });
  }

  // Échelle de l'élément dans la fenêtre (zoom des artboards, `scale`) ; null s'il est tourné ou penché.
  function echelleDe(el) {
    var p = document.createElement('div');
    p.style.cssText = 'position:absolute;left:0;top:0;width:100px;height:0;visibility:hidden;margin:0;padding:0;border:0;transform:none;zoom:1';
    el.appendChild(p);
    var r = p.getBoundingClientRect();
    p.remove();
    if (!(r.width > 0) || r.height > 0.5) return null;
    return r.width / 100;
  }

  function rayons(s, w, h) {
    function un(v) {
      var p = v.split(/\s+/).map(function (x, i) { return /%$/.test(x) ? parseFloat(x) / 100 * (i ? h : w) : parseFloat(x) || 0; });
      if (/%$/.test(v.split(/\s+/)[0]) && p.length === 1) p.push(parseFloat(v) / 100 * h);
      return { x: p[0], y: p.length > 1 ? p[1] : p[0] };
    }
    var r = [un(s.borderTopLeftRadius), un(s.borderTopRightRadius), un(s.borderBottomRightRadius), un(s.borderBottomLeftRadius)];
    var f = Math.min(1, w / (r[0].x + r[1].x || 1), w / (r[3].x + r[2].x || 1), h / (r[0].y + r[3].y || 1), h / (r[1].y + r[2].y || 1));
    return r.map(function (c) { return { x: c.x * f, y: c.y * f }; });
  }
  function etendre(r, e) {   // rayon d'une ombre étendue (CSS Backgrounds 3, § ombre étendue)
    function a(v) { if (v <= 0 || e === 0) return Math.max(0, v); var q = v / Math.abs(e); return Math.max(0, v + e * (q < 1 ? 1 + Math.pow(q - 1, 3) : 1)); }
    return r.map(function (c) { return { x: a(c.x), y: a(c.y) }; });
  }
  function chemin(x, X, Y, w, h, r) {
    x.beginPath();
    if (x.roundRect) x.roundRect(X, Y, w, h, r.map(function (c) { return { x: c.x, y: c.y }; }));
    else x.rect(X, Y, w, h);
  }

  function transformer(t, mode) {
    if (mode === 'uppercase') return t.toUpperCase();
    if (mode === 'lowercase') return t.toLowerCase();
    if (mode === 'capitalize') return t.charAt(0).toUpperCase() + t.slice(1);
    return t;
  }

  // ── relevé (lectures seules) ─────────────────────────────────────────────────────────────────────────────────────────────
  function relever() {
    var sens = sensibles();
    function garde(el) { return sens.some(function (sel) { try { return el.matches(sel); } catch (e) { return false; } }); }
    var hotes = new Map();
    function hote(el) {
      var h = hotes.get(el);
      if (!h) { h = { el: el, s: getComputedStyle(el), textes: [], boite: null }; hotes.set(el, h); }
      return h;
    }
    // Textes : chaque nœud de texte dont l'élément porte une ombre floue ; l'hôte est le premier ancêtre qui n'est pas en ligne.
    var marche = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (var n = marche.nextNode(); n; n = marche.nextNode()) {
      if (!n.textContent.trim()) continue;
      var el = n.parentElement;
      if (!el || el.closest('svg, template, script, style, textarea, select, option, canvas, noscript')) continue;
      var s = getComputedStyle(el);
      if (s.visibility !== 'visible') continue;
      var liste = ombres(s.textShadow);
      if (!liste.some(function (o) { return o.flou > 0 && visibleCouleur(o.couleur); })) continue;
      if (!el.getClientRects().length || anime(el, s) || garde(el)) continue;
      var h = el;
      while (h.parentElement && getComputedStyle(h).display === 'inline') h = h.parentElement;
      hote(h).textes.push({ noeud: n, el: el, s: s, liste: liste });
    }
    // Boîtes : ombre extérieure floue, pas déjà cuite par l'export (border-image), qui ne rogne pas son contenu.
    var tous = document.body.getElementsByTagName('*');
    for (var i = 0; i < tous.length; i++) {
      var e = tous[i];
      if (e instanceof SVGElement || VIDES.test(e.tagName) || e.closest('template')) continue;
      var se = getComputedStyle(e);
      if (se.boxShadow === 'none' || se.borderImageSource !== 'none' || se.visibility !== 'visible') continue;
      if (se.overflowX !== 'visible' || se.overflowY !== 'visible') continue;
      var lo = ombres(se.boxShadow);
      if (!lo.some(function (o) { return !o.inset && o.flou > 0 && visibleCouleur(o.couleur); })) continue;
      if (e.getClientRects().length !== 1 || anime(e, se) || garde(e)) continue;
      hote(e).boite = lo;
    }
    var travaux = [];
    hotes.forEach(function (h) {
      var el = h.el, s = h.s;
      if (VIDES.test(el.tagName) || !el.getClientRects().length) return;
      if (s.display === 'inline' || s.display === 'contents' || /^table-(row|column|header|footer)/.test(s.display)) return;   // cellules peintes (tableau de TPO)
      if (s.position === 'static') {
        var d = el.getElementsByTagName('*');
        for (var j = 0; j < d.length; j++) { var p = getComputedStyle(d[j]).position; if (p === 'absolute') return; }
      }
      for (var a = el.parentElement; a && a !== document.body; a = a.parentElement) {
        var sa = getComputedStyle(a);   // en colonnes (`columns`) : le canevas posé allongeait la liste (Photographie, +417 px)
        if (sa.columnCount !== 'auto' || sa.columnWidth !== 'auto') return;
      }
      var t = mesurer(el, s, h.textes, h.boite);
      if (t) travaux.push(t);
    });
    return travaux;
  }

  // Mesure d'un hôte (taille, échelle, place de chaque mot) : au relevé, puis à chaque changement de taille de l'élément peint
  // (`textes` et `boite` gardés du relevé : l'élément a perdu ses ombres CSS).
  function mesurer(el, s, textes, boite) {
    var z = echelleDe(el);
    if (!z) return null;
    var r = el.getBoundingClientRect();
    var w = r.width / z, hh = r.height / z;
    var glyphes = [];
    textes.forEach(function (t) {
      var st = t.s, mode = st.textTransform, txt = t.noeud.textContent, re = /\S+/g, m;
      var police = st.fontStyle + ' ' + st.fontWeight + ' ' + st.fontSize + ' ' + st.fontFamily;
      var cle = t.liste.map(function (o) { return o.couleur + o.x + ',' + o.y + ',' + o.flou; }).join('|');
      while ((m = re.exec(txt))) {
        var rg = document.createRange();
        rg.setStart(t.noeud, m.index); rg.setEnd(t.noeud, m.index + m[0].length);
        var rects = rg.getClientRects();
        if (rects.length === 1) {
          glyphes.push({ t: transformer(m[0], mode), x: (rects[0].left - r.left) / z, y: (rects[0].top - r.top) / z, w: rects[0].width / z, police: police, ls: st.letterSpacing, cle: cle, liste: t.liste, el: t.el });
          continue;
        }
        // Mot coupé (césure, retour à la ligne dans le mot) : lettre par lettre.
        for (var k = m.index; k < m.index + m[0].length; k++) {
          var rc = document.createRange(); rc.setStart(t.noeud, k); rc.setEnd(t.noeud, k + 1);
          var q = rc.getClientRects()[0];
          if (q) glyphes.push({ t: transformer(txt[k], mode), x: (q.left - r.left) / z, y: (q.top - r.top) / z, w: q.width / z, police: police, ls: st.letterSpacing, cle: cle, liste: t.liste, el: t.el });
        }
      }
    });
    return {
      el: el, s: s, z: z, w: w, h: hh, glyphes: glyphes, boite: boite, textes: textes, bord: [parseFloat(s.borderLeftWidth) || 0, parseFloat(s.borderTopWidth) || 0],
      coupe: s.overflowX !== 'visible' || s.overflowY !== 'visible', rayons: rayons(s, w, hh)
    };
  }

  // ── dessin ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
  function portee(liste) {
    return Math.ceil(Math.max(0, Math.max.apply(null, liste.map(function (o) { return o.flou * 1.5 + Math.max(0, o.etendue) + Math.max(Math.abs(o.x), Math.abs(o.y)); })))) + 2;
  }

  // Un canevas de la zone [gauche, haut, droite, bas] (px CSS de l'élément) à `e` pixels par px ; `remplir(y)` y dessine les formes
  // (repère de l'élément), chaque ombre de `liste` en tombe seule (la forme est dessinée hors de l'image). Rend null si trop grand.
  function canevas(t, cadre, e) {
    var W = Math.ceil((cadre[2] - cadre[0]) * e), H = Math.ceil((cadre[3] - cadre[1]) * e);
    if (W > COTE_MAX || H > COTE_MAX || W < 1 || H < 1) return null;
    var c = document.createElement('canvas'); c.width = W; c.height = H;
    c.setAttribute('aria-hidden', 'true');
    c.setAttribute('data-lueur-canevas', '');
    // en `!important` : une feuille peut viser tous les enfants (FAQ : `.question *{position:static!important}` mettait le canevas
    // dans le flux, le panneau s'allongeait)
    c.style.cssText = ('position:absolute;left:' + (cadre[0] - t.bord[0]) + 'px;top:' + (cadre[1] - t.bord[1]) + 'px;width:' +
      (W / e) + 'px;height:' + (H / e) + 'px;z-index:-1;pointer-events:none;margin:0;padding:0;border:0;max-width:none;max-height:none;' +
      'transform:none;filter:none;opacity:1;animation:none;transition:none;display:block;visibility:visible').replace(/;/g, '!important;') + '!important';
    return c;
  }
  function ombrer(x, calque, liste, e, W) {
    var LOIN = W + 64;   // la forme est dessinée hors de l'image, seule son ombre y tombe
    for (var i = liste.length - 1; i >= 0; i--) {
      var o = liste[i];
      if (o.inset || !visibleCouleur(o.couleur)) continue;
      x.save();
      x.shadowColor = o.couleur; x.shadowBlur = o.flou * e;
      x.shadowOffsetX = LOIN + o.x * e; x.shadowOffsetY = o.y * e;
      x.drawImage(calque, -LOIN, 0);
      x.restore();
    }
  }

  // Ombres extérieures de la boîte, chacune de sa forme étendue, puis la boîte découpée.
  function dessinerBoite(t, e) {
    var dehors = t.boite.filter(function (o) { return !o.inset && visibleCouleur(o.couleur); });
    var m = portee(dehors), cadre = [-m, -m, t.w + m, t.h + m];
    var c = canevas(t, cadre, e);
    if (!c) return null;
    var x = c.getContext('2d'), calque = document.createElement('canvas');
    calque.width = c.width; calque.height = c.height;
    var y = calque.getContext('2d');
    dehors.slice().reverse().forEach(function (o) {
      y.setTransform(1, 0, 0, 1, 0, 0); y.clearRect(0, 0, c.width, c.height);
      y.setTransform(e, 0, 0, e, -cadre[0] * e, -cadre[1] * e);
      y.fillStyle = '#000';
      chemin(y, -o.etendue, -o.etendue, t.w + 2 * o.etendue, t.h + 2 * o.etendue, etendre(t.rayons, o.etendue));
      y.fill();
      ombrer(x, calque, [o], e, c.width);
    });
    x.save();
    x.setTransform(e, 0, 0, e, -cadre[0] * e, -cadre[1] * e);
    x.globalCompositeOperation = 'destination-out';
    chemin(x, 0, 0, t.w, t.h, t.rayons); x.fill();
    x.restore();
    calque.width = calque.height = 0;
    return c;
  }

  // Lueurs des textes, par groupe d'ombres identiques (rognées au cadre si l'élément rogne son contenu).
  function dessinerTextes(t, e) {
    var gauche = 0, haut = 0, droite = t.w, bas = t.h;
    var marge = portee([].concat.apply([], t.glyphes.map(function (g) { return g.liste; })));
    t.glyphes.forEach(function (g) {
      gauche = Math.min(gauche, g.x); droite = Math.max(droite, g.x + g.w);
      haut = Math.min(haut, g.y); bas = Math.max(bas, g.y + parseFloat(g.police.split(' ')[2]) * 1.5);
    });
    var cadre = t.coupe ? [0, 0, t.w, t.h] : [gauche - marge, haut - marge, droite + marge, bas + marge];
    var c = canevas(t, cadre, e);
    if (!c) return null;
    var x = c.getContext('2d'), calque = document.createElement('canvas');
    calque.width = c.width; calque.height = c.height;
    var y = calque.getContext('2d');
    var groupes = {};
    t.glyphes.forEach(function (g) { (groupes[g.cle] = groupes[g.cle] || []).push(g); });
    Object.keys(groupes).forEach(function (cle) {
      var gs = groupes[cle];
      y.setTransform(1, 0, 0, 1, 0, 0); y.clearRect(0, 0, c.width, c.height);
      y.setTransform(e, 0, 0, e, -cadre[0] * e, -cadre[1] * e);
      y.fillStyle = '#000'; y.textBaseline = 'alphabetic';
      var police = '';
      gs.forEach(function (g) {
        if (g.police !== police) { y.font = g.police; police = g.police; }
        if ('letterSpacing' in y) y.letterSpacing = g.ls === 'normal' ? '0px' : g.ls;
        var mt = y.measureText(g.t);
        var asc = mt.fontBoundingBoxAscent != null ? mt.fontBoundingBoxAscent : parseFloat(g.police.split(' ')[2]) * 0.8;
        y.fillText(g.t, g.x, g.y + asc);
      });
      x.save();
      if (t.coupe) {
        x.setTransform(e, 0, 0, e, -cadre[0] * e, -cadre[1] * e);
        chemin(x, 0, 0, t.w, t.h, t.rayons); x.clip();
        x.setTransform(1, 0, 0, 1, 0, 0);
      }
      ombrer(x, calque, gs[0].liste, e, c.width);
      x.restore();
    });
    calque.width = calque.height = 0;
    return c;
  }

  function poser(el, props, enregistrement) {
    Object.keys(props).forEach(function (p) {
      if (!(p in enregistrement.avant)) enregistrement.avant[p] = [el.style.getPropertyValue(p), el.style.getPropertyPriority(p)];
      el.style.setProperty(p, props[p], 'important');
    });
  }

  function retirer() {
    poses.forEach(function (p) {
      Object.keys(p.avant).forEach(function (k) {
        if (p.avant[k][0]) p.el.style.setProperty(k, p.avant[k][0], p.avant[k][1]); else p.el.style.removeProperty(k);
      });
      p.el.removeAttribute('data-lueur-peinte');
      (p.canevas || []).forEach(function (c) { c.remove(); c.width = c.height = 0; });
    });
    poses = [];
    parPose.clear();
  }

  function peindre() {
    if (enCours) { encore = true; return; }
    enCours = true;
    var debut = performance.now();
    if (observateur) observateur.disconnect();
    retirer();
    var travaux = relever(), octets = 0, n = 0;
    var dpr = Math.min(2, Math.max(1, window.devicePixelRatio || 1));
    var dessins = [];
    // Tous les dessins d'abord (le relevé reste juste : aucun style n'a encore changé), puis toutes les poses.
    travaux.forEach(function (t) {
      var d = dessiner(t, dpr);
      if (!d.cs.length || octets + d.octets > BUDGET) { d.cs.forEach(function (c) { c.width = c.height = 0; }); return; }
      octets += d.octets;
      dessins.push(d);
    });
    // Les descendants qui héritaient de l'ombre de texte de l'hôte sans être peints la gardent (texte de SVG, élément gardé).
    var peints = new Set();
    dessins.forEach(function (d) { peints.add(d.t.el); d.t.glyphes.forEach(function (g) { peints.add(g.el); }); });
    var heritiers = [];
    dessins.forEach(function (d) {
      if (!d.t.glyphes.length) return;
      var desc = d.t.el.getElementsByTagName('*');
      for (var i = 0; i < desc.length; i++) {
        if (peints.has(desc[i])) continue;
        var v = getComputedStyle(desc[i]).textShadow;
        if (v !== 'none') heritiers.push([desc[i], v]);
      }
    });
    dessins.forEach(function (d) {
      var t = d.t, p = { el: t.el, avant: {}, canevas: d.cs, t: t, octets: d.octets, taille: [t.w * t.z, t.h * t.z] };
      var props = { isolation: 'isolate' };
      if (t.s.position === 'static') props.position = 'relative';
      if (t.glyphes.length) props['text-shadow'] = 'none';
      if (d.boite) {
        var dedans = t.boite.filter(function (o) { return o.inset; }).map(function (o) {
          return o.couleur + ' ' + o.x + 'px ' + o.y + 'px ' + o.flou + 'px ' + o.etendue + 'px inset';
        });
        props['box-shadow'] = dedans.length ? dedans.join(', ') : 'none';
      }
      poser(t.el, props, p);
      d.cs.forEach(function (c) { t.el.appendChild(c); });
      // les éléments en ligne dont les lettres sont peintes ici perdent aussi leur ombre
      var vus = new Set([t.el]);
      t.glyphes.forEach(function (g) {
        if (vus.has(g.el)) return;
        vus.add(g.el);
        var q = { el: g.el, avant: {} };
        poser(g.el, { 'text-shadow': 'none' }, q);
        poses.push(q);
      });
      t.el.setAttribute('data-lueur-peinte', '');
      poses.push(p);
      parPose.set(t.el, p);
      n++;
    });
    heritiers.forEach(function (h) {
      if (getComputedStyle(h[0]).textShadow === h[1]) return;
      var q = { el: h[0], avant: {} };
      poser(h[0], { 'text-shadow': h[1] }, q);
      poses.push(q);
    });
    enCours = false;
    largeurVue = document.documentElement.clientWidth;
    window.__lueurPeinte = { elements: n, releves: travaux.length, octets: octets, ms: Math.round(performance.now() - debut) };
    octetsPoses = octets;
    if (window.ResizeObserver) {
      observateur = new ResizeObserver(changees);
      poses.forEach(function (p) { if (p.canevas) observateur.observe(p.el); });
    }
    document.dispatchEvent(new CustomEvent('lueur-peinte', { detail: window.__lueurPeinte }));
    if (encore) { encore = false; peindre(); }
  }

  function dessiner(t, dpr) {
    var cs = [], b = null;
    if (t.boite) { b = dessinerBoite(t, t.z * dpr); if (b) cs.push(b); }
    if (t.glyphes.length) { var g = dessinerTextes(t, t.z); if (g) cs.push(g); }
    return { t: t, cs: cs, boite: !!b, octets: cs.reduce(function (s, c) { return s + c.width * c.height * 4; }, 0) };
  }

  // Un élément peint a changé de taille (accordéon de la FAQ qui s'ouvre, texte qui passe à la ligne) : ses canevas sont redessinés
  // tout de suite, dans le rappel de l'observateur (après la mise en page, avant l'image), donc aucune image ne montre l'ancienne
  // lueur. Avant (2026-12-18), tout se repeignait 300 ms plus tard : la lueur du bas de l'ancien panneau restait en trait à travers
  // la réponse ouverte jusqu'au repeint (~2 s sur iPhone). Beaucoup d'éléments à la fois (largeur de la fenêtre) : repeint temporisé.
  function changees(entrees) {
    if (enCours) return;
    var dpr = Math.min(2, Math.max(1, window.devicePixelRatio || 1)), aFaire = [];
    entrees.forEach(function (en) {
      var p = parPose.get(en.target);
      if (!p) return;
      var r = p.el.getBoundingClientRect();
      if (Math.abs(r.width - p.taille[0]) > 0.5 || Math.abs(r.height - p.taille[1]) > 0.5) aFaire.push(p);
    });
    if (!aFaire.length) return;
    if (aFaire.length > 12) { plusTard(); return; }
    aFaire.forEach(function (p) {
      var t = mesurer(p.el, p.t.s, p.t.textes, p.t.boite);
      if (!t) { plusTard(); return; }
      var d = dessiner(t, dpr);
      if (!d.cs.length || octetsPoses - p.octets + d.octets > BUDGET) { d.cs.forEach(function (c) { c.width = c.height = 0; }); plusTard(); return; }
      p.canevas.forEach(function (c) { c.remove(); c.width = c.height = 0; });
      d.cs.forEach(function (c) { p.el.appendChild(c); });
      octetsPoses += d.octets - p.octets;
      p.canevas = d.cs; p.t = t; p.octets = d.octets; p.taille = [t.w * t.z, t.h * t.z];
    });
  }

  function plusTard() { clearTimeout(minuteur); minuteur = setTimeout(peindre, 300); }

  function demarrer() {
    var pret = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    pret.then(peindre);
    addEventListener('resize', function () { if (document.documentElement.clientWidth !== largeurVue) plusTard(); });
    if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', plusTard);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', demarrer); else demarrer();
})();
