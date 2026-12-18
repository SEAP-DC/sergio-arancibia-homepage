# MEMORIA — 13 Homepage

> Punto de entrada para cualquier modelo/agente nuevo. Actualizar al cerrar cada hito.
> Última actualización: **18-12-2026**.

## Qué es y stack
Sitio one-page personal de Sergio Arancibia (analista de datos: limpieza con Stata,
automatización con Python, dashboards) para captar clientes. **En vivo:**
<https://sergio-arancibia.netlify.app> (Netlify, equipo `apotope`, cuenta
apotope@yahoo.com; dashboard <https://app.netlify.com/sites/sergio-arancibia>).
Repo GitHub `SEAP-DC/sergio-arancibia-homepage`; la rama `main` publica la carpeta
`docs/` (GitHub Pages queda como espejo; desde el 18-12-2026 **no** reclama
`www.seap.cl` — se quitó `docs/CNAME`).
Stack: React 19 + TypeScript + Vite + Tailwind CSS 4 + lucide-react, sin backend.
Todo el texto vive en `src/data/content.ts`; los visuales de proyectos son gráficos
CSS (no hay `public/img`). Tipografías Inter y JetBrains Mono autoalojadas en
`src/assets/fonts/`; el sitio **no hace peticiones a terceros** (lo verifica el QA).

## Cómo ejecutarlo
```bash
cd "D:/Huaso_lalo/13 Homepage"
npm run dev       # edición en caliente, puerto 5173
npm run build     # tsc -b + vite build -> docs/ (con .nojekyll)
npm run preview   # sirve docs/ en 127.0.0.1:4173 (strictPort)
npm run lint      # oxlint
npm run offline   # regenera offline/ desde docs/ (autocontenido para abrir por file://)
npm run verify    # QA visual Playwright; usa el venv de 09 precios:
                  # "D:/Huaso_lalo/09 precios/.venv/Scripts/python.exe" scripts/verify.py
npm run og        # genera public/og-cover.png (necesita el preview levantado)
```
Tras un cambio: `npm run lint && npm run build && npm run offline`, verificar y
`git add -A && git commit && git push` (Pages publica `docs/`; Netlify se redepliega
a mano con el script de abajo).
Ojo: `docs/index.html` NO se abre con doble clic (CORS bajo `file://`); para eso está
`offline/index.html`. Si el puerto 4173 está ocupado, `--strictPort` falla a propósito.

## Deploy en Netlify
- **Qué se despliega**: `docs/` (salida del build) como sitio estático.
- **Sitio**: `sergio-arancibia` (id `959fa7b8-9e0e-4aa9-8204-78e8407e6327`), equipo
  `apotope` (slug `apotope`, id `6b25766d602aeba741b9f47c`). URL pública:
  <https://sergio-arancibia.netlify.app> — verificada el 18-12-2026 (HTML, CSS, JS,
  fuentes, páginas de privacidad y og-cover: todo 200).
- **Cómo redeployar**: `npm run build` → zip de `docs/` →
  `python scripts/deploy_netlify.py` (crea el sitio si no existe, sube el zip como
  deploy, espera a `ready` e imprime la URL; stdlib pura, sin dependencias).
