// Mode « diapo » de la page du moteur, activé par moteur/index.html#diapo (slide 17).
// Le calcul reste celui de la page (mettreAJour) : ce script déplace les vrais curseurs
// dans une mise en page 16:9 et recopie les résultats que la page vient de calculer.
(function () {
  if (location.hash !== "#diapo") return;
  document.documentElement.classList.add("diapo");
  const css = document.createElement("link");
  css.rel = "stylesheet"; css.href = "diapo.css";
  document.head.appendChild(css);

  const $ = id => document.getElementById(id);
  const CURSEURS = [["a1", "Type de cinéma", "Intimiste", "Blockbusters"], ["a2", "Exigence", "Films légers", "Films encensés"],
                    ["a3", "Ambiance", "Polars", "Familial"], ["a4", "Petit plus", "Horreur", "Romance"]];

  const carte = document.createElement("div");
  carte.className = "dp";
  carte.innerHTML = `<div class="left"><h1>Vos goûts</h1><div id="d-curseurs"></div></div>
<div class="right"><div class="lab">Votre profil</div><div id="d-nom"></div><div id="d-cert"></div><div id="d-barres"></div>
<div class="b2"><div class="bx"><div class="lab">Site de notation</div><div class="nm" id="d-site"></div><div class="d" id="d-site-v"></div></div>
<div class="bx"><div class="lab">Streaming</div><div class="nm" id="d-strm"></div><div class="d" id="d-strm-v"></div></div></div>
<div class="fl"><div class="lab">Films · ★ valeurs sûres · ◆ découvertes</div><div id="d-films"></div></div></div>`;
  document.body.appendChild(carte);

  // Les vrais curseurs de la page sont déplacés ici (mêmes id, mêmes écouteurs)
  CURSEURS.forEach(([id, titre, g, d]) => {
    const bloc = document.createElement("div");
    bloc.className = "s";
    bloc.innerHTML = `<div class="t">${titre}</div>`;
    const input = $(id);
    bloc.appendChild(input);
    bloc.insertAdjacentHTML("beforeend", `<div class="b"><span>${g}</span><span>${d}</span></div>`);
    $("d-curseurs").appendChild(bloc);
    // Une fois le curseur lâché, les flèches du clavier reviennent à la présentation
    ["change", "pointerup", "mouseup", "touchend"].forEach(ev => input.addEventListener(ev, () => input.blur()));
  });

  function rendre() {
    const nom = $("profil-nom");
    $("d-nom").textContent = nom.textContent;
    $("d-nom").style.color = nom.style.color;

    const lignes = [...document.querySelectorAll("#barres .barre")];
    const second = lignes[1] ? lignes[1].querySelector("span").textContent : "";
    const cert = $("profil-certitude").textContent;
    const part = cert.match(/^Profil net \((.+) des spectateurs\)/);
    $("d-cert").textContent = part ? `Profil net · ${part[1]} des spectateurs`
      : cert.startsWith("Plutôt") ? `Proche aussi de : ${second}` : `À la frontière avec : ${second}`;
    $("d-barres").innerHTML = lignes.map(l => {
      const [n, , v] = l.children, plein = l.querySelector(".plein");
      return `<div class="row"><span class="n">${n.textContent}</span><div class="bar"><i style="width:${plein.style.width};background:${plein.style.background}"></i></div><span class="v">${v.textContent}</span></div>`;
    }).join("");

    const val = sel => { const e = document.querySelector(sel); return e ? e.textContent : ""; };
    $("d-site").textContent = $("plateforme-nom").textContent;
    $("d-site").style.color = $("plateforme-nom").style.color;
    $("d-site-v").textContent = "Proximité de goût : " + val("#plateforme-barres .val");
    $("d-strm").textContent = $("streaming-nom").textContent;
    $("d-strm").style.color = $("streaming-nom").style.color;
    $("d-strm-v").textContent = "Ses films : " + val("#streaming-barres .val") + " étoile";

    const film = (li, signe) => {
      const an = (li.querySelector(".meta") || {}).textContent || "";
      const m = an.match(/^\((\d{4})/);
      return `<div>${signe} ${li.querySelector("strong").textContent}${m ? ` (${m[1]})` : ""}</div>`;
    };
    $("d-films").innerHTML = [...document.querySelectorAll("#incontournables li")].slice(0, 3).map(li => film(li, "★")).join("") +
      [...document.querySelectorAll("#films li")].slice(0, 2).map(li => film(li, "◆")).join("");
  }
  ["a1", "a2", "a3", "a4"].forEach(id => $(id).addEventListener("input", rendre));
  rendre();

  // Touches de navigation : renvoyées à la présentation (la page est dans un cadre)
  const NAV = { ArrowRight: "next", ArrowDown: "next", PageDown: "next", " ": "next", ArrowLeft: "prev", ArrowUp: "prev",
                PageUp: "prev", Escape: "overview", o: "overview", O: "overview", b: "pause", B: "pause", ".": "pause", s: "notes", S: "notes" };
  document.addEventListener("keydown", e => {
    if (e.target.tagName === "INPUT" || !NAV[e.key] || window.parent === window) return;
    e.preventDefault();
    window.parent.postMessage({ revealNav: NAV[e.key] }, "*");
  });
})();
