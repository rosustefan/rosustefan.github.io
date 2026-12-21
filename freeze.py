import shutil
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.posts import list_posts
from app.projects import list_projects

BASE = Path(__file__).resolve().parent
CONTENT = BASE / "content"
OUT = BASE / "_site"

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

client = TestClient(app)

routes = ["/", "/blog", "/projects"]
routes += [f"/blog/{p.slug}" for p in list_posts()]
routes += [f"/projects/{p.slug}" for p in list_projects()]
routes += [f"/{p.stem}" for p in sorted((CONTENT / "pages").glob("*.md"))]

for route in routes:
    resp = client.get(route)
    assert resp.status_code == 200, (route, resp.status_code)
    target = OUT / route.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(resp.text, encoding="utf-8")

(OUT / "404.html").write_text(client.get("/no-such-page").text, encoding="utf-8")
shutil.copytree(BASE / "static", OUT / "static")
shutil.copytree(BASE / "snake", OUT / "snake")
(OUT / ".nojekyll").write_text("")
(OUT / "CNAME").write_text("stefanrosu.ro\n")

files = sum(1 for p in OUT.rglob("*") if p.is_file())
print(f"{len(routes)} routes, {files} files -> {OUT}")
