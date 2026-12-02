# Actualización automática de la app de Melisa (cada 15 días)

App: https://fiorebuonook-sketch.github.io/melisaflyers/ — repo `fiorebuonook-sketch/melisaflyers`.
Asesora: Melisa Mayolo, Veltri Propiedades, usuario KiteProp 10764 (también es su `fw_uid`).
NO tocar nunca el repo `misflyers` (app de Moni).

## Qué hay en `_auto/`
- `estado.json`: cada propiedad cargada con su precio (`precio_num`, `moneda` usd/ars, `op` V/A), fotos elegidas
  (hashes de KiteProp), etiqueta (`badge`, `badge_desde`), textos del flyer (`flyer`) y de la app (`app`).
- `fotos/KPxxxxxx/{hero,a,b}.jpg`: fotos ya recortadas de cada flyer (hero 1366x717, chicas 680x423).
- `captura.js`: se pega en Chrome; lee KiteProp y dibuja las fotos para capturarlas.
- `armar_fotos.py`: une las capturas en `fotos/`.
- `flyers.py`: arma flyers, miniaturas, `const D` de index.html y sube la versión de `sw.js`.
  Las etiquetas duran 30 días y se quitan solas (rehace ese flyer).

## Pasos de cada corrida
1. Clonar el repo (add_repo con access push) y trabajar ahí. Usar Claude in Chrome (la compu de Fiore).
2. En Chrome abrir una pestaña nueva en `https://www.kiteprop.com/robots.txt` y ejecutar `captura.js` entero
   con javascript_tool. Si en vez de robots.txt redirige a /auth/login, la sesión de KiteProp venció:
   NO intentar entrar; avisarle a Fiore (mensaje + push) que inicie sesión en KiteProp en ese Chrome, y terminar.
3. Leer `ACT` (las activas) con get_page_text o en partes (la salida de javascript_tool se corta a ~1000
   caracteres): una forma cómoda es volcar `JSON.stringify(ACT)` dentro de un `<pre>` en `<main>` y usar get_page_text.
4. Comparar con `estado.json`:
   - **Baja**: está en estado.json y ya no está activa → borrarla de estado.json y su carpeta en `fotos/`.
   - **Nuevo ingreso**: activa y no está en estado.json → agregarla con `badge:"NUEVO INGRESO"`, `badge_desde:` hoy, `alta:` hoy, `v:1`.
   - **Bajó de precio**: mismo código y precio menor (misma moneda) → actualizar `precio_num`,
     `badge:"BAJÓ DE PRECIO"`, `badge_desde:` hoy. Pasar ese código a flyers.py para que lo rehaga.
   - **Subió de precio**: actualizar `precio_num`; si tenía "BAJÓ DE PRECIO", quitar la etiqueta. Rehacer el flyer.
   - Si cambió de moneda u operación, actualizar y rehacer sin etiqueta nueva.
5. Para cada nuevo ingreso:
   - `await sheet('KPxxxxxx')` + captura (scale 0.45) para ver las fotos numeradas. Elegir hero (fachada o la
     más linda), y dos chicas distintas (interior/pileta/patio). Evitar planos, collages, textos grandes y
     fotos con carteles de OTRAS inmobiliarias.
   - Escribir `flyer` y `app` con el mismo estilo que las demás de estado.json:
     titulo en mayúsculas ("CASA 4 AMBIENTES", "DEPARTAMENTO 2 AMBIENTES", "LOCAL 130 M²", "LOTE 700 M²"),
     operacion "EN VENTA"/"EN ALQUILER", subtitulo corto en minúscula ("Con pileta, quincho y cochera"),
     loc1 = dirección corta, loc2 = barrio · localidad, hasta 6 features `[icono, "dato<br>texto"]`.
     Íconos: piso, dorm, bano, toilette, balcon, cochera, sup, credito, pileta, amb, patio, altura, oficina,
     camion, terreno, cocina, vista, seguridad, parrilla. app.tipo: Casa, Departamento, PH, Comercial o Lote.
     app.f = 3 datos cortos. "Apto crédito" solo si lo dice la descripción.
6. Fotos de los nuevos: cargar `window.Q=[{id,hero,a,b},...]` (hashes) y para cada i: `await shot(i,0)`, captura;
   `await shot(i,1)`, captura; `await shot(i,2)`, captura (computer screenshot `save_to_disk:true`, scale 1;
   conviene en browser_batch de a 3-4 propiedades). El área visible debe ser de al menos 1366x543.
   Guardar Q en un archivo y correr `python3 _auto/armar_fotos.py cola.json`.
7. `python3 _auto/flyers.py KP... KP...` (los que cambiaron de precio; los nuevos y las etiquetas vencidas
   se rehacen solos). Revisar 1 o 2 miniaturas con Read.
8. Commit y push a `main` (git -c push.negotiate=true push). GitHub Pages publica solo.
9. Cerrar las pestañas propias de Chrome. Avisarle a Fiore en un mensaje corto: cuántas nuevas, cuántas
   bajaron de precio, cuántas se dieron de baja (con código y dirección). Si no hubo cambios, decirlo igual,
   pero igual correr flyers.py por si venció alguna etiqueta.

## Reglas de WhatsApp de la app (no cambiar)
"Enviar mensaje" = flyer + solo el link de la propiedad. "Subir a estado" = solo la imagen.
Tarjeta digital y calculadora sin links.
