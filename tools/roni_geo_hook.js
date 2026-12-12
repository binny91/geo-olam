// ================= GEOGRAPHY ZONE (geo/geo-zone.js, Shadow DOM). Progress: S.geo (inside ronitGifted.v1); migrates once from geoOlam.v1 (roni) =================
let GEOZ = null;
function geoStat(){ const c = (S.geo && S.geo.ctry) || {}; return Object.values(c).filter(r => r && r.s >= 3).length; }
function geoView(){ return '<div id="geo-host" style="display:block"></div>'; }
function geoLoad(){ return window.GeoZone ? Promise.resolve() : new Promise((ok, no) => { const sc = document.createElement('script'); sc.src = 'geo/geo-zone.js?v=__GEOV__'; sc.onload = ok; sc.onerror = no; document.head.appendChild(sc); }); }
function geoAfter(){
  if (V.name !== 'geo' && GEOZ) GEOZ.stop();
  if (V.name === 'geo'){ const host = document.getElementById('geo-host');
    geoLoad().then(() => { if (!GEOZ) GEOZ = window.GeoZone({profile: 'roni', base: 'geo/', audio: 'audio/geo/', companion: '<span style="font-size:58px">🦉</span>', noGate: true,
      get: () => (S.geo = S.geo || {}), save: () => save(), exit: () => { V = {name: 'home'}; try { history.replaceState(null, '', location.pathname); } catch(e){} render(); }});
      window.GEOZ = GEOZ; return GEOZ.mount(host, V.sub); }); }
  if (V.name === 'parent' && V.unlocked && !document.getElementById('geo-par')){ const app = document.getElementById('app'), d = document.createElement('div');
    d.className = 'card'; d.id = 'geo-par'; d.style.margin = '14px 0'; d.innerHTML = '<b>🌍 גיאוגרפיה</b> · ' + geoStat() + '/194 מדינות מוכרות <button class="btn" data-a="geoparent">איפוס שיעורים / פתיחת הכל</button>';
    const foot = app.querySelector('.foot'); if (foot) foot.parentNode.insertBefore(d, foot); else app.appendChild(d); }
}
document.addEventListener('click', e => { const el = e.target.closest('[data-a=geozone],[data-a=geoparent]'); if (!el) return; e.stopPropagation();
  V = el.dataset.a === 'geoparent' ? {name: 'geo', sub: 'parent'} : {name: 'geo'}; render(); window.scrollTo(0, 0); }, true);
