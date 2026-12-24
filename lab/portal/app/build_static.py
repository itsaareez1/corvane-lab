"""The portal's front-end build step: give each asset a name that
contains a hash of its content, so browsers and caches can keep it
for a year and still get a new file when it changes."""
import hashlib
import pathlib
import shutil

here = pathlib.Path(__file__).parent
static = here / "static"
static.mkdir(exist_ok=True)
names = {}
for src in sorted((here / "src").iterdir()):
    digest = hashlib.sha256(src.read_bytes()).hexdigest()[:8]
    name = f"{src.stem}.{digest}{src.suffix}"
    shutil.copy(src, static / name)
    names[src.suffix] = name
page = (here / "templates" / "index.src.html").read_text()
page = page.replace("@@JS@@", names[".js"]).replace("@@CSS@@",
                                                       names[".css"])
(here / "templates" / "index.html").write_text(page)
print(" ".join(sorted(names.values())))
