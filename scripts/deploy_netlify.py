# -*- coding: utf-8 -*-
"""
Deploy estático de docs/ a Netlify vía API REST (stdlib only).

Uso:
    python scripts/deploy_netlify.py <ruta_al_zip> [nombre-sitio-candidato ...]

Token: variable de entorno NETLIFY_AUTH_TOKEN o archivo
    C:/Users/pc01/AppData/Local/hermes/cache/scratch/netlify_token.txt

Pasos: verifica token -> busca equipo "apotope" -> crea sitio (o reutiliza)
-> sube el zip como deploy -> espera a que quede "ready" -> imprime la URL.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://api.netlify.com/api/v1"
TEAM_SLUG = "apotope"
ZIP_DEFAULT = os.path.join(os.path.dirname(__file__), "..", "site_netlify.zip")
TOKEN_FILE = r"C:\Users\pc01\AppData\Local\hermes\cache\scratch\netlify_token.txt"


def get_token():
    tok = os.environ.get("NETLIFY_AUTH_TOKEN", "").strip()
    if tok:
        return tok
    for p in (TOKEN_FILE,
              r"C:\Users\pc01\netlify_token.txt",
              r"C:\Users\pc01\Desktop\netlify_token.txt",
              r"C:\Users\pc01\OneDrive\Desktop\netlify_token.txt",
              r"C:\Users\pc01\OneDrive\Escritorio\netlify_token.txt"):
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8-sig") as f:
                t = f.read().strip()
            if t.startswith("nfp_") and len(t) >= 20:
                return t
    sys.exit("ERROR: falta token (NETLIFY_AUTH_TOKEN o archivo netlify_token.txt)")


def api(method, path, token, body=None, raw=False, content_type="application/json"):
    url = API + path
    data = None
    headers = {"Authorization": "Bearer " + token, "User-Agent": "homepage-deploy/1.0"}
    if body is not None:
        if raw:
            data = body
            headers["Content-Type"] = content_type
        else:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            payload = r.read()
            ctype = r.headers.get("Content-Type", "")
            if "json" in ctype and payload:
                try:
                    return r.status, json.loads(payload.decode("utf-8"))
                except Exception:
                    pass
            if raw:
                return r.status, payload
            return r.status, json.loads(payload.decode("utf-8")) if payload else None
    except urllib.error.HTTPError as e:
        payload = e.read()
        try:
            return e.code, json.loads(payload.decode("utf-8"))
        except Exception:
            return e.code, payload.decode("utf-8", "replace")


def main():
    zip_path = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ZIP_DEFAULT)
    names = sys.argv[2:] or ["sergio-arancibia", "sergioarancibia", "seap-cl",
                             "sergio-arancibia-homepage", "apotope-sepag"]
    if not os.path.exists(zip_path):
        sys.exit("ERROR: no existe el zip: " + zip_path)
    token = get_token()

    # 1. Token válido
    st, user = api("GET", "/user", token)
    if st != 200:
        sys.exit("ERROR token inválido (%s): %s" % (st, user))
    print("Token OK -> usuario: %s (%s)" % (user.get("full_name") or user.get("email"), user.get("email")))

    # 2. Equipos del usuario
    st, accounts = api("GET", "/accounts", token)
    if st != 200:
        sys.exit("ERROR listando cuentas: %s %s" % (st, accounts))
    team = None
    for a in accounts:
        slug = (a.get("slug") or a.get("name") or "").lower()
        print("  equipo: %s (slug=%s, id=%s)" % (a.get("name"), slug, a.get("id") or a.get("account_id") or a.get("node_id")))
        if slug == TEAM_SLUG:
            team = a
    if not team:
        sys.exit("ERROR: no encontré el equipo %r entre las cuentas del usuario" % TEAM_SLUG)
    team_id = team.get("id") or team.get("account_id") or team.get("node_id")
    print("Equipo objetivo: %s (id=%s)" % (team.get("name"), team_id))

    # 3. Sitios existentes (colisiones de nombre + reutilización)
    st, sites = api("GET", "/sites?filter=all", token)
    existing = sites if isinstance(sites, list) else []
    if st != 200:
        print("Aviso: no pude listar sitios (%s), sigo sin lista" % st)
        existing = []
    taken = { (s.get("name") or "").lower(): s for s in existing }
    print("Sitios existentes en la cuenta: %s" % [s.get("name") for s in existing][:20])
    site = None
    for name in names:
        if name.lower() in taken:
            site = taken[name.lower()]
            print("Reutilizando sitio existente: %s" % name)
            break
    if site is None:
        for name in names:
            # probamos variantes del body hasta que la API acepte una
            for body in (
                {"name": name, "account_id": team_id},
                {"name": name, "account_id": team.get("slug")},
                {"name": name},
            ):
                st, res = api("POST", "/sites", token, body=body)
                if st in (200, 201):
                    site = res
                    print("Sitio creado: %s (id=%s)" % (site.get("name"), site.get("id") or site.get("site_id")))
                    break
                print("  create con %s -> %s %s" % (list(body), st,
                      (res.get("message") if isinstance(res, dict) else str(res)[:200])))
            if site:
                break
        if site is None:
            sys.exit("ERROR: no se pudo crear ningún sitio (nombres intentados: %s)" % names)

    site_id = site.get("id") or site.get("site_id")

    # 4. Subir el zip como deploy de producción
    with open(zip_path, "rb") as f:
        blob = f.read()
    print("Subiendo deploy (%d bytes)..." % len(blob))
    st, dep = api("POST", "/sites/%s/deploys" % site_id, token, body=blob, raw=True,
                  content_type="application/zip")
    if st not in (200, 201):
        sys.exit("ERROR subiendo deploy (%s): %s" % (st, dep))
    deploy_id = dep.get("id") or dep.get("deploy_id")
    print("Deploy creado: %s (state=%s)" % (deploy_id, dep.get("state")))

    # 5. Esperar a "ready"
    for i in range(60):
        st, d = api("GET", "/deploys/%s" % deploy_id, token)
        state = d.get("state") if isinstance(d, dict) else "?"
        if state in ("ready", "error", "failed"):
            break
        time.sleep(3)
    else:
        sys.exit("TIMEOUT esperando el deploy")
    if state != "ready":
        sys.exit("ERROR deploy en estado %s: %s" % (state, d))

    url = d.get("url") or d.get("ssl_url") or d.get("deploy_ssl_url")
    print("\n=== DEPLOY LISTO ===")
    print("URL: %s" % url)
    print("Sitio: https://app.netlify.com/sites/%s" % (site.get("name")))


if __name__ == "__main__":
    main()