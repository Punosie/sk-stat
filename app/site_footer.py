"""One footer for every page (the app, the /analyses, /faq and guide pages, and the legal pages): links grouped into
columns by what they are for, with the authors' names on their own line."""
from __future__ import annotations

from datetime import datetime

GROUPS = [
    ("Analyse", [("/analyses", "All analyses"), ("/#which-test", "Which test?"), ("/#examples", "Examples"),
                 ("/#template", "Data template")]),
    ("Learn", [("/guides", "Guides"), ("/faq", "FAQ"), ("/glossary", "Glossary"), ("/validation", "Validation")]),
    ("SK Stat", [("/about", "About"), ("/cite", "Cite"), ("/changelog", "Changelog"), ("/contact", "Contact")]),
    ("Legal", [("/terms", "Terms"), ("/privacy", "Privacy"), ("/disclaimer", "Disclaimer"), ("/licenses", "Licenses")]),
]


def site_footer(version: str, extra_class: str = "") -> str:
    cols = "".join(
        f'<div class="sf-col"><p class="sf-h" id="sf-{title.lower().replace(" ", "-")}">{title}</p>'
        f'<ul aria-labelledby="sf-{title.lower().replace(" ", "-")}">'
        + "".join(f'<li><a href="{href}">{label}</a></li>' for href, label in links) + "</ul></div>"
        for title, links in GROUPS)
    cls = f"site-foot {extra_class}".strip()
    return f"""<footer class="{cls}">
  <div class="sf-top">
    <div class="sf-about">
      <a class="sf-brand" href="/"><img src="/static/logo.svg?v={version}" width="22" height="22" alt="">SK Stat</a>
      <p>Free statistics for agricultural research. No login, nothing stored.</p>
    </div>
    <nav class="sf-cols" aria-label="Site">{cols}</nav>
  </div>
  <div class="sf-bottom">
    <span>© {datetime.now().year} SK Stat</span>
    <span class="sf-credit">Made by Shubhankar Kaushik &amp; Shashank Kaushik</span>
  </div>
</footer>"""
