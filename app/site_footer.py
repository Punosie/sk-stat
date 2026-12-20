"""One footer for every page (the app, the /analyses, /faq and guide pages, and the legal pages): links grouped into
columns by what they are for, with the authors' names on their own line."""
from __future__ import annotations

from datetime import datetime
from html import escape
from urllib.parse import quote

GROUPS = [
    ("Analyse", [("/analyses", "All analyses"), ("/#which-test", "Which test?"), ("/#examples", "Examples"),
                 ("/#template", "Data template")]),
    ("Made for", [("/use-cases/students-thesis", "Thesis students"), ("/use-cases/agronomy-field-trials", "Field trials"),
                      ("/use-cases/plant-breeding", "Plant breeders"), ("/use-cases/biology-lab", "Biology labs"),
                      ("/use-cases/research-graphs", "Research graphs")]),
    ("Learn", [("/guides", "Guides"), ("/faq", "FAQ"), ("/glossary", "Glossary"), ("/validation", "Validation")]),
    ("SK Stat", [("/about", "About"), ("/cite", "Cite"), ("/changelog", "Changelog"), ("/contact", "Contact")]),
    ("Legal", [("/terms", "Terms"), ("/privacy", "Privacy"), ("/disclaimer", "Disclaimer"), ("/licenses", "Licenses")]),
]


SHARE_TEXT = ("Free statistics for agri theses: ANOVA with C.D., SE(m) and C.V., split plot, heritability, path "
              "analysis and more. No login: ")
WA_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l1.3-3.9A8 8 0 1 1 8 19.1z"/>'
           '<path d="M9 9.5c.3 2 2.2 4.2 4.5 4.9l1.2-1.1 1.8.9-.4 1.6c-3.6.4-7.6-3.4-7.4-7.1l1.6-.4.8 1.8z"/></svg>')


def share_link(url: str) -> str:
    """'Share with your batch': opens WhatsApp (the app on phones, WhatsApp Web on computers) with a ready message."""
    # api.whatsapp.com/send is where wa.me redirects (302): linking it directly avoids a redirect on every page, and
    # nofollow keeps crawlers from following a share action
    href = "https://api.whatsapp.com/send?text=" + quote(SHARE_TEXT + url, safe="")
    return (f'<a class="sf-share" href="{escape(href)}" target="_blank" rel="nofollow noopener">{WA_ICON}'
            "Share with your batch on WhatsApp</a>")


def _slug(title: str) -> str:
    return "".join(ch if ch.isalnum() else "-" for ch in title.lower())


def site_footer(version: str, extra_class: str = "", share_url: str = "https://sk-stat.vercel.app/") -> str:
    cols = "".join(
        f'<div class="sf-col"><p class="sf-h" id="sf-{_slug(title)}">{escape(title)}</p>'
        f'<ul aria-labelledby="sf-{_slug(title)}">'
        + "".join(f'<li><a href="{href}">{label}</a></li>' for href, label in links) + "</ul></div>"
        for title, links in GROUPS)
    cls = f"site-foot {extra_class}".strip()
    return f"""<footer class="{cls}">
  <div class="sf-top">
    <div class="sf-about">
      <a class="sf-brand" href="/"><img src="/static/logo.svg?v={version}" width="22" height="22" alt="">SK Stat</a>
      <p>Free statistics for agricultural research. No login, nothing stored on our servers.</p>
      {share_link(share_url)}
    </div>
    <nav class="sf-cols" aria-label="Site">{cols}</nav>
  </div>
  <div class="sf-bottom">
    <span>© {datetime.now().year} SK Stat</span>
    <span class="sf-credit">Made by Shubhankar Kaushik &amp; Shashank Kaushik</span>
  </div>
</footer>"""
