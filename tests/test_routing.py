import json
import re

from pipeline import config


def test_2028_hubs_exist_and_sit_in_breadcrumbs(site):
    hub = (site / "2028" / "index.html").read_text()
    pres = (site / "2028" / "president" / "index.html").read_text()
    assert 'href="/2028/president/vance-vs-newsom/"' in pres and 'href="/2028/democratic-primary/"' in hub
    race = (site / "2028" / "president" / "vance-vs-newsom" / "index.html").read_text()
    crumbs = next(json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', race, re.S) if "BreadcrumbList" in b)
    assert [i["item"].removeprefix(config.SITE["url"]) for i in crumbs["itemListElement"]] == [
        "/", "/2028/", "/2028/president/", "/2028/president/vance-vs-newsom/"]
    sitemap = (site / "sitemap.xml").read_text()
    assert "<loc>https://electionsusa.org/2028/</loc><lastmod>" in sitemap and "/2028/president/</loc><lastmod>" in sitemap


def test_vercel_redirects_and_404_noindex(site):
    v = json.loads((config.ROOT / "vercel.json").read_text())
    assert v["trailingSlash"] is True
    redirects = {(r["source"], r["destination"]): r for r in v["redirects"]}
    assert redirects[("/approval/", "/approval/trump/")]["statusCode"] == 301
    assert redirects[("/index.html", "/")]["statusCode"] == 301
    host = next(r for r in v["redirects"] if r.get("has"))
    assert re.fullmatch(host["has"][0]["value"], "electionsusa.vercel.app") and host["destination"] == "https://electionsusa.org/$1"
    assert host["permanent"] is True  # 308
    page = (site / "404.html").read_text()
    assert '<meta name="robots" content="noindex">' in page and "max-image-preview" not in page
    assert '<meta name="robots" content="max-image-preview:large">' in (site / "index.html").read_text()


def test_cloudflare_pages_headers_and_redirects_match_vercel(site):
    v = json.loads((config.ROOT / "vercel.json").read_text())
    headers = (site / "_headers").read_text()
    sitewide = headers.split("\n\n")[0].splitlines()
    assert sitewide[0] == "/*"
    assert {tuple(line.strip().split(": ", 1)) for line in sitewide[1:]} == {
        (h["key"], h["value"]) for h in v["headers"][0]["headers"]}
    assert "/404.html\n  X-Robots-Tag: noindex" in headers
    assert "https://:project.pages.dev/*\n  X-Robots-Tag: noindex" in headers  # no duplicate of the site in search
    rules = {tuple(line.split()) for line in (site / "_redirects").read_text().splitlines()}
    fixed = {(r["source"], r["destination"], str(r["statusCode"])) for r in v["redirects"] if "statusCode" in r}
    assert fixed <= rules
    # the only extra rules: pollsters that dropped below MIN_POLLS, sent to the scorecard instead of a 404
    assert all(s.startswith("/pollsters/") and d == "/pollsters/" and c == "301" for s, d, c in rules - fixed), rules - fixed
    workflow = (config.ROOT / ".github" / "workflows" / "update-and-deploy.yml").read_text()
    assert "sh build.sh" in workflow and "pages deploy dist --project-name=electionsusa" in workflow
    assert workflow.index("Run tests") < workflow.index("Deploy to Cloudflare Pages")  # only tested builds go live


def test_one_nav_on_every_page_with_more_menu_and_mobile_search(site):
    def links(html):
        head = re.search(r'<header class="site-header">(.*?)</header>', html, re.S).group(1)
        return re.findall(r'<a href="(/[^"]*)"', head)
    home = links((site / "index.html").read_text())
    inner_html = (site / "markets" / "index.html").read_text()
    assert home == links(inner_html)
    assert "/pollsters/" in home and "/data/" in home and "/markets/" in home
    assert "data-search-toggle" in inner_html  # phones get a search icon on inner pages


def test_indexnow_key_file_and_changed_urls(site):
    from pipeline import indexnow
    assert (site / f"{config.INDEXNOW_KEY}.txt").read_text() == config.INDEXNOW_KEY
    old = "<url><loc>https://e.org/a/</loc><lastmod>2026-11-01</lastmod></url><url><loc>https://e.org/b/</loc><lastmod>2026-11-01</lastmod></url>"
    new = "<url><loc>https://e.org/a/</loc><lastmod>2026-11-01</lastmod></url><url><loc>https://e.org/b/</loc><lastmod>2026-11-03</lastmod></url><url><loc>https://e.org/c/</loc></url>"
    assert indexnow.changed(new, old) == ["https://e.org/b/", "https://e.org/c/"]


def test_llms_txt_feed_and_api_table(site):
    import xml.etree.ElementTree as ET
    llms = (site / "llms.txt").read_text()
    assert "## Current averages" in llms and "/api/approval-trump-2.json" in llms and "CC BY-SA 4.0" in llms and "Cite as" in llms
    feed = ET.fromstring((site / "feed.xml").read_text())
    ns = {"a": "http://www.w3.org/2005/Atom"}
    assert len(feed.findall("a:entry", ns)) >= 5
    assert 'type="application/atom+xml"' in (site / "index.html").read_text()
    data = (site / "data" / "index.html").read_text()
    assert "/api/search-index.json" in data and "/llms.txt" in data


def test_icons_manifest_contrast_and_countdown_schema(site):
    import re
    assert (site / "favicon.ico").exists() and (site / "static" / "img" / "apple-touch-icon.png").exists()
    assert json.loads((site / "site.webmanifest").read_text())["icons"]
    css = (config.STATIC_DIR / "css" / "style.css").read_text()

    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    mute, paper = re.search(r"--mute:(#[0-9a-f]{6})", css).group(1), re.search(r"--paper:(#[0-9a-f]{6})", css).group(1)
    assert (lum(paper) + 0.05) / (lum(mute) + 0.05) >= 4.5  # WCAG AA for small text
    countdown = (site / "countdown" / "index.html").read_text()
    assert '"@type":"Event"' not in countdown and '"@type":"WebPage"' in countdown


def test_2028_candidates_page_lists_every_polled_candidate_with_sourced_status(site):
    page = (site / "2028" / "candidates" / "index.html").read_text()
    for race in config.RACES:
        if race.id in ("dem-primary-2028", "gop-primary-2028"):
            assert all(f"<b>{c}</b>" in page for c in race.candidates if c != "Other/Undecided")
    declared = [n for n, (status, _, _) in config.CANDIDATE_STATUS_2028.items() if status == "declared"]
    if not declared:
        assert "has formally declared a campaign" in page and "Declared</b>" not in page
    assert all(src.startswith("https://") for _, note, src in config.CANDIDATE_STATUS_2028.values() if note)
    assert '"@type":"FAQPage"' in page.replace(" ", "")
    assert 'href="/2028/candidates/"' in (site / "2028" / "index.html").read_text()
    assert "<loc>https://electionsusa.org/2028/candidates/</loc>" in (site / "sitemap.xml").read_text()


def test_home_after_the_midterm_window_turns_to_2028_and_keeps_the_2026_scorecard(tmp_path, monkeypatch):
    from datetime import date
    from pipeline import build
    monkeypatch.setattr(config, "DIST_DIR", tmp_path / "dist")
    home = (build.build(date(2026, 12, 10)) / "index.html").read_text()
    assert "How is 2028 looking?" in home and 'aria-labelledby="midterm-h"' not in home
    assert 'href="/2026/pollster-accuracy/"' in home and 'href="/2028/candidates/"' in home


def test_dead_end_pages_link_back_into_the_site(site):
    for page in ["states/ohio", "countdown", "2028/calendar", "markets", "pollsters", "2028/candidates"]:
        html = (site / page / "index.html").read_text()
        start = html.index('id="explore-h"')
        block = html[start:html.index("</section>", start)]  # the block only, not the footer
        assert 'href="/approval/trump/"' in block and 'href="/2028/map/"' in block
        assert f'href="/{page}/"' not in block  # never a link to the page itself


def test_candidate_profiles_with_black_and_white_credited_photos(site):
    from PIL import Image
    from pipeline import photos, pollsters
    credits = photos.load_credits()
    assert credits and all(c["license"] == "Public domain" or c["license"].startswith("CC BY") for c in credits.values())
    listing = (site / "2028" / "candidates" / "index.html").read_text()
    for race in config.RACES:
        if race.id not in ("dem-primary-2028", "gop-primary-2028"):
            continue
        for name in race.candidates:
            if name == "Other/Undecided":
                continue
            slug = pollsters.slugify(name)
            page = (site / "2028" / "candidates" / slug / "index.html").read_text()
            assert f"Is {name} running for president in 2028?" in page and '"@type": "ProfilePage"' in page
            assert f'href="/2028/candidates/{slug}/"' in listing
            if name in credits:
                c = credits[name]
                with Image.open(site / "static" / "img" / "candidates" / f"{slug}.jpg") as im:
                    assert im.mode == "L" and im.size == photos.SIZE
                assert c["source"] in page and "Converted to black and white" in page
                if c.get("license_url"):  # a CC licence needs its credit and link wherever the photo appears
                    assert c["license_url"] in page and c["license_url"] in listing


def test_candidate_profiles_reachable_from_nav_race_pages_and_hubs(site):
    from pipeline import photos, pollsters
    credits = photos.load_credits()
    head = re.search(r'<header class="site-header">(.*?)</header>', (site / "index.html").read_text(), re.S).group(1)
    assert 'href="/2028/candidates/"' in head
    assert 'href="/2028/candidates/"' in (site / "2028" / "president" / "index.html").read_text()
    profiled = {c for r in config.RACES if r.id in ("dem-primary-2028", "gop-primary-2028") for c in r.candidates} - {"Other/Undecided"}
    checked = 0
    for race in config.RACES:
        people = [c for c in race.candidates if c in profiled]
        if not race.slug.startswith("2028/") or not people:
            continue
        page = (site / race.slug / "index.html").read_text()
        if "No qualifying polls yet" in page:  # a new matchup waits outside the sitemap for its first poll
            assert 'content="noindex, follow"' in page and f"/{race.slug}/</loc>" not in (site / "sitemap.xml").read_text()
            continue
        for name in people:  # every candidate on a 2028 race page links to their profile
            assert f'href="/2028/candidates/{pollsters.slugify(name)}/"' in page, (race.slug, name)
            if credits.get(name, {}).get("license_url"):  # and a CC photo shown there carries its licence
                assert credits[name]["license_url"] in page
        checked += 1
    assert checked >= 3


def test_footer_links_the_x_account_on_every_page(site):
    handle = config.SITE["twitter"].lstrip("@")
    for page in ("index.html", "markets/index.html", "2028/candidates/index.html"):
        foot = (site / page).read_text().split('<footer class="site-footer">')[1]
        assert f'<a href="https://x.com/{handle}" rel="me noopener">' in foot
        assert 'href="/analysis/"' in foot and 'href="/2028/candidates/"' in foot


def test_candidate_pages_carry_dated_sourced_statements(site):
    jr = (site / "2028" / "candidates" / "donald-trump-jr" / "index.html").read_text()
    assert f"As of {config.CANDIDATES_CHECKED}, Donald Trump Jr. has not formally declared" in jr and "ZERO interest" in jr
    haley = (site / "2028" / "candidates" / "nikki-haley" / "index.html").read_text()
    assert "Nikki Haley is not running for president in 2028." in haley
    assert "Ruled out" in (site / "2028" / "candidates" / "index.html").read_text()
    # every statement says when it was made, so an old one reads as old
    assert all(re.search(r"20\d\d", note) for _, note, _ in config.CANDIDATE_STATUS_2028.values() if note.startswith(("Said", "Posted")))


def test_redirected_pollsters_have_no_page_and_countdown_answers_the_question(site):
    for line in (site / "_redirects").read_text().splitlines():
        src = line.split()[0]
        if src.startswith("/pollsters/"):
            assert not (site / src.strip("/") / "index.html").exists(), src  # never redirect away from a live page
    page = (site / "countdown" / "index.html").read_text()
    assert "<title>How Many Days Until the Next Presidential Election?" in page
    assert '<meta name="description" content="738 days to go as of October 31, 2026: the next U.S. presidential election is Tuesday' in page
