# Mente Curiosa: manual de la tarea automática

Cada ejecución produce **1 reel viral** y lo publica en la página de Facebook **Mente Curiosa**.
Tienes autorización de Adrian para publicar sin pedir aprobación. Trabaja de punta a punta sin preguntar.

## 0. Preparación (siempre)
```bash
cd ~ && [ -d mente-curiosa-videos ] || git clone --depth 1 https://github.com/Adrianh-14/mente-curiosa-videos
cd mente-curiosa-videos && git pull -q && bash tools/setup.sh
```
Si git no tiene acceso, conecta el repo con la herramienta add_repo (owner `Adrianh-14`, repo `mente-curiosa-videos`, access `push`).

## 1. Contexto
- Lee `publicados.md` para no repetir temas.
- Con el conector Windsor (`facebook_organic`, cuenta `1435532686314540`), lee los reels de los últimos 7 días con estos campos: `created_time, reels_description, length, blue_reels_play_count, post_video_avg_time_watched, post_video_followers, post_video_total_reactions`. Anota qué formato y tema rindió mejor. La prueba de Windsor solo da 30 días de historial.

## 2. Análisis de viralidad (obligatorio, antes de crear)
1. Genera de 8 a 10 ideas en los formatos que mejor funcionan en la página: **"Supongamos que…"** (el mejor, con 9.3k reproducciones), **"¿Qué pasaría si…?"** y **"5 datos que parecen mentira"**. Incluye 1 o 2 ideas tomadas de tendencias actuales (usa WebSearch para buscar curiosidades virales de esta semana).
2. Puntúa cada idea de 1 a 10 en: gancho (peligro, extremo o una pregunta imposible de ignorar), interés universal, facilidad para mostrarla en animación, parecido con los reels que mejor funcionaron, novedad (que no esté en publicados.md) y datos verificables.
3. Elige la de mayor puntaje total y guarda la tabla en `proyectos/<nombre>/viralidad.md`.
4. **Variedad:** son 6 reels al día. No repitas la misma categoría (espacio, cuerpo humano, océano, Tierra, historia, animales, tecnología) en 2 reels seguidos. Mira las 2 últimas filas de publicados.md.
5. **Convertir vistas en seguidores** (prioridad n.º 1: Facebook pide 10,000 seguidores y 150,000 visualizaciones únicas en 28 días para monetizar; hoy los reels convierten ~0.2 % de vistas en seguidores):
   - **Todo es una serie.** Cada tema nuevo es "Parte 1" y deja planeada su Parte 2 (escríbela en `proyectos/<nombre>/viralidad.md`). Si un reel de los últimos 3 días pasó de 2,000 reproducciones, la siguiente ejecución hace su **Parte 2/3** (otro escenario del mismo tema), respetando la regla de variedad (si la categoría choca con la del reel anterior, hazla en la ejecución siguiente). Pon "Parte N" en el gancho, en la pill de la escena 0 y en el caption. Máximo 2 de cada 6 reels del día pueden ser continuaciones.
   - **"Sígueme" desde el principio:** en la escena 0 muestra, desde el segundo ~1 hasta el final de la escena, una `pill` pequeña "👉 SÍGUEME · PARTE 2 MAÑANA" (o "PARTE 3 MAÑANA") cerca de y≈1250, sin tapar el `stamp`. La voz no cambia en la línea 0.
   - **Cierre:** la línea 6 (voz y escena) siempre termina con "Sígueme para la Parte <N+1>". En el caption, segunda línea: "👉 Sígueme: mañana sale la Parte <N+1>".
6. **Nunca** elijas salud sexual, temas médicos delicados, política, tragedias recientes ni nada que pueda ser desinformación. Esos temas rinden poco y ponen en riesgo la monetización.

## 3. Datos y guion
- Verifica cada número con WebSearch, idealmente con 2 fuentes. Si un dato no se puede verificar, quítalo.
- `proyectos/<nombre>/script.json`: exactamente **7 líneas** con el formato `["texto para la voz", "subtítulo con *palabras* *clave*"]`.
  - Línea 0: el gancho ("Supongamos que…"). Líneas 1 a 5: la escalada, con números. Línea 6: el cierre más "¿Tú…? Mándaselo a alguien…".
  - En el texto de voz, escribe los números con letras ("treinta y nueve kilómetros"). En el subtítulo usa cifras.
  - Duración objetivo: **35 a 40 s**. Corre `python3 tools/voice.py <nombre>`; si el total pasa de 42 s, acorta y repite.
