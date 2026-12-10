// Animations liées aux apparitions (fragments) — slide 3 « TMDB, notre base de référence »
// - svg.chargement : les flèches se tracent, puis des points vont des logos vers TMDB, en boucle ;
// - [data-h0] : le fond gris garde sa hauteur de départ, puis s'agrandit à l'étape data-grow-at.
(function () {
  const NS = "http://www.w3.org/2000/svg";

  function demarrer(svg) {
    if (svg.dataset.lance) return;
    svg.dataset.lance = "1";
    const lignes = [...svg.querySelectorAll("line")];
    lignes.forEach(l => {
      const L = Math.hypot(l.x2.baseVal.value - l.x1.baseVal.value, l.y2.baseVal.value - l.y1.baseVal.value);
      l.dataset.marker = l.getAttribute("marker-end") || "";
      l.removeAttribute("marker-end");
      l.style.transition = "none";
      l.style.strokeDasharray = L; l.style.strokeDashoffset = L;
      l.getBoundingClientRect();
      l.style.transition = "stroke-dashoffset .7s ease-out";
      l.style.strokeDashoffset = 0;
    });
    svg._minuteur = setTimeout(() => {
      lignes.forEach((l, k) => {
        if (l.dataset.marker) l.setAttribute("marker-end", l.dataset.marker);
        const x1 = l.x1.baseVal.value, y1 = l.y1.baseVal.value, x2 = l.x2.baseVal.value, y2 = l.y2.baseVal.value;
        const L = Math.hypot(x2 - x1, y2 - y1), fx = x1 + (x2 - x1) * (L - 22) / L, fy = y1 + (y2 - y1) * (L - 22) / L;
        for (let d = 0; d < 2; d++) {
          const c = document.createElementNS(NS, "circle");
          c.setAttribute("r", "8"); c.setAttribute("fill", "#1e8449"); c.setAttribute("opacity", "0"); c.classList.add("paquet");
          const m = document.createElementNS(NS, "animateMotion");
          m.setAttribute("path", `M${x1},${y1} L${fx},${fy}`); m.setAttribute("dur", "1.6s");
          m.setAttribute("repeatCount", "indefinite"); m.setAttribute("begin", "indefinite");
          const o = document.createElementNS(NS, "animate");
          o.setAttribute("attributeName", "opacity"); o.setAttribute("values", "0;1;1;0"); o.setAttribute("keyTimes", "0;0.15;0.75;1");
          o.setAttribute("dur", "1.6s"); o.setAttribute("repeatCount", "indefinite"); o.setAttribute("begin", "indefinite");
          c.append(m, o); svg.appendChild(c);
          const retard = k * 0.2 + d * 0.8;
          m.beginElementAt(retard); o.beginElementAt(retard);
        }
      });
    }, 700);
  }

  function arreter(svg) {
    if (!svg.dataset.lance) return;
    delete svg.dataset.lance;
    clearTimeout(svg._minuteur);
    svg.querySelectorAll(".paquet").forEach(c => c.remove());
    svg.querySelectorAll("line").forEach(l => {
      if (l.dataset.marker) l.setAttribute("marker-end", l.dataset.marker);
      l.style.transition = "none"; l.style.strokeDasharray = ""; l.style.strokeDashoffset = "";
    });
  }


  // Slide 10 : petite matrice de nombres qui défilent sous la flèche ACP (≈ 2 s), puis s'efface
  function calcul(el, on) {
    if (!on) { clearInterval(el._t); clearTimeout(el._f); el.innerHTML = ""; el.style.opacity = ""; delete el.dataset.lance; return; }
    if (el.dataset.lance) return;
    el.dataset.lance = "1";
    el.style.cssText += ";font:500 20px/1.35 'Roboto Mono',ui-monospace,Menlo,Consolas,monospace;color:#8A94A6;text-align:right;white-space:pre;transition:opacity .6s";
    const tirage = () => { let t = ""; for (let r = 0; r < 4; r++) { const l = [];
      for (let c = 0; c < 3; c++) l.push(((Math.random() * 2 - 1) * (c ? 1 : 3)).toFixed(2).padStart(5)); t += l.join(" ") + "\n"; } return t; };
    el.textContent = tirage(); el.style.opacity = "1";
    el._t = setInterval(() => { el.textContent = tirage(); }, 70);
    el._f = setTimeout(() => { clearInterval(el._t); el.style.opacity = "0"; }, 2000);
  }

  function synchroniser() {
    document.querySelectorAll(".reveal .slides>section").forEach(sec => {
      const actif = sec === Reveal.getCurrentSlide();
      sec.querySelectorAll("svg.chargement").forEach(svg =>
        (actif && svg.classList.contains("visible")) ? demarrer(svg) : arreter(svg));
      sec.querySelectorAll(".calcul").forEach(el => calcul(el, actif && el.classList.contains("visible")));
      sec.querySelectorAll("[data-h0]").forEach(el => {
        const etape = sec.querySelector(`.fragment[data-fragment-index="${el.dataset.growAt}"]`);
        el.style.height = (etape && etape.classList.contains("visible")) ? el.dataset.h1 : el.dataset.h0 + "px";
      });
    });
  }

  document.querySelectorAll("[data-h0]").forEach(el => {
    el.dataset.h1 = el.style.height;
    el.style.height = el.dataset.h0 + "px";
    el.style.transition = "height .6s ease";
  });

  // Slides 10 ↔ 11 (même mise en page) : pas de transition entre elles, seul le cadre rouge apparaît
  const PAIRE = ["axes", "a353e631"];
  Reveal.on("beforeslidechange", ev => {
    const de = Reveal.getCurrentSlide(), vers = Reveal.getSlide(ev.indexh, ev.indexv || 0);
    const sansTransition = de && vers && PAIRE.includes(de.id) && PAIRE.includes(vers.id);
    PAIRE.forEach(id => { const s = document.getElementById(id); if (!s) return;
      if (sansTransition) s.setAttribute("data-transition", "none"); else s.removeAttribute("data-transition"); });
  });

  ["ready", "slidechanged", "fragmentshown", "fragmenthidden"].forEach(ev => Reveal.on(ev, synchroniser));
  if (Reveal.isReady()) synchroniser();
})();
