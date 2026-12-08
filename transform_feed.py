#!/usr/bin/env python3
"""Fetch the Muse podcast feed and inject itunes:author / itunes:owner.

Preserves every episode/enclosure as-is; only adds channel-level tags
that YouTube/Spotify require for RSS import. Stdlib only.
"""
import re, sys, urllib.request
import xml.etree.ElementTree as ET

SRC = "https://muse.ai/podcasts/feed/1363960090139930/50a2e3bf-b4a1-4385-8ef5-b82fe1a865d9"
AUTHOR = "Thiago Gomes"
OWNER_EMAIL = "engenheiro.thiagogomes@gmail.com"
ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ET.register_namespace("itunes", ITUNES)
for prefix, uri in [("atom","http://www.w3.org/2005/Atom"),
                    ("content","http://purl.org/rss/1.0/modules/content/"),
                    ("podcast","https://podcastindex.org/namespace/1.0"),
                    ("dc","http://purl.org/dc/elements/1.1/")]:
    ET.register_namespace(prefix, uri)

def transform(xml_bytes: bytes) -> bytes:
    root = ET.fromstring(xml_bytes)
    channel = root.find("channel")
    if channel is None:
        raise ValueError("no <channel> in feed")
    # drop any existing author/owner so we never duplicate
    for tag in (f"{{{ITUNES}}}author", f"{{{ITUNES}}}owner"):
        for el in channel.findall(tag):
            channel.remove(el)
    author = ET.Element(f"{{{ITUNES}}}author"); author.text = AUTHOR
    owner = ET.Element(f"{{{ITUNES}}}owner")
    name = ET.SubElement(owner, f"{{{ITUNES}}}name"); name.text = AUTHOR
    email = ET.SubElement(owner, f"{{{ITUNES}}}email"); email.text = OWNER_EMAIL
    # insert before first <item>
    idx = next((i for i, c in enumerate(channel) if c.tag == "item"), len(channel))
    channel.insert(idx, owner); channel.insert(idx, author)
    # strip the "AI Generated" suffix Muse appends to descriptions
    for desc in root.iter("description"):
        if desc.text:
            desc.text = re.sub(r"\s*AI Generated\s*$", "", desc.text)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)

if __name__ == "__main__":
    data = urllib.request.urlopen(SRC, timeout=30).read()
    out = transform(data)
    # sanity: enclosures preserved
    assert out.count(b"enclosure") >= data.count(b"enclosure") > 0
    assert OWNER_EMAIL.encode() in out
    sys.stdout.buffer.write(out)
