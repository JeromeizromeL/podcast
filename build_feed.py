"""Build RSS from a local podcast directory without uploading any files."""

import argparse
from datetime import timezone
from email.utils import format_datetime, parsedate_to_datetime
from pathlib import Path
import re
from urllib.parse import quote, urlsplit
import xml.etree.ElementTree as ET

import yaml


ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ATOM = "http://www.w3.org/2005/Atom"
ET.register_namespace("itunes", ITUNES)
ET.register_namespace("atom", ATOM)


def required(record, name):
    value = record.get(name) if isinstance(record, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected non-empty text for {name}")
    return value.strip()


def asset(folder, base, name):
    # A leading slash in feed.yaml denotes the podcast root, even on GitHub Pages.
    path = Path(name.removeprefix("/"))
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError(f"Invalid asset path: {name}")
    local = (folder / path).resolve()
    if not local.is_relative_to(folder) or not local.is_file() or not local.stat().st_size:
        raise ValueError(f"Missing, empty or out-of-folder asset: {name}")
    return base + quote(path.as_posix()), local.stat().st_size


def build(source, base, filename="feed.xml"):
    url = urlsplit(base)
    if (url.scheme not in ("https", "http") or not url.hostname or url.username is not None
            or url.query or url.fragment or re.search(r"[\s\\?#]", base)):
        raise ValueError("Use an HTTP(S) directory URL without credentials, query or fragment")
    if url.port == 0:
        raise ValueError("Invalid URL port")
    base = base.rstrip("/") + "/"
    folder = source.resolve().parent
    feed = yaml.safe_load(source.read_text(encoding="utf-8"))
    root = ET.Element("rss", version="2.0")
    channel = ET.SubElement(root, "channel")
    for field in ("title", "description", "language"):
        ET.SubElement(channel, field).text = required(feed, field)
    ET.SubElement(channel, "link").text = base
    ET.SubElement(channel, f"{{{ATOM}}}link", rel="self",
                  href=base + quote(filename), type="application/rss+xml")
    for field in ("author", "subtitle"):
        ET.SubElement(channel, f"{{{ITUNES}}}{field}").text = required(feed, field)
    ET.SubElement(channel, f"{{{ITUNES}}}category", text=required(feed, "category"))
    art, _ = asset(folder, base, required(feed, "image"))
    ET.SubElement(channel, f"{{{ITUNES}}}image", href=art)
    mime = required(feed, "format")
    if not re.fullmatch(r"audio/[\w.+-]+", mime):
        raise ValueError("Expected an audio MIME type in format")
    episodes = feed.get("item")
    if not isinstance(episodes, list) or not episodes:
        raise ValueError("Expected at least one episode in item")

    seen = set()
    for index, episode in enumerate(episodes, 1):
        try:
            media, size = asset(folder, base, required(episode, "file"))
            if media in seen:
                raise ValueError(f"Duplicate episode file: {media}")
            seen.add(media)
            length = str(episode.get("length", ""))
            if length not in (str(size), f"{size:,}"):
                raise ValueError(f"Expected length {size} bytes for {media}, got {length!r}")
            duration = required(episode, "duration")
            if not re.fullmatch(r"[0-9]{2}:[0-5][0-9]:[0-5][0-9]", duration):
                raise ValueError("Use a quoted HH:MM:SS duration")
            published = parsedate_to_datetime(required(episode, "published"))
            if published.tzinfo is None:
                raise ValueError("Include a time zone in published")
            item = ET.SubElement(channel, "item")
            for field in ("title", "description"):
                ET.SubElement(item, field).text = required(episode, field)
            ET.SubElement(item, "pubDate").text = format_datetime(
                published.astimezone(timezone.utc), usegmt=True
            )
            ET.SubElement(item, "guid", isPermaLink="false").text = media
            ET.SubElement(item, "enclosure", url=media, length=str(size), type=mime)
            ET.SubElement(item, f"{{{ITUNES}}}duration").text = duration
        except (ValueError, OverflowError) as error:
            raise ValueError(f"Episode {index}: {error}") from error

    ET.indent(root)
    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    ET.fromstring(data)  # Catch invalid XML characters before opening the output.
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True, help="Public directory containing the feed")
    parser.add_argument("--source", type=Path, default=Path(__file__).with_name("feed.yaml"))
    parser.add_argument("-o", "--output", type=Path, default=Path("feed.xml"))
    parser.add_argument("--check", action="store_true", help="Validate without writing XML")
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".xml" or args.output.is_symlink():
            raise ValueError("Choose a regular .xml output path")
        data = build(args.source, args.base_url, args.output.name)
        if args.check:
            print(f"Validated {args.source}")
        else:
            args.output.write_bytes(data)
            print(f"Wrote {args.output}")
    except (ValueError, OSError, yaml.YAMLError, ET.ParseError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
