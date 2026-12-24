#!/usr/bin/env python3
"""encode.py: show what one piece of text must become in each place
it can go in an HTML page. The right encoding depends on the context.
  ./encode.py 'Oslo" autofocus onfocus="alert(1)'"""
import html
import json
import sys
from urllib.parse import quote

text = sys.argv[1]
print("text:            ", text)
print("HTML text:       ", text.replace("&", "&amp;").replace("<", "&lt;")
      .replace(">", "&gt;"))
print("HTML attribute:  ", html.escape(text, quote=True))
print("JavaScript string:", json.dumps(text).replace("<", "\\u003c"))
print("URL parameter:   ", quote(text, safe=""))
