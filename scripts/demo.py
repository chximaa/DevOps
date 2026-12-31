"""Exercise the registry on a running server and write a browsable HTTP log."""
import argparse
import gzip
import html
import json
from pathlib import Path
import urllib.error
import urllib.request
import uuid
import zlib


def call(path, method="GET", body=None, headers=None, expected=200, show=(), fields=()):
    headers = dict(headers or {})
    data = None
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(args.url + path, data=data, headers=headers, method=method)
    try:
        response = urllib.request.urlopen(req, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        raw = response.read()
        coding = response.headers.get("Content-Encoding")
        payload = {"gzip": gzip.decompress, "deflate": zlib.decompress}.get(coding, bytes)(raw)
        text = payload.decode()
        print(method, path, response.status)
        if response.status != expected:
            raise RuntimeError(text or response.status)
        result = json.loads(text) if text and response.headers.get_content_type() == "application/json" else text
        request_lines = [f"{method} {path}"] + [f"{k}: {v}" for k, v in headers.items()]
        if data:
            request_lines.append(data.decode())
        lines = [f"HTTP {response.status} {response.reason}"]
        lines.extend(f"{k}: {response.headers[k]}" for k in show if k in response.headers)
        if coding:
            lines.append(f"{len(raw)} octets reçus / {len(payload)} octets décompressés")
        if fields and isinstance(result, dict):
            for key in fields:
                value = result[key]
                if key == "data":
                    value = [item.get("name", item.get("firstName")) for item in value]
                if key == "links":
                    lines.extend(f"{item['rel']}: {item['method']} {item['href']}" for item in value)
                else:
                    lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
        elif text:
            lines.append(text)
        log.append((request_lines, lines, text))
        return result, response.headers


def section(name):
    global log
    log = sections[name] = []


def save():
    output = Path(args.output)
    output.parent.mkdir(exist_ok=True, parents=True)
    with output.open("w", encoding="utf-8") as f:
        f.write("""<!doctype html><html lang="fr"><meta charset="utf-8"><title>Journal HTTP</title>
        <style>body{background:white;margin:0 auto;max-width:940px;color:#202439;font:18px system-ui}
        section{border:1px solid #c9c4db;margin:18px 0;border-radius:8px;overflow:hidden}
        h2{font-size:18px;margin:0;background:#342253;color:white;padding:10px 18px}
        pre{white-space:pre-wrap;overflow-wrap:anywhere;font:18px/1.32 Consolas,monospace;
        padding:10px 18px;margin:0} .req{background:#f2effa;color:#452678;font-weight:bold}
        details{padding:0 18px 10px;color:#605979;font-size:14px} summary{cursor:pointer}</style>""")
        for title, records in sections.items():
            f.write(f"<section><h2>{html.escape(title)}</h2>")
            for req, lines, text in records:
                for css, values in (("req", req), ("res", lines)):
                    f.write(f'<pre class="{css}">' + html.escape("\n".join(values)) + "</pre>")
                if text:
                    f.write("<details><summary>Corps complet</summary><pre>" + html.escape(text) + "</pre></details>")
            f.write("</section>")
        f.write("</html>")


def exercise():
    section("Création du propriétaire et publication")
    user, _ = call("/v2/users", "POST", dict(firstName="Lina", lastName="Atlas", organization="INPT",
                   email=f"lina-{uuid.uuid4().hex[:10]}@example.org", dateOfBirth="2000-05-12"),
                   expected=201, show=["Location"], fields=["firstName", "organization"])
    uid = user["id"]
    for i, (name, fw, desc) in enumerate([
        ("Atlas Vision", "pytorch", "Classification des images satellites."),
        ("Cèdre", "pytorch", "Vision par ordinateur pour la détection des arbres."),
        ("Iris", "sklearn", "Classification des variétés de fleurs."),
        ("Dune", "tensorflow", "Prévision de la température au sol."),
        ("Boreal Vision", "pytorch", "Détection des nuages dans les images aériennes."),
    ]):
        model, _ = call("/v2/models", "POST", dict(name=name, framework=fw, description=desc,
                        owner=uid, version="1.0"), expected=201, show=["Location"], fields=["name"])
        ids.append(model["id"])
        if i == 0:
            section("Autres publications")
    path = "/v2/models/" + ids[0]
    section("Pagination par page et par décalage")
    for query in ["page=2&limit=2", "offset=1&limit=2"]:
        call("/v2/models?sort=name&" + query, fields=["data", "total", "page", "offset"])
    section("Filtre, recherche et ordre décroissant")
    result, _ = call("/v2/models?framework=pytorch&q=vision&sort=name&direction=desc&limit=2",
                     fields=["data", "total", "links"])
    call(next(l["href"] for l in result["links"] if l["rel"] == "next"), fields=["data", "total"])
    section("Sélection de la version")
    call("/v2/version", show=["X-API-Version"], fields=["version", "message"])
    call("/version", headers={"X-API-Version": "2"}, show=["X-API-Version"], fields=["version", "message"])
    call("/version", headers={"X-API-Version": "9"}, expected=400, show=["X-API-Version"])
    section("Négociation du format")
    for accept in ["application/json;q=1, application/xml;q=0.4", "application/json;q=0.3, application/xml;q=0.9"]:
        call("/v2/version", headers={"Accept": accept}, show=["Content-Type"], fields=["version", "message"])
    call("/v2/version", headers={"Accept": "text/plain"}, expected=406)
    section("Requêtes préliminaires CORS")
    for origin, code in [("http://localhost:5173", 200), ("https://example.org", 403)]:
        call("/v2/models", "OPTIONS", headers={"Origin": origin, "Access-Control-Request-Method": "PATCH"},
             expected=code, show=["Access-Control-Allow-Origin", "Access-Control-Allow-Methods", "Access-Control-Max-Age"])
    section("Validation du cache privé")
    _, h = call(path, show=["Cache-Control", "ETag", "Vary"], fields=["version"])
    condition = {"If-None-Match": h["ETag"]}
    call(path, headers=condition, expected=304, show=["ETag"])
    section("Modification de la représentation")
    call(path, "PATCH", {"version": "1.1"}, fields=["version"])
    call(path, headers=condition, show=["ETag"], fields=["version"])
    section("Choix du codage de transfert du contenu")
    for preference in ["gzip;q=1, deflate;q=0.4", "gzip;q=0.2, deflate;q=1"]:
        call("/v2/models", headers={"Accept-Encoding": preference}, show=["Content-Encoding"], fields=["total"])
    call("/v2/models", headers={"Accept-Encoding": "gzip;q=0, deflate;q=0, identity;q=0"}, expected=406)
    section("Dates et messages localisés")
    for lang in ["fr", "en"]:
        headers = {"Accept-Language": lang}
        call("/v2/users/" + uid, headers=headers, show=["Content-Language"], fields=["dateOfBirth","dateOfBirthDisplay"])
        call("/v2/models?page=0", headers=headers, expected=400, fields=["error", "message"])
    section("Navigation à partir du modèle")
    detail, _ = call(path, fields=["name", "links"])
    owner = next(l["href"] for l in detail["links"] if l["rel"] == "owner")
    call(owner, fields=["firstName", "organization", "links"])
    section("Projection GraphQL")
    call("/graphql", "POST", {"query":'{ models(framework:"pytorch") { content { name owner { organization } } } }'})
    if not args.keep:
        section("Nettoyage du jeu de données")
        call("/v2/users/" + uid, "DELETE", expected=409)
        for mid in ids:
            call("/v2/models/" + mid, "DELETE", fields=["id"])
        call("/v2/users/" + uid, "DELETE", fields=["id"])
        call(path, expected=404)
    save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8080")
    parser.add_argument("--output", default="target/journal.html")
    parser.add_argument("--keep", action="store_true", help="Leave the demo records in the registry")
    args = parser.parse_args()
    sections, ids = {}, []
    exercise()