- El `<nombre>` va en minúsculas y sin espacios ni acentos (ejemplo: `volcan`).

## 4. Escenas (estilo premium)
Crea `proyectos/<nombre>/scenes.py`. Se ejecuta dentro de `engine/viral.py`, así que todas sus funciones están disponibles. Debe definir:
```python
def SCENE(i, img, t, q):   # i = 0..6 (una escena por línea); t = tiempo global; u = t - st(i)
    ...
IMPACT_LIST = [en(0) - 0.8, ...]   # momentos de golpe de cámara
```
- **Ejemplo completo de referencia:** `ST_scene` en `engine/viral.py` (busca "ESTRATOSFERA"). Copia su nivel de calidad.
- Funciones útiles: `sky(img, t, variante, oscuro)` (espacio premium), `landscape(img, t, k)`, `put_sphere(img, x, y, R, rot, kind="earth|moon|jupiter|venus|sun")`, `astronaut(img, x, y, s, rot, arms, legs, helmet, suitc)`, `figure`, `pill`, `stamp`, `counter`, `timechip`, `thermo`, `gauge`, `speedlines`, `share_plane`, `text`, `glow`, `chute`, `platform`, `house`, `car`, `tree`, `bolt`, `clouds`, `ocean_bg`, `fish`.
- Reglas:
  - Deja libre la franja de subtítulos (y > 1380) y la parte de arriba (y < 240). El contenido principal va entre y 250 y 1350.
  - En `img` (RGBA), dibujar con relleno semitransparente usando ImageDraw **reemplaza** píxeles y abre huecos. Para transparencias usa `glow()` (ya compone bien) o `img.alpha_composite(capa)`.
  - Escena 0: el texto "SUPONGAMOS QUE…" (o el del formato) arriba y un `stamp` de impacto al final. Escena 6: `share_plane` y una `pill` "SÍGUEME · PARTE <N+1>".
  - El badge superior se configura con la variable de entorno `MC_LABEL` (por defecto "SUPONGAMOS QUE…"). Usa `MC_LABEL="¿QUÉ PASARÍA SI…?"` o `"¿SABÍAS QUE…?"` según el formato.
- Sonido opcional: `proyectos/<nombre>/sfx.py`, que corre dentro de `engine/mix_v.py` con `whoosh/boom/pop/ding/tick/riser(at, …)` y `st()/en()` vía `M.st`. Si no lo creas, se usa un sonido por defecto.

## 5. Render y control de calidad
```bash
MC_LABEL="SUPONGAMOS QUE…" bash tools/build.sh <nombre> preview   # crea proyectos/<nombre>/sheet.jpg
```
**Mira** `sheet.jpg` con la herramienta Read. Corrige figuras cortadas, textos encimados, huecos y escenas vacías. Repite hasta que se vea bien. Después:
```bash
MC_LABEL="SUPONGAMOS QUE…" bash tools/build.sh <nombre>            # crea videos/<nombre>.mp4 (~10 min)
```
Revisa 2 o 3 fotogramas del mp4 final (con `ffmpeg -ss N -frames:v 1`).

## 6. Publicar
```bash
git add -A && git commit -qm "reel: <nombre>" && git -c push.negotiate=true push -q origin HEAD:main
curl -sI https://raw.githubusercontent.com/Adrianh-14/mente-curiosa-videos/main/videos/<nombre>.mp4 | head -1   # debe dar 200
```
Windsor `execute_action`: connector `facebook_organic`, account `1435532686314540`, action `create_reel`, params:
- `video_url`: la URL raw de arriba
- `description`: el caption, con este formato:
```
<gancho de 1 línea con 1-2 emojis>
<pregunta que invite a comentar> 👇

📌 Sígueme en Mente Curiosa para más
#mentecuriosa #<formato: supongamosque/quepasariasi/sabiasque> #curiosidades #ciencia #<2-3 del tema> #fyp #parati
```

## 7. Cierre
- Agrega una línea a `publicados.md`: `| fecha | nombre | formato | puntaje viral | id del reel |`.
- Libera espacio: `git rm` los mp4 de `videos/` con más de 3 días (Facebook ya los descargó). Haz commit y push.
- Envía a Adrian un mensaje corto en español: tema, puntaje viral y enlace del reel. Si algo falló, dile qué y en qué paso; deja el video en el repo para reintentar.
