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
- Con el conector Windsor (`facebook_organic`, cuenta `1435532686314540`), lee los reels de los últimos 7 días con estos campos: `created_time, reels_description, length, blue_reels_play_count, post_video_avg_time_watched, post_video_followers, post_video_total_reactions, post_video_social_actions_comment, post_video_social_actions_share`. Anota qué formato y tema rindió mejor, y cuál consiguió más comentarios, compartidos y seguidores (eso pesa más que las vistas). La prueba de Windsor solo da 30 días de historial.
- Lee también la salud de la página (últimos 7 días, campos `date, page_impressions_unique, page_video_views, page_daily_follows`). Anótala en `viralidad.md` en una línea.

### Lecciones aprendidas (no las olvides)
- **7-dic-2026:** Facebook probó la página con público nuevo (51,780 personas en un día, Titán Parte 2 con 16.5k vistas). El **8-dic** el alcance cayó a ~3,400 aunque la página seguía "Recomendable": en 12 reels hubo solo 2 comentarios y 6 compartidos, y la conversión a seguidores fue ~0.5 %. **El algoritmo premia la interacción real, no el volumen.**
- Publicar 6 reels casi idénticos al día (mismo formato, misma plantilla, mismas frases) no ayudó. Ahora son **3 al día** y con variedad.
- Frases tipo "Comenta SÍ o NO", "Mándaselo a alguien" o "Sígueme" repetidas en pantalla, voz y caption **no generaron comentarios** y Facebook las trata como cebo. No las uses.
- Lo que sí retuvo mejor: Marte (18 s de promedio) y Titán (más seguidores). Planetas y lunas "donde pasaría algo increíble" son la línea más fuerte de la página.

## 2. Análisis de viralidad (obligatorio, antes de crear)
1. Genera de 8 a 10 ideas en los formatos que mejor funcionan en la página: **"Supongamos que…"** (el mejor, con 9.3k reproducciones), **"¿Qué pasaría si…?"** y **"5 datos que parecen mentira"**. Incluye 1 o 2 ideas tomadas de tendencias actuales (usa WebSearch para buscar curiosidades virales de esta semana).
2. Puntúa cada idea de 1 a 10 en: gancho (peligro, extremo o una pregunta imposible de ignorar), interés universal, facilidad para mostrarla en animación, parecido con los reels que mejor funcionaron, novedad (que no esté en publicados.md) y datos verificables.
3. Elige la de mayor puntaje total y guarda la tabla en `proyectos/<nombre>/viralidad.md`.
4. **Variedad:** son **3 reels al día** (≈8 a.m., 12 p.m. y 6 p.m. RD). No repitas la misma categoría (espacio, cuerpo humano, océano, Tierra, historia, animales, tecnología) en 2 reels seguidos. Mira las 2 últimas filas de publicados.md.
   - **Formatos:** de cada 3 reels del día, al menos 1 debe ser de otro formato distinto a "Supongamos que…" (preferido: "5 datos que parecen mentira", que hizo 6.4k; o "¿Qué pasaría si…?"). Nunca 3 "Supongamos que…" seguidos en publicados.md.
   - **Aspecto visual:** cambia la paleta de colores, el fondo y la composición de un reel a otro. Que no parezcan todos el mismo video con otro tema.
5. **Convertir vistas en seguidores e interacción** (prioridad n.º 1: Facebook pide 10,000 seguidores y 150,000 visualizaciones únicas en 28 días para monetizar):
   - **Series con criterio.** Cada tema nuevo de "Supongamos que…" es "Parte 1" y deja planeada su Parte 2 en `viralidad.md`. Solo se continúa una serie si su último reel pasó de **2,000 reproducciones** en los últimos 3 días. Máximo **1 continuación al día**. Pon "Parte N" en el gancho, en la pill de la escena 0 y en el caption.
   - **Pregunta que se pueda contestar en 1 palabra o 1 número**, ligada al tema y con algo de debate (no "SÍ o NO"). Ejemplos: "¿Cuántos minutos crees que aguantarías ahí dentro?", "¿Cuál de los 5 no sabías? Dime el número", "¿Venus o Marte: dónde durarías más?". Va en la voz de la línea 6, en pantalla en la escena 6 y como primera pregunta del caption.
   - **Un solo "Sígueme"**, al final: la línea 6 termina con "Sígueme para la Parte <N+1>" (o "Sígueme para más" si no es serie). Nada de "SÍGUEME" en la escena 0. Nunca digas "Mándaselo a alguien" ni "Comenta SÍ o NO".
6. **Nunca** elijas salud sexual, temas médicos delicados, política, tragedias recientes ni nada que pueda ser desinformación. Esos temas rinden poco y ponen en riesgo la monetización.

## 3. Datos y guion
- Verifica cada número con WebSearch, idealmente con 2 fuentes. Si un dato no se puede verificar, quítalo.
- `proyectos/<nombre>/script.json`: exactamente **7 líneas** con el formato `["texto para la voz", "subtítulo con *palabras* *clave*"]`.
  - Línea 0: el gancho ("Supongamos que…"), corto: que se entienda en 3 s. Líneas 1 a 5: la escalada, con números; cada línea debe superar a la anterior. Línea 6: la pregunta concreta del tema (ver 2.5) más "Sígueme para…".
  - En el texto de voz, escribe los números con letras ("treinta y nueve kilómetros"). En el subtítulo usa cifras.
  - Duración objetivo: **30 a 35 s** (el promedio visto es ~12 s; más corto = más gente lo termina y lo repite). Corre `python3 tools/voice.py <nombre>`; si el total pasa de 36 s, acorta y repite.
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
  - Escena 0: el texto "SUPONGAMOS QUE…" (o el del formato) arriba y un `stamp` de impacto al final. Desde el primer fotograma debe verse algo llamativo (el peligro o lo extremo), no una pantalla que se va llenando.
  - Escena 6: la pregunta concreta en grande (`pill` o `text`) y, en el último segundo y medio, una `pill` "SÍGUEME · PARTE <N+1>" (o "SÍGUEME PARA MÁS"). No uses `share_plane`.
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
<1 dato sorprendente del video en 1 línea, que no esté en el gancho>
<la pregunta concreta del tema> 👇

📌 Mente Curiosa: <Parte <N+1> mañana | una curiosidad nueva cada día>
#mentecuriosa #curiosidades #<2-3 del tema>
```
Máximo 5 hashtags. Nada de "Comenta SÍ o NO", "Mándaselo a alguien" ni "#fyp #parati".

## 7. Cierre
- Agrega una línea a `publicados.md`: `| fecha | nombre | formato | puntaje viral | id del reel |`.
- Libera espacio: `git rm` los mp4 de `videos/` con más de 3 días (Facebook ya los descargó). Haz commit y push.
- Envía a Adrian un mensaje corto en español: tema, puntaje viral y enlace del reel. Si algo falló, dile qué y en qué paso; deja el video en el repo para reintentar.
