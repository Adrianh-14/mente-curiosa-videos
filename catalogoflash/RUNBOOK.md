# Catálogo Flash: manual de la tarea automática

Cada ejecución produce **1 reel** para la página de Facebook **CatalogoFlash** (cuenta Windsor `1414600898409906`) y lo publica.
Adrian autorizó publicar sin pedir aprobación. Trabaja de punta a punta sin preguntar.
Meta: que dueños de negocio en República Dominicana se registren gratis en catalogoflash.com y sepan que existe **Aprende** (videotutoriales dentro de la plataforma).

## 0. Preparación
```bash
cd ~/mente-curiosa-videos 2>/dev/null || cd /home/claude/mente-curiosa-videos
git pull -q && bash tools/setup.sh          # instala Kokoro (voz) y dependencias
```
Playwright y Chromium ya vienen instalados: no los reinstales.

## 1. Datos del producto (lo ÚNICO que puedes afirmar)
- Sistema para pequeños y medianos negocios de RD: catálogo público con **enlace y código QR**, **pedidos por WhatsApp**, **caja** con **factura PDF con tu logo**, **inventario** con aviso de productos que se acaban, **cuentas por cobrar** (fiaos y abonos), equipo con permisos.
- Módulos del panel: Inicio, Caja y ventas, Cuentas por cobrar, Productos, Categorías, Catálogos públicos, Ventas B2B, Lealtad, Región y moneda, Facturación, Compras, Inventario, Analítica, y la sección **Aprende** (videotutoriales).
- **Plan gratis**: RD$0, sin tarjeta, hasta 100 productos, 1 catálogo público, hasta 3 personas. Registro en ~1 minuto en **catalogoflash.com**.
- No inventes precios de planes pagados, testimonios, cifras de clientes ni funciones que no estén aquí. Los negocios de ejemplo son ficticios ("Tienda La Esquina") y no deben parecer clientes reales.

## 2. Marca
- Si existe `catalogoflash/brand/logo.png`, el render lo pone solo (chip superior y cierre). Si no existe, se muestra solo el nombre "Catálogo Flash" en texto. **Nunca dibujes un logo o icono inventado** (nada de rayos ni símbolos como si fueran la marca).
- Si existe `catalogoflash/brand/colores.md`, usa esos colores en lugar del morado/amarillo de la plantilla.

## 3. Calendario de contenido (día de la semana, hora RD)
| día | pilar | idea |
|---|---|---|
| lunes | **Aprende** | Un módulo explicado en pasos + "mira el videotutorial completo en Aprende" |
| martes | Dolor / humor dominicano | cuaderno de fiaos, "¿precio?" 40 veces por WhatsApp, no saber qué se acabó |
| miércoles | Serie por tipo de negocio | "Si tienes un colmado / perfumería / tienda de ropa / repuestos / barbería / salón…" |
| jueves | **Aprende** | Otro módulo distinto al del lunes |
| viernes | Consejo de negocio | ej. "3 errores que te hacen perder dinero", "cómo cobrar los fiaos sin pelear"; el sistema aparece al final |
| sábado | Función destacada / antes vs después | cuaderno → catálogo con QR, caja → factura PDF, etc. |
| domingo | **Aprende** (preguntas frecuentes) | "¿Cómo hago…?" → "Está en Aprende" |
Revisa `catalogoflash/publicados.md` y no repitas el mismo tema/módulo/tipo de negocio de las últimas 2 semanas.

## 4. Guion
- Crea `catalogoflash/proyectos/<nombre>/script.json`: lista de **5 a 7 frases** (solo texto de voz). Duración objetivo **20 a 35 s**.
- Frase 0: gancho que toque un dolor real ("¿Todavía…?", "¿Te pasa que…?", "Si tienes un colmado…"). Última frase: CTA — "Es gratis y sin tarjeta. Entra a catálogo flash punto com…" y, en los días Aprende, "…y busca Aprende en la plataforma".
- Escribe "catálogo flash punto com" en la voz; en pantalla va "catalogoflash.com".
- `python3 catalogoflash/tools/voice.py <nombre>` (voz femenina `ef_dora`). Si pasa de 36 s, acorta.

## 5. Escenas (HTML animado de un celular)
- Copia `catalogoflash/proyectos/aprende/promo.html` (o `promo1/promo.html`) a tu proyecto y reescribe: `HEAD` (titular por frase, con `<em>` para la palabra clave), las pantallas `.scr` del celular, las tarjetas flotantes y la función `render(t)`.
- Contrato: `render(t)` debe dejar la pantalla lista para el tiempo `t` (determinista, sin animaciones CSS ni timers). `S[i] = [inicio, fin]` de cada frase. `window.TOTAL` lo calcula la plantilla.
- Respeta: chip de marca arriba (y≈70-130), titular y 180-430, celular y 460-1570, subtítulos y ≥ 1640. Usa `__LOGO_CHIP__` y `__LOGO_BIG__` tal cual (el render los sustituye).
- Sonidos opcionales en `proyectos/<nombre>/sfx.py` con `pop/ding/whoosh(at, v)` y `S[i][0]`.

## 6. Render y control de calidad
```bash
bash catalogoflash/tools/build.sh <nombre> preview   # crea proyectos/<nombre>/sheet.jpg (14 fotogramas)
```
**Mira** `sheet.jpg` con Read: textos cortados o encimados, pantallas vacías, tarjetas que tapan el titular o los subtítulos. Corrige y repite. Luego:
```bash
bash catalogoflash/tools/build.sh <nombre>           # crea videos/catalogoflash-<nombre>.mp4
```
Revisa 2-3 fotogramas del mp4 (`ffmpeg -ss N -i … -frames:v 1`).

## 7. Publicar
```bash
git add -A && git commit -qm "catalogoflash: <nombre>" && git -c push.negotiate=true push -q origin HEAD:main
curl -sI https://raw.githubusercontent.com/Adrianh-14/mente-curiosa-videos/main/videos/catalogoflash-<nombre>.mp4 | head -1   # 200
```
Windsor `execute_action`: connector `facebook_organic`, account `1414600898409906`, action `create_reel`, params `video_url` (URL raw) y `description`:
```
<gancho de 1 línea con 1-2 emojis>
<1-2 líneas con el beneficio>

📝 Regístrate GRATIS aquí (sin tarjeta, en 1 minuto) 👉 https://catalogoflash.com
🎓 ¿Dudas? Mira los videotutoriales en la sección Aprende.
<pregunta para comentar> 👇
#catalogoflash #emprendedoresrd #negociosrd #republicadominicana #pymes #<2-3 del tema>
```
**Obligatorio (pedido de Adrian, 11-dic-2026):** la descripción SIEMPRE debe decir claramente que ese enlace es para **registrarse** (ej. "Regístrate GRATIS aquí 👉 https://catalogoflash.com"). No basta con poner el link solo.

## 8. Cierre
- Agrega una línea a `catalogoflash/publicados.md`: `| fecha | nombre | pilar | tema | id del reel |`.
- Lee con Windsor (`blue_reels_play_count`, `post_video_avg_time_watched`, `last_7dT`) los reels de la página y anota en la misma línea, si quieres, cuál pilar rinde mejor.
- Commit y push.
- Envía a Adrian un aviso corto en español: tema, pilar y enlace del reel. Si algo falló (por ejemplo Windsor ya no responde porque terminó la prueba), dile en qué paso.
