// Généré par outils/hauteur.py : répartit les 120 px du format 16:10 (ne pas modifier à la main).
(function () {
  if (/[?&]mesure/.test(location.search)) return;
  const D = {"cover": {"el": [[3, -32.1], [13, 34.3], [7, 34.3], [12, 34.3], [8, 34.3], [4, 34.3], [15, 34.3], [6, -85.7], [14, 34.3], [5, 34.3], [10, 34.3], [11, 34.3], [9, 34.3]], "lignes": []}, "barbie": {"el": [[8, 13.4], [9, -21.9], [10, -21.9], [11, -21.9], [12, -21.9], [13, -21.9], [7, 40.9], [4, 40.9], [5, -19.1], [6, -19.1], [3, -19.1]], "lignes": []}, "donnees": {"el": [[7, 50.3], [8, 50.3], [17, 50.3], [5, 69.7], [9, 69.7], [2, 9.7], [12, 69.7], [13, 69.7], [4, 69.7], [10, 9.7], [14, 69.7], [11, 9.7], [6, 69.7], [18, 69.7], [19, 69.7], [16, -50.3], [3, 69.7], [15, 9.7]], "lignes": [[21, [[69.7, 69.7], [69.7, 69.7], [69.7, 69.7], [69.7, 69.7]]]]}, "barbie-oppenheimer": {"el": [[2, 19.6], [3, 29.8], [4, 29.8], [5, 29.8], [6, 49.1]], "lignes": []}, "1e5c5e6c": {"el": [[5, -16.6], [3, 43.4], [4, 81.3], [2, 81.3], [6, 120.0]], "lignes": []}, "pop-moyens": {"el": [[2, 60.0], [3, 60.0]], "lignes": []}, "b4cf614a": {"el": [[2, 60.0], [3, 60.0]], "lignes": []}, "star-audience": {"el": [[2, 60.0], [3, 60.0]], "lignes": []}, "france-intl": {"el": [[1, 38.5]], "lignes": []}, "axes": {"el": [[2, 17.9], [4, -42.1], [6, 17.9], [5, 17.9], [9, 17.9]], "lignes": []}, "a353e631": {"el": [[2, 17.9], [7, 17.9], [4, -42.1], [6, 17.9], [5, 17.9]], "lignes": []}, "profils": {"el": [[4, 8.8], [5, 22.7], [6, 22.7], [8, 38.3], [2, 38.3], [7, -21.7]], "lignes": []}, "42517a2e": {"el": [[0, 60.0]], "lignes": []}, "moteur-v1": {"el": [[3, 36.3], [2, 78.2]], "lignes": []}, "moteur-v2": {"el": [[2, 60.0], [3, 60.0], [4, 60.0], [5, 60.0], [7, 60.0]], "lignes": []}, "36bea390": {"el": [[5, 34.0], [6, 34.0], [4, 34.0], [3, 34.0], [7, 34.0], [9, 34.0]], "lignes": []}, "moteur-v3": {"el": [[2, -75.5]], "lignes": []}, "conclusion": {"el": [[3, -29.2], [4, 56.6]], "lignes": []}};
  document.querySelectorAll('.reveal .slides>section').forEach(sec => {
    const d = D[sec.id]; if (!d) return;
    d.el.forEach(([j, dy]) => { const el = sec.children[j]; if (el) el.style.translate = '0 ' + dy + 'px'; });
    d.lignes.forEach(([j, ls]) => {
      const lignes = sec.children[j].querySelectorAll('line');
      ls.forEach(([d1, d2], k) => { const l = lignes[k];
        l.setAttribute('y1', +l.getAttribute('y1') + d1); l.setAttribute('y2', +l.getAttribute('y2') + d2); });
    });
  });
})();
