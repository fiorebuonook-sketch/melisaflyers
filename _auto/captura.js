// Pegar entero con javascript_tool en una pestaña abierta en https://www.kiteprop.com/robots.txt
// (la sesión de KiteProp de Melisa tiene que estar iniciada en ese Chrome).
// Deja disponibles:
//   window.ACT   -> propiedades ACTIVAS de Melisa (resumen para comparar con estado.json)
//   sheet(id)    -> muestra las fotos de una propiedad numeradas 0..11 (para elegir hero/a/b)
//   window.Q=[{id:'KP123456',hero:'hash',a:'hash',b:'hash'}, ...]  -> cargar antes de usar shot()
//   shot(i,t)    -> t=0 parte de arriba de la principal, t=1 parte de abajo, t=2 las dos chicas.
//                   Después de cada shot(), sacar captura con computer screenshot save_to_disk:true scale:1
//                   (la ventana tiene que medir 1366x543 de área visible; la marca abajo identifica la captura).
const USER = 10764;
let all = [];
for (let pg = 1; pg <= 20; pg++) {
  const j = await fetch('/admin/properties/ajax/list?userOrAssignee=' + USER + '&page=' + pg,
    {headers: {'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json'}}).then(r => r.json());
  all.push(...j.data.properties);
  if (pg >= j.data.pagination.last_page) break;
}
const hs = p => p.images_list.filter(i => !i.blueprint && !i.internal).slice(0, 12).map(i => i.lg.split('/').pop().split('.')[0].split('?')[0]);
window.ACT = all.filter(p => p.status === 'active').map(p => {
  const d = p.detail || {}, o = p.optype || {};
  return {id: p.code, t: p.title, type: p.type, nb: p.neighborhood, city: p.city, addr: d.displayAddress || d.address,
    op: o.sale ? 'V' : 'A', precio: o.sale ? o.sale_price : (o.rent || o.monthly_rate), cur: p.currency?.trans_name,
    rooms: d.rooms, bed: d.bedrooms, bath: d.bathrooms, half: d.half_bathrooms, park: d.parkings, tot: d.total_meters,
    cov: d.covered_meters, semi: d.semi_covered_meters, unc: d.uncovered_meters, ter: d.terrain_size, pool: d.swimming_pool,
    floor: d.floor, desc: (d.description || '').slice(0, 250).replace(/\s+/g, ' '), imgs: hs(p)};
});
document.documentElement.innerHTML = '<head></head><body style="margin:0;background:#000;overflow:hidden"></body>';
const U = (id, h, s) => 'https://static.kiteprop.com/kp/properties/' + id.replace('KP', '') + '/' + h.slice(0, 6) + '/' + (s || 'lg') + '/' + h + '.jpg';
const load = src => new Promise(r => { const im = new Image(); im.onload = () => r(im); im.onerror = () => r(im); im.src = src; });
const box = (im, x, y, W, H, clipH, label) => {
  const b = document.createElement('div'); b.style.cssText = `position:fixed;left:${x}px;top:0px;width:${W}px;height:${clipH}px;overflow:hidden`;
  const s = Math.max(W / im.naturalWidth, H / im.naturalHeight), dw = im.naturalWidth * s, dh = im.naturalHeight * s;
  im.style.cssText = `position:absolute;left:${(W - dw) / 2}px;top:${(H - dh) / 2 + y}px;width:${dw}px;height:${dh}px`; b.append(im);
  if (label != null) { const l = document.createElement('b'); l.textContent = label; l.style.cssText = 'position:absolute;left:4px;top:2px;color:#ff0;font:bold 30px sans-serif;text-shadow:0 0 4px #000'; b.append(l); }
  document.body.append(b); return b;
};
const mark = (i, t) => { const v = i * 4 + t; for (let k = 0; k < 8; k++) { const d = document.createElement('div'); d.style.cssText = `position:fixed;left:${k * 40}px;top:503px;width:40px;height:40px;background:${(v >> k) & 1 ? '#fff' : '#000'}`; document.body.append(d); } const r = document.createElement('div'); r.style.cssText = 'position:fixed;left:320px;top:503px;width:40px;height:40px;background:#f00'; document.body.append(r); };
window.sheet = async id => {
  const p = ACT.find(x => x.id === id); document.body.innerHTML = '';
  const ims = await Promise.all(p.imgs.map(h => load(U(id, h, 'md'))));
  ims.forEach((im, k) => { const b = box(im, 0, 0, 226, 270, 270, k); b.style.left = (k % 6) * 228 + 'px'; b.style.top = Math.floor(k / 6) * 272 + 'px'; });
  return id + ' ' + p.imgs.length + ' fotos';
};
window.shot = async (i, t) => {
  const q = Q[i]; document.body.innerHTML = '';
  if (t < 2) { const im = await load(U(q.id, q.hero)); box(im, 0, t ? -503 : 0, 1366, 717, t ? 214 : 503); }
  else { const [a, b] = await Promise.all([load(U(q.id, q.a)), load(U(q.id, q.b))]); box(a, 0, 0, 680, 423, 423); box(b, 686, 0, 680, 423, 423); }
  mark(i, t); return q.id + '/' + t;
};
'activas: ' + ACT.length + ' | ventana ' + innerWidth + 'x' + innerHeight;
