#!/usr/bin/env python3
"""Genera flyers Veltri Propiedades (853x1600 css px, render 2x) desde un JSON de datos."""
import json, sys, base64, subprocess, pathlib

ICONS = {
 "piso": '<path d="M24 6 4 16l20 10 20-10z"/><path d="m4 24 20 10 20-10"/><path d="m4 32 20 10 20-10"/>',
 "dorm": '<rect x="5" y="20" width="38" height="14" rx="2"/><path d="M9 20v-8a2 2 0 0 1 2-2h26a2 2 0 0 1 2 2v8"/><rect x="12" y="14" width="10" height="6" rx="1.5"/><rect x="26" y="14" width="10" height="6" rx="1.5"/><path d="M7 34v5M41 34v5"/>',
 "bano": '<path d="M4 24h40v4a10 10 0 0 1-10 10H14A10 10 0 0 1 4 28z"/><path d="M10 24V10a4 4 0 0 1 8 0"/><path d="M15 15h6"/><path d="M14 38l-2 4M34 38l2 4"/>',
 "toilette": '<path d="M12 6h24v12H12z"/><path d="M10 18h28c0 8-6 13-14 13S10 26 10 18z"/><path d="M18 30l-2 12h16l-2-12"/>',
 "balcon": '<path d="M8 6h32v18H8z"/><path d="M24 6v18"/><path d="M4 28h40M4 42h40"/><path d="M8 28v14M14 28v14M20 28v14M26 28v14M32 28v14M38 28v14"/>',
 "cochera": '<path d="M4 20 24 6l20 14"/><path d="M8 18v24M40 18v24"/><path d="M13 36v-6l3-7h16l3 7v6z"/><circle cx="18" cy="33" r="1.4"/><circle cx="30" cy="33" r="1.4"/><path d="M14 36v3M34 36v3"/>',
 "sup": '<rect x="6" y="6" width="36" height="36" rx="2"/><path d="M6 16h6M6 26h6M6 36h4M16 6v6M26 6v6M36 6v4"/><path d="M20 30l10-10M30 20h-6M30 20v6"/>',
 "credito": '<rect x="9" y="5" width="30" height="38" rx="2"/><path d="M15 14h18M15 21h18M15 28h9"/><circle cx="32" cy="34" r="6"/><path d="m29.5 34 2 2 3.5-4"/>',
 "pileta": '<path d="M14 30V10a4 4 0 0 1 8 0M26 30V10a4 4 0 0 1 8 0"/><path d="M14 16h20M14 23h20"/><path d="M4 36c4 0 4-3 8-3s4 3 8 3 4-3 8-3 4 3 8 3 4-3 8-3"/><path d="M4 43c4 0 4-3 8-3s4 3 8 3 4-3 8-3 4 3 8 3 4-3 8-3"/>',
 "amb": '<rect x="5" y="8" width="38" height="32" rx="1"/><path d="M22 8v18M22 32v8M22 26h21"/>',
 "patio": '<path d="M24 42V24"/><circle cx="24" cy="16" r="9"/><path d="M6 42h36"/><path d="M12 42c0-4 2-6 4-6M36 42c0-4-2-6-4-6"/>',
 "ambientes": '<rect x="5" y="8" width="38" height="32" rx="1"/><path d="M22 8v18M22 32v8M22 26h21"/>',
 "altura": '<path d="M6 42h36"/><path d="M14 42V18l10-8 10 8v24"/><path d="M40 8v30M37 11l3-3 3 3M37 35l3 3 3-3"/>',
 "oficina": '<rect x="8" y="6" width="22" height="36"/><path d="M30 18h10v24H30"/><path d="M13 12h4M21 12h4M13 19h4M21 19h4M13 26h4M21 26h4M17 42v-7h4v7M34 24h2M34 30h2M34 36h2"/>',
 "camion": '<path d="M4 12h26v22H4zM30 20h8l6 7v7H30z"/><circle cx="12" cy="36" r="4"/><circle cx="36" cy="36" r="4"/>',
 "terreno": '<path d="M4 38 16 12l8 14 6-8 14 20z"/><path d="M4 42h40"/>',
 "cocina": '<rect x="8" y="16" width="32" height="26" rx="2"/><path d="M8 26h32M16 21h2M24 21h2M32 21h2"/><rect x="14" y="31" width="20" height="7"/><path d="M18 12V6M24 12V6M30 12V6"/>',
 "vista": '<rect x="6" y="6" width="36" height="36" rx="1"/><path d="M24 6v36M6 24h36"/><path d="M10 38l8-10 6 7 4-4 10 7"/>',
 "seguridad": '<path d="M24 4 8 10v12c0 10 7 18 16 22 9-4 16-12 16-22V10z"/><path d="m17 24 5 5 9-10"/>',
 "parrilla": '<path d="M8 18h32a16 12 0 0 1-32 0z"/><path d="M14 30l-4 12M34 30l4 12M24 30v12"/><path d="M18 6c-2 3 2 5 0 8M26 6c-2 3 2 5 0 8M34 6c-2 3 2 5 0 8"/>',
}

PIN = '<svg viewBox="0 0 24 32" width="30" height="40"><path d="M12 0C5.4 0 0 5.4 0 12c0 9 12 20 12 20s12-11 12-20C24 5.4 18.6 0 12 0z" fill="#c2a05a"/><circle cx="12" cy="12" r="4.6" fill="#faf3eb"/></svg>'

def b64(p):
    return "data:image/jpeg;base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode()