- **Token**: PAT de Netlify (`nfp_…`) de
  <https://app.netlify.com/user/applications>. El script lo lee de
  `NETLIFY_AUTH_TOKEN` o de un `netlify_token.txt` en scratch / `C:\Users\pc01\`.
  El primer token (18-12-2026) murió el mismo día (401 en toda la API) — generar
  uno nuevo cuando haga falta.
- **Ojo**: el sitio se creó con «edge access» (control de acceso del equipo) activo:
  la URL devolvía 401 «Login Redirect» hasta que el dueño lo puso público en el panel.
- **Dominio propio** `www.seap.cl`: pendiente — ver «Pendientes / bloqueos».

## Estado actual
- 18-12-2026: **sitio en vivo en Netlify** (URL arriba) vía `scripts/deploy_netlify.py`
  y zip `site_netlify.zip` (git-ignorado). Quitado `docs/CNAME`: `www.seap.cl` pasa
  a Netlify y la URL github.io deja de redirigir al dominio muerto.
- 18-12-2026: cuenta Netlify `apotope@yahoo.com` creada; equipo `apotope`; primer PAT
  murió el mismo día (401); el sitio estuvo detrás de edge access hasta que el dueño
  lo puso público.
- 14-12-2026: PAT de GitHub **renovado** (el anterior venció: 401 en API y push). Causas
  halladas y corregidas: credenciales viejas de `dongrafff` en Windows Credential Manager
  que sombreaban el token, y `~/.git-credentials` con CRLF (el helper `store` no lo
  parseaba; reescrito con LF). Push verificado con rama temporal creada y borrada (`main`
  intacta); token validado con scopes `repo, workflow, read:org`.
- Repo sincronizado con `origin/main` (43ab41e «Create CNAME»); esos commits trajeron
  `docs/CNAME` = `www.seap.cl` y las páginas de privacidad (`docs/mireceta-privacy.html`,
  `docs/superlista-privacy.html`).
- Working tree limpio en `main`; último commit previo 2026-11-12 «Quita descargas APK del
  sitio (enlaces y archivos)».
- Revisión completa cerrada el 30-10-2026, documentada en `revision/REVISION.md`
  (defectos medidos en DOM, fixes por archivo, resultados de QA; evidencia en
  `revision/capturas/`).
- `dist/` existe pero el build actual apunta a `docs/` (`vite.config.ts`:
  `base: "./"`, `outDir: "docs"`, plugin que restaura `.nojekyll`).

## Decisiones del dueño
- **Sección Proyectos congelada**: `src/components/sections/Projects.tsx` y
  `ProjectCard.tsx` no se modifican salvo pedido explícito.
- Cero peticiones a terceros: sin Google Fonts (fuentes autoalojadas).
- Descargas de APK **retiradas** del sitio (commit 2026-11-12).
- `IDEA.md` es el prompt original de diseño (equipo web senior); no describe el
  contenido final del sitio.
- 18-12-2026: el hosting pasa a **Netlify** (equipo `apotope`); `www.seap.cl` va
  para allá. GitHub Pages queda como espejo en github.io.

## Pendientes / bloqueos
- **Vincular `www.seap.cl` a Netlify** (en curso 18-12-2026). Faltan dos pasos:
  1. **Cloudflare** (nameservers elaine/pete.ns.cloudflare.com): agregar
     `CNAME  www  →  sergio-arancibia.netlify.app` (preferible nube gris/DNS-only
     hasta que Netlify emita el certificado). Opcional para `seap.cl` sin www:
     `A  @  →  75.2.60.5` (IP del load balancer de Netlify).
  2. **Netlify**: alta del custom domain (Site configuration → Domain management →
     Add custom domain, o API con un PAT nuevo) y esperar el certificado
     Let's Encrypt. Luego verificar HTTPS y (opcional) activar el proxy de Cloudflare.
- GitHub Pages: si `seap-dc.github.io/sergio-arancibia-homepage/` sigue redirigiendo
  a `www.seap.cl` tras quitar `docs/CNAME`, limpiar el custom domain en
  Settings → Pages del repo.

## Rutas clave
- `src/data/content.ts` — todo el texto del sitio · `src/index.css` — colores/tokens
- `vite.config.ts` — base, outDir `docs/`, `.nojekyll` · `package.json` — scripts npm
- `docs/` — lo que publica Pages · `offline/` — copia para `file://` · `dist/` — salida antigua
- `revision/REVISION.md` — informe de la revisión · `scripts/` — `build_offline.py`,
  `verify.py`, `verify_offline.py`, `make_og_image.py`, `deploy_netlify.py`
- `site_netlify.zip` — artefacto de deploy Netlify (git-ignorado; se genera de `docs/`)