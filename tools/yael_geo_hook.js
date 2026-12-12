// ================= GEOGRAPHY (עוֹלָם) — geo/geo-zone.js in Shadow DOM. Progress: S.geo inside yael-v1; migrates once from geoOlam.v1 (yael) =================
let GEOZ = null; const GEO_DEEP = location.hash.indexOf('#geo') === 0 || /(^|[?&])geo(=|&|$)/.test(location.search);
function geoLoad(){ return window.GeoZone ? Promise.resolve() : new Promise((ok, no) => { const sc = document.createElement('script'); sc.src = 'geo/geo-zone.js?v=__VER__'; sc.onload = ok; sc.onerror = no; document.head.appendChild(sc); }); }
function rGeo(){ app.innerHTML = '<div id="geo-host"></div>'; const host = document.getElementById('geo-host');
  geoLoad().then(() => { if (!GEOZ) GEOZ = window.GeoZone({profile: 'yael', base: 'geo/', audio: 'audio/geo/', companion: FOX, noGate: true,
    get: () => (S.geo = S.geo || {}), save: () => save(), exit: () => { try { history.replaceState(null, '', location.pathname); } catch(e){} go({name: 'home', first: 1}); }});
    window.GEOZ = GEOZ; return GEOZ.mount(host, V.sub); }); }
function geoParentCard(){ if (!V.ok || document.getElementById('geo-par')) return; const c = (S.geo && S.geo.ctry) || {}, n = Object.values(c).filter(r => r && r.s >= 3).length;
  const d = document.createElement('div'); d.id = 'geo-par'; d.className = 'pp'; d.style.cssText = 'max-width:760px;margin:16px auto;padding:14px;background:#fff;border-radius:20px';
  d.innerHTML = '<b>🌍 עוֹלָם – גיאוגרפיה</b> · ' + n + '/21 מְדִינוֹת מוּכָּרוֹת <button class="chip" data-a="geoparent" style="margin-inline-start:10px">איפוס שיעורים / פתיחת הכל</button>'; app.appendChild(d); }
document.addEventListener('click', e => { const el = e.target.closest('[data-a=geozone],[data-a=geoparent]'); if (!el) return; e.stopPropagation(); go(el.dataset.a === 'geoparent' ? {name: 'geo', sub: 'parent'} : {name: 'geo'}); }, true);
