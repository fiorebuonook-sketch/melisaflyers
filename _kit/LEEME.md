# Kit para armar apps de flyers de Veltri Propiedades

Este kit sirve para armar, en otra conversación, una app igual a la de Mónica
(https://fiorebuonook-sketch.github.io/misflyers/) para otra asesora de Veltri.

## Qué hay acá
- `make_flyer.py`: genera el flyer (853x1600, render 2x) desde un `data.json`
  con las fotos `hero.jpg`, `a.jpg` y `b.jpg` en la misma carpeta.
  Uso: `python3 make_flyer.py carpeta/data.json` → `carpeta/Flyer_KPxxxxxx.png`.
  Necesita google-chrome y las fuentes Lora (en /usr/share/fonts/truetype/google-fonts/) y DM Sans.
- `ejemplo_data.json`: un ejemplo completo (KP617523).
  Campos: id, photos, hero_y (encuadre vertical de la foto principal), titulo, operacion,
  subtitulo, precio, loc1, loc2, features [[icono, texto]] (hasta 6), y opcionales:
  badge ("NUEVO INGRESO"), t1_size, t3_size, price_size, loc_size.
  Íconos: piso, dorm, bano, toilette, balcon, cochera, sup, credito, pileta, amb, patio,
  ambientes, seguridad, parrilla, altura, oficina, camion, terreno, cocina, vista.

## La app (raíz del repo de Moni)
- `index.html` (todo: inicio, flyers, Mis asignadas, tarjeta, rutas), `calc.js` (calculadora de honorarios),
  `card.js` (tarjeta digital), `scan.js` (escáner a PDF), `sw.js` (service worker, network-first),
  `manifest.webmanifest`, íconos, y por cada propiedad `KPxxxxxx.jpg`, `KPxxxxxx_mini.jpg` (480x900)
  y `KPxxxxxx_foto.jpg` (720x540).
- Datos de la asesora: arriba de todo en `card.js` (P = nombre, cargo, tel, wa, mail, ig) y en `index.html`
  (saludo "Moni", foto `moni.jpg`, link de WhatsApp de Fiore, `fw_uid=10765` en `ficha()`).
- Las propiedades están en `const D=[...]` de `index.html`; las portadas de "Mis asignadas" en `const COV={...}`.
- Cada cambio: subir `const C='misflyers-vNN'` en `sw.js`; para una imagen cambiada, subir su `"v"` en D.

## Cómo se sacan las fotos
La compu de Claude no puede bajar imágenes de la web. Se usa el navegador de Fiore:
1. Abrir la publicación en el navegador y leer las URLs de las fotos (cloudfront) del HTML.
2. Abrir una foto de cloudfront, poner la ventana en 800x600, dibujar la imagen al tamaño deseado
   con JS y sacar capturas por partes (4 capturas → 1600x1200 para la principal; 1 captura → 800x600 para las chicas).
3. Unir las partes con Python (PIL) y generar el flyer.

## Para una asesora nueva
Hacer un repo nuevo (o carpeta) copiando la app SIN los flyers ni los datos de Moni, cambiar sus datos,
su foto, su `fw_uid`, el título y el ícono, y cargar sus propiedades desde cero.
