"""Check the public site's privacy boundaries and deployable local links."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import subprocess
import tempfile
import textwrap
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links = []
        self.ids = set()
        self.images = []
        self.robots = ""
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if key in attrs:
                self.links.append(attrs[key])
        if tag == "img":
            self.images.append(attrs)
        if tag == "meta" and attrs.get("name") == "robots":
            self.robots = attrs.get("content", "")


class PublicSiteTests(unittest.TestCase):
    def test_every_public_route_replaces_the_old_resume(self):
        for filename in ("index.html", "en.html", "404.html"):
            with self.subTest(route=filename):
                path = ROOT / filename
                self.assertTrue(path.is_file(), f"Missing clean public route: {filename}")
                source = path.read_text()
                self.assertIn("noindex", Page(source).robots)
                self.assertIsNone(re.search(r"mailto:|tel:|[\w.+-]+@[\w.-]+\.[a-z]{2,}", source, re.I))
                self.assertIsNone(re.search(r"(?<!\d)1[3-9]\d{9}(?!\d)", source))

    def test_local_links_cannot_escape_the_published_site(self):
        pages = list(ROOT.glob("*.html"))
        self.assertTrue(pages, "No public page exists")
        for path in pages:
            page = Page(path.read_text())
            for link in page.links:
                with self.subTest(page=path.name, link=link):
                    url = urlsplit(link)
                    self.assertFalse(url.scheme or url.netloc, "Public pages must not contact third-party services")
                    target = (ROOT / unquote(url.path).lstrip("/")).resolve() if url.path else path
                    self.assertTrue(target.is_relative_to(ROOT))
                    self.assertTrue(target.is_file(), f"Broken local link: {link}")
                    if url.fragment and target.suffix == ".html":
                        self.assertIn(url.fragment, Page(target.read_text()).ids)

    def test_both_user_photos_are_available_with_descriptions(self):
        path = ROOT / "index.html"
        self.assertTrue(path.is_file(), "Main page is missing")
        images = Page(path.read_text()).images
        user_images = [item for item in images if item.get("src", "").endswith(".webp")]
        self.assertGreaterEqual(len({item["src"] for item in user_images}), 2)
        for item in user_images:
            self.assertTrue(item.get("alt"), "Photographs need meaningful descriptions")
            self.assertTrue(item.get("width") and item.get("height"), "Reserve photograph dimensions to avoid layout jumps")

    def test_deployment_excludes_unreviewed_assets(self):
        workflow = (ROOT / ".github/workflows/pages.yml").read_text()
        assemble = workflow.split("run: |\n", 1)[1].split("      - name:", 1)[0]
        public = {"index.html", "en.html", "404.html", "styles.css", "script.js", ".nojekyll"}
        assets = {"castle-night.webp", "magic-journey.webp", "crest.svg", "grain.svg"}
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            (temp / "assets").mkdir()
            for name in public:
                (temp / name).write_text("public fixture")
            for name in assets | {"unreviewed.webp", "unreviewed.svg"}:
                (temp / "assets" / name).write_text("fixture")
            (temp / "private-notes.md").write_text("must stay local")
            subprocess.run(["sh", "-eu", "-c", textwrap.dedent(assemble)], cwd=temp, check=True, capture_output=True)
            self.assertEqual({p.name for p in (temp / "_site/assets").iterdir()}, assets)
            self.assertEqual({p.name for p in (temp / "_site").iterdir()}, public | {"assets"})


if __name__ == "__main__":
    unittest.main()
