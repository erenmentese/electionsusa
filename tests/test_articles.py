import json
import re
from datetime import date

import pytest

from pipeline import articles, build, config, weekly
from pipeline.build import load_data


def test_every_written_article_parses_with_safe_inline_markup():
    pieces = [articles.parse(p) for p in sorted(articles.CONTENT_DIR.glob("*.md"))]
    assert len(pieces) >= 3
    for a in pieces:
        assert len(a["headline"]) <= 60 and len(a["dek"]) <= 155 and a["body"]  # titles and descriptions fit search results
    assert str(articles.inline("<b>x</b> & [poll](/approval/trump/)")) == '&lt;b&gt;x&lt;/b&gt; &amp; <a href="/approval/trump/">poll</a>'
    assert 'rel="nofollow noopener"' in articles.inline("[src](https://example.com/a)")
    with pytest.raises(ValueError):
        articles.inline("[src](http://example.com/a)")


def test_a_piece_stays_unpublished_before_its_date(site):
    assert not (site / "analysis" / "when-will-2028-presidential-candidates-announce").exists()
    assert "No updates yet." in (site / "updates" / "index.html").read_text()   # the nav link never 404s


def test_written_analysis_is_published_bylined_and_linked(analysis_site):
    index = (analysis_site / "analysis" / "index.html").read_text()
    home = (analysis_site / "index.html").read_text()
    head = re.search(r'<header class="site-header">(.*?)</header>', home, re.S).group(1)
    assert 'href="/analysis/"' in head and "Latest analysis" in home
    for a in articles.load(date(2026, 11, 9)):
        page = (analysis_site / a["path"].strip("/") / "index.html").read_text()
        assert a["path"] in index
        assert '<a href="/about/#editor" rel="author">Eren Menteşe</a>' in page
        ld = [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]
        art = next(x for x in ld if x.get("@type") == "Article")
        assert art["author"]["name"] == "Eren Menteşe" and art["datePublished"] == a["published"].isoformat()
        for href in re.findall(r'href="(/[^"#?]*)"', page):  # every internal link in the piece resolves
            target = analysis_site / href.strip("/")
            assert (target / "index.html").exists() or target.is_file(), (a["path"], href)


def test_weekly_numbers_cover_every_tracked_race():
    polls, _, ratings = load_data()
    rows = weekly.moves(polls, ratings, date(2026, 11, 8))
    assert [r["race"].id for r in rows] == list(weekly.RACES)
    md = weekly.markdown(polls, ratings, date(2026, 11, 8))
    assert "| Average | Now | A week earlier | Change |" in md and "| Poll | Ended | Race | Result |" in md


def test_articles_link_more_analysis_and_carry_ad_positions(tmp_path, monkeypatch):
    monkeypatch.setitem(config.SITE, "ad_slots", {"default": "1234567890"})
    monkeypatch.setattr(config, "DIST_DIR", tmp_path / "dist")
    dist = build.build(date(2026, 11, 9))
    page = (dist / "analysis" / "how-the-2028-primary-calendar-works" / "index.html").read_text()
    assert 'id="more-h"' in page and "/analysis/when-will-2028-presidential-candidates-announce/" in page
    assert page.count('data-ad-slot="1234567890"') == 2 and 'id="explore-h"' in page
    for path, n in [("2028/candidates", 2), ("2028", 1), ("2028/calendar", 1), ("2026/pollster-accuracy", 1)]:
        assert (dist / path / "index.html").read_text().count('data-ad-slot="1234567890"') >= n, path


def test_every_update_is_short_sourced_and_tied_to_data():
    pieces = [articles.parse(p, "updates") for p in sorted(articles.UPDATES_DIR.glob("*.md"))]
    assert pieces
    for a in pieces:
        assert len(a["headline"]) <= 60 and len(a["dek"]) <= 155 and a["body"], a["slug"]
        assert a["source"].startswith("https://") and a["related"], a["slug"]   # a primary source and the data it changes
        assert a["path"] == f"/updates/{a['slug']}/"


def test_updates_section_is_published_as_news(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DIST_DIR", tmp_path / "dist")
    AS_OF = date(2026, 12, 5)
    site = build.build(AS_OF)
    index = (site / "updates" / "index.html").read_text()
    home = (site / "index.html").read_text()
    assert 'href="/updates/"' in home                                     # in the site nav
    robots = (site / "robots.txt").read_text()
    assert "Sitemap: https://electionsusa.org/news-sitemap.xml" in robots and (site / "news-sitemap.xml").exists()
    for a in articles.load(AS_OF, articles.UPDATES_DIR, "updates"):
        page = (site / a["path"].strip("/") / "index.html").read_text()
        assert a["path"] in index and "The data behind this update" in page and a["source"] in page
        ld = [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]
        assert any(x.get("@type") == "NewsArticle" for x in ld)
    news = (site / "news-sitemap.xml").read_text()
    assert news.count("<news:news>") == len(articles.load(AS_OF, articles.UPDATES_DIR, "updates"))
    assert "<news:news>" not in build.build(date(2026, 12, 9)).joinpath("news-sitemap.xml").read_text()  # two days only
    for a in articles.load(AS_OF, articles.UPDATES_DIR, "updates"):
        page = (site / a["path"].strip("/") / "index.html").read_text()
        for href in re.findall(r'href="(/[^"#?]*)', page):                 # every internal link resolves
            target = site / href.strip("/")
            assert (target / "index.html").exists() or target.is_file(), (a["path"], href)
