/* Moteur, étape 1 : 3 curseurs -> profil le plus proche (mêmes calculs que la page de recommandation) */
(function(){
const K={"C": {"a1": [-5.404, -0.846, -0.587, -0.436, -0.335, -0.253, -0.185, -0.124, -0.071, -0.023, 0.021, 0.068, 0.117, 0.168, 0.223, 0.286, 0.356, 0.444, 0.562, 0.763, 4.502], "a2": [-2.968, -0.576, -0.488, -0.436, -0.389, -0.346, -0.301, -0.255, -0.206, -0.153, -0.097, -0.037, 0.031, 0.102, 0.181, 0.267, 0.368, 0.488, 0.648, 0.901, 3.576], "a3": [-4.605, -0.661, -0.45, -0.334, -0.256, -0.196, -0.146, -0.103, -0.066, -0.028, 0.009, 0.047, 0.087, 0.132, 0.179, 0.231, 0.293, 0.366, 0.467, 0.625, 3.586]}, "P": {"Divertissement léger": {"c": [-0.04, -0.3, -0.01], "col": "#E69F00", "part": "43 %"}, "Grand spectacle": {"c": [0.54, -0.02, 0.14], "col": "#0072B2", "part": "21 %"}, "Cinéphiles du consensus": {"c": [-0.02, 0.73, 0.24], "col": "#009E73", "part": "15 %"}, "Art et essai": {"c": [-0.89, -0.02, 0.03], "col": "#D55E00", "part": "12 %"}, "Polars et thrillers": {"c": [0.15, 0.29, -0.72], "col": "#56B4E9", "part": "9 %"}}};
function vs(a,v){const p=50+45*(v/100),q=K.C[a],i=Math.min(19,Math.floor(p/5)),t=(p-5*i)/5;return q[i]+t*(q[i+1]-q[i])}
function init(){
  const root=document.getElementById('moteur'); if(!root) return;
  const inputs=[...root.querySelectorAll('input[type=range]')];
  const nom=root.querySelector('.m-nom'), cert=root.querySelector('.m-cert'), bars=root.querySelector('.m-bars');
  const names=Object.keys(K.P);
  bars.innerHTML=names.map(n=>`<div class="m-row" data-n="${n}"><span class="m-n">${n}</span><div class="m-bar"><i style="background:${K.P[n].col}"></i></div><span class="m-v">0 %</span></div>`).join('');
  function upd(){
    const v=inputs.map(i=>+i.value);
    const pos=[0,1,2].map(i=>vs('a'+(i+1),v[i]));
    const cl=names.map(n=>({n,...K.P[n],d:Math.hypot(K.P[n].c[0]-pos[0],K.P[n].c[1]-pos[1],K.P[n].c[2]-pos[2])})).sort((a,b)=>a.d-b.d);
    const w=cl.map(c=>Math.exp(-(c.d**2)/(2*.35**2))),T=w.reduce((a,b)=>a+b,0)||1;
    const [p1,p2]=cl,ra=p1.d/p2.d;
    nom.textContent=p1.n; nom.style.color=p1.col;
    cert.textContent=ra<.6?`Profil net · ${p1.part} des spectateurs`:ra<.85?`Proche aussi de : ${p2.n}`:`À la frontière avec : ${p2.n}`;
    cl.forEach((c,k)=>{const row=bars.querySelector(`[data-n="${c.n}"]`);const p=Math.round(100*w[k]/T);
      row.style.order=k; row.querySelector('i').style.width=p+'%'; row.querySelector('.m-v').textContent=p+' %';});
  }
  inputs.forEach(i=>{
    i.addEventListener('input',upd);
    // rend la main au clavier de la présentation dès qu'on lâche le curseur
    const release=()=>setTimeout(()=>i.blur(),0);
    i.addEventListener('change',release); i.addEventListener('pointerup',release); i.addEventListener('mouseup',release);
  });
  upd();
}
if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();
