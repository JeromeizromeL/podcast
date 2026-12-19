from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import xml.etree.ElementTree as ET

import yaml

from build_feed import ATOM, ITUNES, build


SOURCE = Path(__file__).with_name("feed.yaml")
BASE = "https://example.org/shows/tech"


class FeedTests(TestCase):
    def test_repository_feed(self):
        channel = ET.fromstring(build(SOURCE, BASE)).find("channel")
        source = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
        self.assertEqual(channel.findtext("title"), source["title"])
        self.assertEqual(channel.find(f"{{{ATOM}}}link").get("href"), BASE + "/feed.xml")
        self.assertEqual(channel.find(f"{{{ITUNES}}}image").get("href"), BASE + source["image"])
        items = channel.findall("item")
        self.assertEqual(len(items), len(source["item"]))
        for episode, item in zip(source["item"], items):
            enclosure = item.find("enclosure")
            self.assertEqual(enclosure.get("url"), BASE + episode["file"])
            self.assertEqual(int(enclosure.get("length")), int(str(episode["length"]).replace(",", "")))
            self.assertEqual(item.findtext(f"{{{ITUNES}}}duration"), episode["duration"])

    def test_directory_url(self):
        for invalid in ("/local", "https://", "file:///bad", "http://user:pw@example.org",
                        BASE + "?a=1", BASE + "#bad"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                build(SOURCE, invalid)


class EpisodeTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        self.source = folder / "feed.yaml"
        (folder / "cover.jpg").write_bytes(b"cover")
        (folder / "one & two.mp3").write_bytes(b"audio")
        self.feed = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
        self.feed["image"] = "cover.jpg"
        self.episode = dict(self.feed["item"][0], title="A & B <show>",
                            file="/one & two.mp3", length=5)
        self.feed["item"] = [self.episode]

    def generate(self):
        self.source.write_text(yaml.safe_dump(self.feed), encoding="utf-8")
        return ET.fromstring(build(self.source, BASE + "/", "test.xml"))

    def test_escaping(self):
        root = self.generate()
        self.assertEqual(root.findtext("channel/item/title"), self.episode["title"])
        self.assertEqual(root.find("channel/item/enclosure").get("url"), BASE + "/one%20%26%20two.mp3")

    def test_invalid_episode(self):
        for field, value in (("file", "../feed.yaml"), ("file", "/missing.mp3"),
                             ("length", "99"), ("duration", "00:61:00"),
                             ("published", "later"), ("title", "")):
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, "Episode 1"):
                self.feed["item"] = [{**self.episode, field: value}]
                self.generate()

    def test_duplicate_media(self):
        self.feed["item"].append(self.episode)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.generate()
