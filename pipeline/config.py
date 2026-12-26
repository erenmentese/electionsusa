"""Site- and race-level configuration for ElectionsUSA.

Everything that is likely to change between election cycles lives here:
race definitions, candidate names, Wikipedia source pages, prediction-market
slugs, dates and site metadata.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SEED_DIR = DATA_DIR / "seed"
SITE_DIR = ROOT / "site"
TEMPLATE_DIR = SITE_DIR / "templates"
STATIC_DIR = SITE_DIR / "static"
DIST_DIR = ROOT / "dist"

SITE = {
    "name": "ElectionsUSA",
    "domain": "electionsusa.org",
    "url": "https://electionsusa.org",
    "tagline": "Open poll averages, pollster ratings and odds for U.S. elections",
    "description": (
        "Transparent, free polling averages for the 2028 presidential election, "
        "the Democratic and Republican primaries, presidential approval, "
        "pollster accuracy ratings and prediction-market odds. Open data, open methodology."
    ),
    "author": "ElectionsUSA Data Desk",  # byline used until `editor` is filled in
    # The named editor shown on About and as founder/author in structured data. Leave name empty to
    # keep the desk byline; nothing about a person is published until these are filled in.
    "editor": {
        "name": "Eren Menteşe",
        "role": "Founder and editor",
        "bio": ("Eren works in marketing communications in Istanbul, on brand strategy and campaign management, "
                "and built ElectionsUSA as an independent, personal project."),
        "same_as": ["https://www.linkedin.com/in/ernmentese/", "https://github.com/erenmentese"],
    },
    "founding_date": "2026-10",  # launched October 2026 (see About)
    "alternate_name": "ElectionsUSA.org",
    "issues_url": "https://github.com/erenmentese/electionsusa/issues/new",
    "terms_updated": "November 3, 2026",
    "contact_email": "ernmentesee@gmail.com",  # hello@electionsusa.org once forwarding is set up
    # Kit (kit.com, free up to 10,000 subscribers) form ID for the footer signup; empty = no signup form
    "newsletter_form_id": "",
    "twitter": "@ElectionsUSAorg",  # e.g. "@electionsusa"
    "github_repo": "erenmentese/electionsusa",  # e.g. "yourname/electionsusa" (enables data-download links)
    "adsense_client": "ca-pub-2827580140139884",  # empty = no AdSense script, no ads.txt
    # AdSense ad-unit IDs (numeric, from AdSense > Ads > By ad unit) by placement, e.g. {"home-top": "1234567890"}.
    # A placement without an ID renders nothing, so the site can go through AdSense review with only the script.
    "ad_slots": {"default": "5731455665"},  # display unit "electionsusa-in-content" (responsive)
    "analytics_snippet": "",  # paste a privacy-friendly analytics tag (Plausible, GoatCounter...)
    "ga4_id": "G-MN0XEQY44B",  # Google Analytics 4 measurement ID; empty = no GA4 tag
    # Google Consent Mode: analytics/ad cookies start "denied" here (EEA + UK + Switzerland)
    # and analytics "granted" everywhere else (ad cookies only once adsense_client is set).
    # A consent banner (CMP) can later flip them to granted.
    "consent_regions": [
        "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT",
        "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE",  # EU
        "GF", "GP", "MQ", "RE", "YT", "MF", "AX",  # EU territories Google geolocates under their own codes
        "IS", "LI", "NO",  # rest of the EEA
        "GB", "CH",
    ],
    "privacy_updated": "December 23, 2026",  # bump whenever privacy.html text changes
    "language": "en",
}

# IndexNow (Bing, Yandex, Seznam, Naver): a public key, served as /<key>.txt to prove we own the host
INDEXNOW_KEY = "36bf3447839bd9e4905fcd0232434aa0"

# Key dates --------------------------------------------------------------
ELECTION_DAY_2028 = date(2028, 11, 7)
MIDTERM_DAY_2026 = date(2026, 11, 3)
IOWA_CAUCUS_2028 = None  # set once the DNC/RNC calendars are published
INAUGURATION_2029 = date(2029, 1, 20)

# When each kind of hand-maintained page last changed in substance: its sitemap lastmod and on-page date.
# Bump the entry in the same commit that changes the page (data pages date themselves from their data).
PAGE_REVISED = {
    "results": date(2026, 10, 31),      # state and year results pages, the 2028 map (certified 1976-2024 data)
    "scorecard": date(2026, 11, 3),     # /pollsters/ and pollster pages without a recent poll
    "methodology": date(2026, 12, 23),
    "about": date(2026, 11, 4),
}

# DNC: early window approved by the full DNC on August 15, 2026 (Rules and Bylaws proposal of July 24).
# RNC: the full committee voted on September 10, 2026 to keep Iowa, New Hampshire, Nevada and South Carolina first; no dates.
DNC_CALENDAR_SOURCE = "https://democrats.org/dnc-votes-to-officially-select-early-states-for-2028-democratic-presidential-nominating-calendar/"
DNC_DEBATES_SOURCE = "https://democrats.org/dnc-announces-framework-for-the-2028-democratic-presidential-primary-debates/"
PHILADELPHIA_SOURCE = "https://6abc.com/post/dnc-news-democratic-national-committee-chooses-philadelphia-2028-convention-xfinity-mobile-arena/20158640/"
DNC_CONVENTION_SOURCE = "https://democrats.org/dnc-announces-2028-convention-date-and-host-city-frontrunners/"
FHQ_CALENDAR = "https://www.frontloadinghq.com/p/the-2028-presidential-primary-calendar.html"
FHQ_MICHIGAN = "https://www.frontloadinghq.com/2026/12/michigan-primary-bill-headed-to-governor.html"
RNC_CALENDAR_SOURCE = "https://www.southcarolinapublicradio.org/sc-news/2026-09-14/south-carolina-keeps-first-in-the-south-slot-on-gop-2028-presidential-calendar"
NH_SOURCE = "https://www.nhpr.org/nh-news/2026-12-02/carleigh-beriont-nh-newhampshire-secretary-of-state-voting-elections-politics"

PRIMARY_CALENDAR_2028 = [
    # (when, what, note, source url, status): status "set" (party-approved) or "tentative"
    ("Jun 2027", "First Democratic primary debate", "Planned by the DNC, with a second in July 2027. Exact dates, places and entry rules are due in January 2027.", DNC_DEBATES_SOURCE, "tentative"),
    ("Jan 2028", "Republican contests begin in Iowa, then New Hampshire, Nevada and South Carolina",
     "The full RNC voted on September 10, 2026 to keep these four first. No dates are set; Jan 3 (Iowa) and Jan 11 (New Hampshire) are estimates.", RNC_CALENDAR_SOURCE, "tentative"),
    ("Jan 22, 2028", "South Carolina Democratic primary", "First contest on the Democratic calendar approved by the DNC on August 15, 2026.", DNC_CALENDAR_SOURCE, "set"),
    ("Feb 1, 2028", "Nevada Democratic primary", "DNC-approved early window.", DNC_CALENDAR_SOURCE, "set"),
    ("Feb 8, 2028", "New Hampshire Democratic primary", "DNC-approved date; New Hampshire law requires its primary to come first, and the secretary of state alone sets the date, so the state-run primary may be earlier and this contest party-run.", NH_SOURCE, "tentative"),
    ("Feb 15, 2028", "New Mexico Democratic primary", "DNC-approved date; New Mexico law currently sets its primary in June, so the date needs a law change or a party-run contest.", FHQ_CALENDAR, "tentative"),
    ("Feb 22, 2028", "Michigan Democratic primary", "DNC-approved date, and already the date in Michigan law, but the DNC also wants the legislature to limit that date to 2028.", FHQ_MICHIGAN, "tentative"),
    ("Feb 29, 2028", "Virginia Democratic primary", "DNC-approved date; Virginia law currently holds its primary on Super Tuesday, so it needs a law change.", FHQ_CALENDAR, "tentative"),
    ("Mar 7, 2028", "Super Tuesday", "The largest single day of delegate allocation; about 14 states are scheduled so far.", FHQ_CALENDAR, "set"),
    ("Mar 2028", "Last planned Democratic primary debate", "The twelfth of 12 in the DNC's initial plan.", DNC_DEBATES_SOURCE, "tentative"),
    ("Jun 6, 2028", "Final primaries", "The latest date on the calendar so far: Montana, New Jersey, New Mexico, South Dakota and Washington, D.C.", FHQ_CALENDAR, "tentative"),
    ("Aug 7–10, 2028", "Democratic National Convention, Philadelphia", "Dates announced on March 2, 2026; Philadelphia was named host city in December 2026.", (DNC_CONVENTION_SOURCE, PHILADELPHIA_SOURCE), "set"),
    ("Summer 2028", "Republican National Convention, Houston", "Houston was chosen in 2023. The dates have not been announced.", "https://www.houstonfirst.com/news/rnc-selects-houston-for-2028-republican-national-convention", "tentative"),
    ("Fall 2028", "General election debates", "No dates, places or sponsor have been announced.", "https://www.debates.org/news/", "tentative"),
    ("Nov 7, 2028", "Election Day", "Set by federal law: the Tuesday after the first Monday in November.", "", "set"),
    ("Dec 19, 2028", "Electors meet", "Electoral College votes are cast in the states, on the first Tuesday after the second Wednesday in December.", "https://www.law.cornell.edu/uscode/text/3/7", "set"),
    ("Jan 6, 2029", "Congress counts electoral votes", "", "", "set"),
    ("Jan 20, 2029", "Inauguration Day", "", "", "set"),
]
CALENDAR_CHECKED = "December 22, 2026"
DEBATES_CHECKED = "December 22, 2026"
SENATE_2028_CHECKED = "December 22, 2026"

# 2028 candidate status. Everyone in the primary averages is "not declared" unless listed here with a source.
# Statuses: "declared" (formal launch), "exploratory" (exploratory committee), "ruled out" (said they will not run).
CANDIDATES_CHECKED = "December 22, 2026"
CANDIDATE_STATUS_2028 = {
    # name: (status, public statement, source url). Statements are dated so a stale one reads as stale.
    "Gavin Newsom": ("not declared", 'Said in an interview published December 18, 2026 that the decision will come "over the course of the next month or two."',
                     "https://news.bloomberglaw.com/california-brief/newsom-says-time-is-running-out-to-decide-on-white-house-bid"),
    "Kamala Harris": ("not declared", 'Said in December 2026: "I am actively thinking about it," with no decision made.',
                      "https://foxnews.com/politics/kamala-harris-actively-mulling-2028-white-house-bid"),
    "Pete Buttigieg": ("not declared", 'Said on November 18, 2026 that nothing is coming "in the next few weeks."',
                       "https://www.ms.now/news/pac-launches-effort-recruit-pete-buttigieg-for-president-in-2028"),
    "Alexandria Ocasio-Cortez": ("ruled out", "Announced on December 8, 2026 a run for the U.S. Senate in 2028 instead of president. Pollsters may keep asking about a presidential run for a while.",
                                 "https://www.nbcnews.com/politics/2028-election/alexandria-ocasio-cortez-running-senate-forgoing-presidential-run-rcna613297"),
    "Josh Shapiro": ("not declared", 'Said on November 13, 2026 that it is a family decision: "When we\'re ready to say something, we\'ll let you know."',
                     "https://www.yahoo.com/news/politics/articles/shapiro-presidential-campaign-family-decision-202139418.html"),
    "Andy Beshear": ("not declared", 'Said on December 15, 2026, after reports of campaign hiring, that there was no announcement: "If we end up having that, I\'ll let you know."',
                     "https://www.whas11.com/article/news/politics/report-andy-beshear-begins-hiring-staff-for-2028-presidential-campaign/417-191aff01-8a78-4832-8972-8f1b24bbd043"),
    "Cory Booker": ("not declared", 'Said in November 2026 that a second run will get "a lot of hard thought."',
                    "https://foxnews.com/politics/exhaustion-lingers-after-2026-midterms-2028-white-house-race-already-underway"),
    "Jon Ossoff": ("not declared", 'Said in an October 2026 debate: "I\'m not running for president." Asked again on December 9, 2026, did not repeat it and said: "I don\'t covet an office."',
                   "https://newsweek.com/jon-ossoff-accused-of-dodging-question-about-2028-presidential-ambitions-12810647"),
    "Mark Kelly": ("not declared", 'Said on December 11, 2026 of a decision on 2028: "I don\'t have a timeline."',
                   "https://www.yahoo.com/news/politics/articles/sen-mark-kelly-tells-reporters-201538093.html"),
    "JB Pritzker": ("not declared", "Said in December 2026 that any decision will rest on what is best for Illinois.",
                    "https://chicago.suntimes.com/columnists/2026/12/11/pritzker-presidency-trump-education-tax-credit-program-rich-miller"),
    "JD Vance": ("not declared", 'Said in December 2026 that no decision has been made and that the new year is the time to "think about it seriously."',
                 "https://newsweek.com/jd-vance-admits-hes-a-procrastinator-as-2028-rumors-swirl-12810886"),
    "Marco Rubio": ("not declared", 'Asked about 2028 on December 9, 2026, said there are "no plans to do anything other than" the current two jobs.',
                    "https://www.wcax.com/2026/12/09/rubio-is-set-take-questions-his-political-future-divisive-trump-policies/"),
    "Ron DeSantis": ("not declared", "Said in November 2026 that smart contenders would wait to see how things develop.",
                     "https://justthenews.com/politics-policy/elections/desantis-rejects-supreme-court-speculation-nation-looks-2028-election"),
    "Donald Trump Jr.": ("not declared", 'Posted in May 2025: "ZERO interest in running for office in 28 or anytime soon," '
                         "without ruling it out for later.",
                         "https://www.foxnews.com/politics/donald-trump-jr-has-zero-interest-2028-run-isnt-ruling-out-possibility-political-future"),
    "Nikki Haley": ("ruled out", 'Said on November 29, 2026: "Well, I\'m not running."',
                    "https://www.yahoo.com/news/politics/articles/m-not-running-nikki-haley-181008831.html"),
    "Robert F. Kennedy Jr.": ("ruled out", 'Said on May 7, 2026: "No, I\'m not going to run."',
                              "https://www.cbsnews.com/news/robert-f-kennedy-rfk-jr-says-not-running-president-2028/"),
}

# Analysis pieces and the day each was first published (datePublished never moves)
ANALYSIS_PUBLISHED = {
    "final-generic-ballot-2026": date(2026, 11, 3),
}

# Party colours used across charts (kept muted for accessibility)
PARTY_COLORS = {
    "DEM": "#1e40af",
    "REP": "#b91c1c",
    "IND": "#7c3aed",
    "GRN": "#16a34a",
    "LIB": "#ca8a04",
    "OTHER": "#6b7280",
    "approve": "#1f7a4d",
    "disapprove": "#b91c1c",
    "undecided": "#9ca3af",
}


@dataclass
class Race:
    """A pollable contest or tracker rendered as one page."""

    id: str
    title: str
    slug: str  # output path, e.g. "2028/president/vance-vs-newsom"
    kind: str  # general | primary | approval | generic
    description: str
    candidates: list[str] = field(default_factory=list)
    parties: dict[str, str] = field(default_factory=dict)
    wikipedia_page: str | None = None  # page title used by fetch_wikipedia
    wikipedia_section_hint: str | None = None  # substring of the section/table heading
    half_life_days: int = 30
    menu: bool = True
    featured: bool = False
    short: str = ""  # compact label for tables

    @property
    def short_title(self) -> str:
        return self.short or self.title


RACES: list[Race] = [
    Race(
        id="approval-trump-2",
        short="Trump approval",
        title="Trump Approval Rating Tracker",
        slug="approval/trump",
        kind="approval",
        description="Polling average of President Trump's job approval, with every underlying poll and pollster.",
        candidates=["Approve", "Disapprove"],
        parties={"Approve": "approve", "Disapprove": "disapprove"},
        wikipedia_page="Opinion_polling_on_the_second_Trump_presidency",
        wikipedia_section_hint="Nationwide job approval",
        half_life_days=14,
        featured=True,
    ),
    Race(
        id="pres-2028-vance-newsom",
        short="Vance vs. Newsom",
        title="2028 Presidential Election Polls: Vance vs. Newsom",
        slug="2028/president/vance-vs-newsom",
        kind="general",
        description="Polling average for the most-tested hypothetical 2028 general election matchup: JD Vance (R) against Gavin Newsom (D).",
        candidates=["JD Vance", "Gavin Newsom"],
        parties={"JD Vance": "REP", "Gavin Newsom": "DEM"},
        wikipedia_page="Nationwide_opinion_polling_for_the_2028_United_States_presidential_election",
        wikipedia_section_hint="Vance vs. Newsom",
        half_life_days=45,
        featured=True,
    ),
    Race(
        id="pres-2028-vance-ocasio-cortez",
        short="Vance vs. Ocasio-Cortez",
        title="2028 Presidential Election Polls: Vance vs. Ocasio-Cortez",
        slug="2028/president/vance-vs-ocasio-cortez",
        kind="general",
        description="Polling average for a hypothetical JD Vance (R) vs. Alexandria Ocasio-Cortez (D) 2028 general election.",
        candidates=["JD Vance", "Alexandria Ocasio-Cortez"],
        parties={"JD Vance": "REP", "Alexandria Ocasio-Cortez": "DEM"},
        wikipedia_page="Nationwide_opinion_polling_for_the_2028_United_States_presidential_election",
        wikipedia_section_hint="Vance vs. Ocasio-Cortez",
        half_life_days=45,
    ),
    Race(
        id="pres-2028-vance-buttigieg",
        short="Vance vs. Buttigieg",
        title="2028 Presidential Election Polls: Vance vs. Buttigieg",
        slug="2028/president/vance-vs-buttigieg",
        kind="general",
        description="Polling average for a hypothetical JD Vance (R) vs. Pete Buttigieg (D) 2028 general election.",
        candidates=["JD Vance", "Pete Buttigieg"],
        parties={"JD Vance": "REP", "Pete Buttigieg": "DEM"},
        wikipedia_page="Nationwide_opinion_polling_for_the_2028_United_States_presidential_election",
        wikipedia_section_hint="Vance vs. Buttigieg",
        half_life_days=45,
    ),
    Race(
        id="pres-2028-vance-harris",
        short="Vance vs. Harris",
        title="2028 Presidential Election Polls: Vance vs. Harris",
        slug="2028/president/vance-vs-harris",
        kind="general",
        description="Polling average for a hypothetical JD Vance (R) vs. Kamala Harris (D) 2028 general election.",
        candidates=["JD Vance", "Kamala Harris"],
        parties={"JD Vance": "REP", "Kamala Harris": "DEM"},
        wikipedia_page="Nationwide_opinion_polling_for_the_2028_United_States_presidential_election",
        wikipedia_section_hint="Vance vs. Harris",
        half_life_days=45,
    ),
    Race(
        id="pres-2028-rubio-newsom",
        short="Rubio vs. Newsom",
        title="2028 Presidential Election Polls: Rubio vs. Newsom",
        slug="2028/president/rubio-vs-newsom",
        kind="general",
        description="Polling average for a hypothetical Marco Rubio (R) vs. Gavin Newsom (D) 2028 general election.",
        candidates=["Marco Rubio", "Gavin Newsom"],
        parties={"Marco Rubio": "REP", "Gavin Newsom": "DEM"},
        wikipedia_page="Nationwide_opinion_polling_for_the_2028_United_States_presidential_election",
        wikipedia_section_hint="Rubio vs. Newsom",
        half_life_days=45,
    ),
    Race(
        id="pres-2028-rubio-harris",
        short="Rubio vs. Harris",
        title="2028 Presidential Election Polls: Rubio vs. Harris",
        slug="2028/president/rubio-vs-harris",
        kind="general",
        description="Polling average for a hypothetical Marco Rubio (R) vs. Kamala Harris (D) 2028 general election.",
        candidates=["Marco Rubio", "Kamala Harris"],
        parties={"Marco Rubio": "REP", "Kamala Harris": "DEM"},
        wikipedia_page="Nationwide_opinion_polling_for_the_2028_United_States_presidential_election",
        wikipedia_section_hint="Rubio vs. Harris",
        half_life_days=45,
    ),
    Race(
        id="dem-primary-2028",
        short="Dem primary",
        title="2028 Democratic Primary Polls",
        slug="2028/democratic-primary",
        kind="primary",
        description="National polling average for the 2028 Democratic presidential nomination.",
        candidates=["Gavin Newsom", "Kamala Harris", "Pete Buttigieg", "Alexandria Ocasio-Cortez", "Josh Shapiro", "Andy Beshear", "Cory Booker", "Jon Ossoff", "Mark Kelly", "JB Pritzker", "Other/Undecided"],
        parties={c: "DEM" for c in ["Gavin Newsom", "Kamala Harris", "Pete Buttigieg", "Alexandria Ocasio-Cortez", "Josh Shapiro", "Andy Beshear", "Cory Booker", "Jon Ossoff", "Mark Kelly", "JB Pritzker"]} | {"Other/Undecided": "undecided"},
        wikipedia_page="Nationwide_opinion_polling_for_the_2028_Democratic_Party_presidential_primaries",
        wikipedia_section_hint="National",
        half_life_days=60,
        featured=True,
    ),
    Race(
        id="gop-primary-2028",
        short="GOP primary",
        title="2028 Republican Primary Polls",
        slug="2028/republican-primary",
        kind="primary",
        description="National polling average for the 2028 Republican presidential nomination.",
        candidates=["JD Vance", "Marco Rubio", "Ron DeSantis", "Donald Trump Jr.", "Nikki Haley", "Robert F. Kennedy Jr.", "Other/Undecided"],
        parties={c: "REP" for c in ["JD Vance", "Marco Rubio", "Ron DeSantis", "Donald Trump Jr.", "Nikki Haley", "Robert F. Kennedy Jr."]} | {"Other/Undecided": "undecided"},
        wikipedia_page="Nationwide_opinion_polling_for_the_2028_Republican_Party_presidential_primaries",
        wikipedia_section_hint="National",
        half_life_days=60,
        featured=True,
    ),
    Race(
        id="generic-ballot-2026",
        short="Generic ballot",
        title="2026 Generic Congressional Ballot",
        slug="2026/generic-ballot",
        kind="generic",
        description="Polling average of the national generic congressional ballot ahead of the November 3, 2026 midterm elections.",
        candidates=["Democrats", "Republicans"],
        parties={"Democrats": "DEM", "Republicans": "REP"},
        wikipedia_page="2026_United_States_elections",
        wikipedia_section_hint="Polling",
        half_life_days=14,
        featured=True,
    ),
]

RACE_BY_ID = {r.id: r for r in RACES}

# Prediction markets -----------------------------------------------------
# Polymarket "gamma" API event slugs. Verify these against the live site; markets get renamed
# between cycles. Kalshi lists the same contests; it is linked from /markets/, not republished.
KALSHI_URL = "https://kalshi.com/"
MARKETS = [
    {
        "id": "pres-2028-winner",
        "title": "2028 Presidential Election Winner",
        "polymarket_slug": "presidential-election-winner-2028",
        "compare_race": None,
    },
    {
        "id": "dem-nominee-2028",
        "title": "2028 Democratic Nominee",
        "polymarket_slug": "democratic-presidential-nominee-2028",
        "compare_race": "dem-primary-2028",
    },
    {
        "id": "gop-nominee-2028",
        "title": "2028 Republican Nominee",
        "polymarket_slug": "republican-presidential-nominee-2028",
        "compare_race": "gop-primary-2028",
    },
]

# 538 letter grades -> averaging weight. Unrated pollsters get 0.6.
GRADE_WEIGHTS = {
    "A+": 1.0, "A": 0.95, "A-": 0.9, "A/B": 0.85,
    "B+": 0.8, "B": 0.75, "B-": 0.7, "B/C": 0.65,
    "C+": 0.6, "C": 0.55, "C-": 0.5, "C/D": 0.45,
    "D+": 0.4, "D": 0.35, "D-": 0.3, "F": 0.1,
}
DEFAULT_GRADE_WEIGHT = 0.6

# Social bot (X / Twitter) -------------------------------------------------
BOT = {
    "handle": "@ElectionsUSAorg",               # e.g. "@electionsusa" (shown on cards when set)
    "fresh_days": 10,             # only announce polls whose fieldwork ended this recently
    "max_posts_per_run": 1,       # one post per run; runs every two hours, posts only at U.S. hours
    "max_posts_per_day": 6,
    "include_links": False,       # X charges ~13x more for posts containing a URL
    "hashtags": [],               # e.g. ["#2028Election"]; keep it to one at most
    "roundup_weekday": 0,         # Monday (UTC)
    "election_milestones": [700, 600, 500, 400, 365, 300, 250, 200, 150, 100, 75, 60, 50, 45,
                            30, 21, 14, 10, 7, 6, 5, 4, 3, 2, 1, 0],
    "midterm_milestones": [30, 14, 7, 3, 1, 0],
    # One-off posts that link a page, each sent once inside its UTC window. They carry a link on
    # purpose, so each costs more than a normal post (see include_links).
    "campaigns": [
        {"key": "campaign:2026-midterm-day", "race": "generic-ballot-2026", "moment": "day",
         "start": "2026-11-03T12:00:00+00:00", "end": "2026-11-04T00:00:00+00:00"},
        {"key": "campaign:2026-midterm-after", "race": "generic-ballot-2026", "moment": "after",
         "start": "2026-11-04T12:00:00+00:00", "end": "2026-11-05T12:00:00+00:00"},
    ],
}