def html(d, base):
    feats = "".join(
        f'<div class="f"><svg viewBox="0 0 48 48">{ICONS[k]}</svg><div class="fl">{t}</div></div>'
        for k, t in d["features"])
    badge=f'<div class="badge">{d["badge"]}</div>' if d.get("badge") else ""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Lora;src:url(file:///usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf)}}
@font-face{{font-family:Lora;font-style:italic;src:url(file:///usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf)}}
*{{box-sizing:border-box;margin:0;padding:0}}
:root{{--g:#0f3d2c;--gd:#0a3426;--gold:#bf9b52;--cream:#faf3eb}}
body{{width:853px;height:1600px;background:var(--cream);font-family:'DM Sans',Inter,sans-serif;color:var(--gd);overflow:hidden;position:relative}}
.logo{{text-align:center;padding-top:26px;height:222px}}
.logo .w{{font-family:Lora;font-weight:700;font-size:134px;line-height:1;letter-spacing:-2px;color:var(--gd)}}
.logo .s{{display:flex;align-items:center;justify-content:center;gap:34px;margin-top:6px;font-weight:500;font-size:24px;letter-spacing:9px;color:var(--gd)}}
.logo .s i{{display:block;width:58px;height:2px;background:var(--gold)}}
.badge{{position:absolute;left:0;top:252px;background:var(--gold);color:var(--gd);font-weight:700;font-size:26px;letter-spacing:5px;padding:14px 34px 14px 30px;box-shadow:0 6px 18px rgba(0,0,0,.25);clip-path:polygon(0 0,100% 0,calc(100% - 18px) 50%,100% 100%,0 100%)}}
.hero{{height:448px;background:url({b64(base/d['photos'][0])}) center {d.get('hero_y','50%')}/cover}}
.duo{{display:flex;gap:8px;padding:8px;height:260px}}
.duo div{{flex:1;background-size:cover;background-position:center}}
.t1{{text-align:center;font-family:Lora;font-weight:700;font-size:{d.get('t1_size',44)}px;color:var(--g);margin-top:22px;letter-spacing:.3px}}
.t2{{display:flex;align-items:center;justify-content:center;gap:30px;margin-top:12px}}
.t2 i{{display:block;width:120px;height:3px;background:var(--gold)}}
.t2 b{{background:var(--g);color:#fff;font-family:Lora;font-weight:700;font-size:56px;padding:0 50px;line-height:68px;white-space:nowrap}}
.t3{{text-align:center;font-family:Lora;font-style:italic;font-weight:600;font-size:{d.get('t3_size',44)}px;color:var(--g);margin-top:10px}}
.row{{display:flex;align-items:center;margin:34px 0 0 38px;height:90px}}
.price{{position:relative;background:var(--g);color:#fff;font-family:Lora;font-weight:700;font-size:{d.get('price_size',54)}px;height:90px;display:flex;align-items:center;padding:0 46px 0 26px;border-radius:12px 0 0 12px;white-space:nowrap}}
.price:after{{content:'';position:absolute;right:-22px;top:0;border-left:22px solid var(--g);border-top:45px solid transparent;border-bottom:45px solid transparent}}
.sep{{width:3px;height:68px;background:var(--gold);margin:0 26px 0 50px}}
.loc{{display:flex;gap:14px;align-items:center}}
.loc .a{{font-weight:700;font-size:{d.get('loc_size',27)}px;color:#1d1d1d}}
.loc .b{{font-size:21px;color:#333;margin-top:2px}}
.feats{{display:flex;justify-content:space-between;margin:40px 26px 0;}}
.f{{flex:1;text-align:center;border-left:2px solid #d9c49a;padding:0 4px}}
.f:first-child{{border-left:0}}
.f svg{{width:52px;height:52px;fill:none;stroke:var(--g);stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}}
.fl{{font-size:21px;line-height:1.2;color:#222;margin-top:8px}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:118px;background:var(--g);border-top:5px solid var(--gold);display:flex;align-items:center;padding:0 42px;color:#fff;font-size:27px}}
.foot .bar{{width:2px;height:34px;background:var(--gold);margin:0 16px}}
.foot .id{{margin-left:auto;font-weight:700;display:flex;align-items:center}}
</style></head><body>
<div class="logo"><div class="w">Veltri</div><div class="s"><i></i>PROPIEDADES<i></i></div></div>
<div class="hero"></div>{badge}
<div class="duo"><div style="background-image:url({b64(base/d['photos'][1])})"></div><div style="background-image:url({b64(base/d['photos'][2])})"></div></div>
<div class="t1">{d['titulo']}</div>
<div class="t2"><i></i><b>{d['operacion']}</b><i></i></div>
<div class="t3">{d['subtitulo']}</div>
<div class="row"><div class="price">{d['precio']}</div><div class="sep"></div>
<div class="loc">{PIN}<div><div class="a">{d['loc1']}</div><div class="b">{d['loc2']}</div></div></div></div>
<div class="feats">{feats}</div>
<div class="foot">Martín Veltri<span class="bar"></span><span style="font-size:24px">Col. 805</span><span class="id"><span class="bar" style="margin-right:34px"></span>ID: {d['id']}</span></div>
</body></html>"""

if __name__ == "__main__":
    j = pathlib.Path(sys.argv[1]).resolve(); d = json.loads(j.read_text()); base = j.parent
    out = base / f"flyer_{d['id']}.html"; out.write_text(html(d, base))
    png = base / f"Flyer_{d['id']}.png"
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", "--window-size=853,1600", "--allow-file-access-from-files",
                    f"--screenshot={png}", out.as_uri()], check=True, capture_output=True)
    print(png)
