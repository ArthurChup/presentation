// Slide 17 : la page du moteur est dans un cadre ; elle renvoie ici les touches de navigation.
window.addEventListener("message", e => {
  const a = e.data && e.data.revealNav;
  if (!a) return;
  if (a === "next") Reveal.next();
  else if (a === "prev") Reveal.prev();
  else if (a === "overview") Reveal.toggleOverview();
  else if (a === "pause") Reveal.togglePause();
  else if (a === "notes") { const n = Reveal.getPlugin("notes"); if (n) n.open(); }
});
// En quittant une slide, rendre le clavier à la présentation si le cadre l'avait
Reveal.on("slidechanged", () => {
  if (document.activeElement && document.activeElement.tagName === "IFRAME") { document.activeElement.blur(); window.focus(); }
});
