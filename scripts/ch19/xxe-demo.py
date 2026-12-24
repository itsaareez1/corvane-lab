#!/usr/bin/env python3
"""xxe-demo.py FILE: parses an XML file the way Thursday's portal did,
with external entities on, and prints each element's text. Run it to
see what a parser that loads entities does with a URL. LAB ONLY."""
import sys
import xml.sax
from xml.sax.handler import ContentHandler, feature_external_ges


class Show(ContentHandler):
    def __init__(self):
        super().__init__()
        self.text = ""

    def characters(self, content):
        self.text += content

    def endElement(self, name):
        if self.text.strip():
            print(f"{name}: {self.text.strip()}")
        self.text = ""


parser = xml.sax.make_parser()
parser.setFeature(feature_external_ges, True)    # as rc1 did
parser.setContentHandler(Show())
parser.parse(sys.argv[1])
