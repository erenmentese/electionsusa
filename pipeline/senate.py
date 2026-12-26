"""U.S. Senate results by state, 1976–2024, from the MIT Election Data and Science Lab (CC0).

One row in the source is one candidate on one ballot line in one round. This module folds that into one
Race per contest (regular or special) with its winner, using the final round:

- Georgia runoffs: the source marks a runoff as "runoff" or "gen runoff" (2020, 2022), or, in 1992 and
  2008, marks the November election "pre" and the runoff "gen". The January 2021 runoffs are filed
  under 2021 and belong to the 2020 cycle.
- Louisiana: the source mixes first-round and runoff rows (2002, 2016) and inflates both 2014 runoff
  totals by exactly 1,000,000, so Louisiana shows winners only, without vote shares. The top vote total
  still picks the right winner in every Louisiana race.
- Fusion voting (New York, Connecticut): a candidate's lines are added together, and the candidate is a
  Democrat or Republican if any line is.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

from . import config

SENATE = config.SEED_DIR / "medsl" / "1976-2024-senate.csv"

# Rows with no party label in the source, filled in from the candidates' parties.
PARTY_FIX = {
    (2010, "AK", "LISA MURKOWSKI"): "R",      # write-in campaign after losing the Republican primary
    (2020, "WY", "CYNTHIA M. LUMMIS"): "R",
    (2020, "WY", "MERAV BEN DAVID"): "D",
    (2022, "AK", "MURKOWSKI, LISA"): "R",     # top-four primary, ranked-choice general
    (2022, "AK", "TSHIBAKA, KELLY C."): "R",
}
# Votes the source attaches to the wrong candidate. Wyoming 1978: Alan Simpson won 82,908 to 50,456
# (Clerk of the House, "Statistics of the Congressional Election of November 7, 1978").
VOTE_FIX = {
    (1978, "WY", "ALAN KOOI SIMPSON"): 82908,
    (1978, "WY", "RAYMOND B. WHITAKER"): 50456,
}
# 2022 totals corrected to the FEC's "Federal Elections 2022": the source counts Iowa's blank and spoiled ballots as
# votes, and has partial returns for Missouri.
VOTE_FIX.update({(2022, "MO", "ERIC SCHMITT"): 1146966, (2022, "MO", "TRUDY BUSCH VALENTINE"): 872694})
TOTAL_FIX = {(2022, "MO"): 2069130, (2022, "IA"): 1216646}
# Contests where the source writes every name surname first without a comma ("WYDEN RON").
SURNAME_FIRST = {(2022, "OR")}
EXTRA_NOTES = {
    (1993, "TX"): "Runoff after an all-candidate first round on May 1.",
}
NOTES = {
    (2018, "MS", True): "Runoff result (November 27).",
    (2010, "AK", False): "Won as a write-in candidate.",
    (2022, "AK", False): "Ranked-choice count; shares are from the first round.",
}
NOT_CANDIDATES = re.compile(r"BLANK|SCATTER|UNDER ?VOTES?|OVER ?VOTES?|VOID|^OTHER$|^WRITE-?IN", re.I)
SUFFIXES = {"JR", "JR.", "SR", "SR.", "II", "III", "IV"}
NAME_FIXES = {"Dewine": "DeWine", "Demint": "DeMint", "Deconcini": "DeConcini", "Mackay": "MacKay", "Larocco": "LaRocco",
              "Macgovern": "MacGovern", "Jd": "JD", "Deb.": "de B.", "(bud)": "(Bud)"}
# Names as the candidates were known, where the source gives a full legal name or an inline nickname.
KNOWN_AS = {
    "Adam Paul Laxalt": "Adam Laxalt", "Alan Kooi Simpson": "Alan K. Simpson", "Alexander Alexi Giannoulias": "Alexi Giannoulias",
    "Anthony Toby Moffett": "Toby Moffett", "Daniel John Bongino": "Dan Bongino", "David Lyle Boren": "David Boren",
    "Donald Eugene Shasten": "Donald Shasten", "Edythe C. Edie Harrison": "Edie Harrison", "Elizabeth Ann Warren": "Elizabeth Warren",
    "Ernest Fritz Hollings": "Ernest Hollings", "Garabed Chuck Haytaian": "Chuck Haytaian", "Harrison Jack Schmitt": "Harrison Schmitt",
    "Herschel Junior Walker": "Herschel Walker", "Hubert H. Skip Humphrey III": "Hubert H. Humphrey III",
    "James D. Jim Oberweis": "Jim Oberweis", "James H. Jim Webb, Jr.": "Jim Webb", "James S. Jim Gilmore III": "Jim Gilmore",
    "Jill Lynette Long": "Jill Long", "John Randolph Ingram": "John Ingram", "John William Warner": "John Warner",
    "Joseph A. Joe Sonneman": "Joe Sonneman", "Kevin De Leon": "Kevin de León", "Louis Woody Jenkins": "Woody Jenkins",
    "Mark Steven Kirk": "Mark Kirk", "Mary Louise Foust": "Mary Foust", "Mary Mj Hegar": "MJ Hegar",
    "Michael Mike Thurmond": "Mike Thurmond", "Nella Louise Domenici": "Nella Domenici", "Oliver L. Ollie North": "Oliver North",
    "Paul David Wellstone": "Paul Wellstone", "Richard Dick Mountjoy": "Dick Mountjoy", "Richard J. Rick Noriega": "Rick Noriega",
    "Rikin Rik Mehta": "Rik Mehta", "Robert Gerald Lorge": "Robert Lorge", "Susan Margaret Collins": "Susan Collins",
    "Will E. Bill Crozier": "Bill Crozier", "John K. Fetterman": "John Fetterman", "Mehmet C. Oz": "Mehmet Oz",
    "John R. Thune": "John Thune", "Thomas R. Carper": "Tom Carper", "Martin T. Heinrich": "Martin Heinrich",
    "Christopher S. Murphy": "Chris Murphy", "William L. Bill Armstrong": "Bill Armstrong",
}
PARTY_NAMES = {"D": "Democratic", "R": "Republican", "I": "Independent", "O": "Other"}


@dataclass
class Candidate:
    name: str
    party: str          # D, R, I (independent) or O (other party)
    votes: int
    writein: bool = False


@dataclass
class Race:
    year: int
    po: str
    special: bool
    candidates: list[Candidate] = field(default_factory=list)  # final round, most votes first
    total: int = 0
    runoff: bool = False
    shares: bool = True     # False where the source's vote counts cannot be trusted (Louisiana)
    note: str = ""
    when: str = ""          # month of an election not held in November, e.g. "January"
    given: dict[str, float] = field(default_factory=dict)  # shares from a published source, by candidate name

    @property
    def winner(self) -> Candidate:
        return self.candidates[0]

    @property
    def runner_up(self) -> Candidate | None:
        return self.candidates[1] if len(self.candidates) > 1 else None

    @property
    def unopposed(self) -> bool:
        if self.given or not self.shares:
            return self.runner_up is None
        return self.runner_up is None or self.winner.votes <= 1

    def pct(self, c: Candidate) -> float | None:
        if self.given:
            return self.given.get(c.name)
        return 100 * c.votes / self.total if self.shares and self.total and not self.unopposed else None

    @property
    def margin(self) -> float | None:
        if self.pct(self.winner) is None or not self.runner_up:
            return None
        return self.pct(self.winner) - self.pct(self.runner_up)


def display_name(raw: str, surname_first: bool = False) -> str:
    """'"BILL" CASSIDY' -> "Bill Cassidy"; "MURKOWSKI, LISA" -> "Lisa Murkowski"; "WYCHE FOWLER, JR." stays in order."""
    s = re.sub(r"\\", "", raw).replace('"', "").strip()
    if surname_first and ", " not in s and " " in s:
        head, tail = s.split(" ", 1)
        s = f"{head}, {tail}"
    s = re.sub(r"^DR\.? ", "", s)
    if ", " in s:
        head, tail = s.split(", ", 1)
        if tail.upper().strip() not in SUFFIXES:
            s = f"{tail} {head}"
    nick = re.search(r"\((\w+)\)", s)
    if nick:                     # "JAMES B. (JIM) HUNT JR." -> "Jim Hunt Jr."
        s = nick.group(1) + " " + s[nick.end():].strip()
    words = []
    for w in s.split():
        if re.fullmatch(r"[A-Za-z]", w):
            w += "."
        w = "-".join("'".join(p.capitalize() for p in part.split("'")) for part in w.split("-"))
        if w.startswith("Mc") and len(w) > 2:
            w = "Mc" + w[2:].capitalize()
        w = {"Jr": "Jr.", "Sr": "Sr.", "Ii": "II", "Iii": "III", "Iv": "IV"}.get(w, w)
        words.append(NAME_FIXES.get(w.rstrip(","), w))
    out = " ".join(words).replace(" ,", ",")
    return KNOWN_AS.get(out, out)


def _party(rows: pd.DataFrame, year: int, po: str, raw: str) -> str:
    if (year, po, raw) in PARTY_FIX:
        return PARTY_FIX[(year, po, raw)]
    simple = set(rows["party_simplified"].dropna())
    detailed = {str(p).upper() for p in rows["party_detailed"].dropna()}
    if "DEMOCRAT" in simple or detailed & {"DEMOCRAT", "DEMOCRATIC"}:
        return "D"
    if "REPUBLICAN" in simple or "REPUBLICAN" in detailed:
        return "R"
    if any("INDEPENDENT" in p or "LIEBERMAN" in p for p in detailed):
        return "I"
    return "O"


def load(path=SENATE) -> dict[str, list[Race]]:
    """Races by state postal code, oldest first."""
    df = pd.read_csv(path)
    df["stage"] = df["stage"].str.lower()
    df = df.dropna(subset=["candidate"])
    df["cycle"] = df["year"].where(df["year"] % 2 == 0, df["year"] - 1)
    out: dict[str, list[Race]] = {}
    for (cycle, po, special), g in df.groupby(["cycle", "state_po", "special"], sort=True):
        stages = set(g["stage"])
        runoff_stage = stages & {"runoff", "gen runoff"}
        if runoff_stage:
            final = g[g["stage"].isin(runoff_stage)]
        elif "pre" in stages:          # Georgia 1992 and 2008: "pre" is November, "gen" the runoff
            final = g[g["stage"] == "gen"]
        else:
            final = g
        race = Race(year=int(cycle), po=po, special=bool(special), runoff=bool(runoff_stage or "pre" in stages),
                    shares=po != "LA", note=NOTES.get((int(cycle), po, bool(special)), ""))
        if (final["year"] > cycle).any():          # Georgia's January 2021 runoffs
            race.when = f"January {int(final['year'].max())}"
        race.total = TOTAL_FIX.get((int(cycle), po), int(final["totalvotes"].max()))
        real = final[~final["candidate"].str.contains(NOT_CANDIDATES)]
        for raw, rows in real.groupby("candidate"):
            votes = VOTE_FIX.get((int(cycle), po, raw), int(rows["candidatevotes"].sum()))
            race.candidates.append(Candidate(name=display_name(raw, (int(cycle), po) in SURNAME_FIRST),
                                             party=_party(rows, int(cycle), po, raw),
                                             votes=votes, writein=bool(rows["writein"].all())))
        race.candidates.sort(key=lambda c: -c.votes)
        out.setdefault(po, []).append(race)
    return out


def last_win(races: list[Race], party: str) -> Race | None:
    return next((r for r in reversed(races) if r.winner.party == party), None)


def label(c: Candidate) -> str:
    return PARTY_NAMES[c.party]


# Contests the source leaves out because they were not held on a November election day of an even year,
# with the certified shares reported in each election's Wikipedia article (checked 2026-12-04).
# (year, state, month, winner, party, winner %, runner-up, party, runner-up %, source)
EXTRA = [
    (1983, "WA", "November", "Daniel J. Evans", "R", 55.41, "Mike Lowry", "D", 44.59,
     "https://en.wikipedia.org/wiki/1983_United_States_Senate_special_election_in_Washington"),
    (1991, "PA", "November", "Harris Wofford", "D", 55.01, "Dick Thornburgh", "R", 44.99,
     "https://en.wikipedia.org/wiki/1991_United_States_Senate_special_election_in_Pennsylvania"),
    (1992, "ND", "December", "Kent Conrad", "D", 63.22, "Jack Dalrymple", "R", 33.8,
     "https://en.wikipedia.org/wiki/1992_United_States_Senate_special_election_in_North_Dakota"),
    (1993, "TX", "June", "Kay Bailey Hutchison", "R", 67.34, "Bob Krueger", "D", 32.66,
     "https://en.wikipedia.org/wiki/1993_United_States_Senate_special_election_in_Texas"),
    (1996, "OR", "January", "Ron Wyden", "D", 47.78, "Gordon Smith", "R", 46.26,
     "https://en.wikipedia.org/wiki/1996_United_States_Senate_special_election_in_Oregon"),
    (2010, "MA", "January", "Scott Brown", "R", 51.86, "Martha Coakley", "D", 47.1,
     "https://en.wikipedia.org/wiki/2010_United_States_Senate_special_election_in_Massachusetts"),
    (2013, "MA", "June", "Ed Markey", "D", 54.8, "Gabriel Gomez", "R", 44.6,
     "https://en.wikipedia.org/wiki/2013_United_States_Senate_special_election_in_Massachusetts"),
    (2013, "NJ", "October", "Cory Booker", "D", 54.92, "Steve Lonegan", "R", 44.02,
     "https://en.wikipedia.org/wiki/2013_United_States_Senate_special_election_in_New_Jersey"),
    (2017, "AL", "December", "Doug Jones", "D", 49.97, "Roy Moore", "R", 48.34,
     "https://en.wikipedia.org/wiki/2017_United_States_Senate_special_election_in_Alabama"),
]


# November 3, 2026: winners as called by the AP and the networks, each confirmed by two news sources
# (checked 2026-12-04). Most states had not yet published certified totals, so these rows show no shares.
# (state, special, winner, party, runner-up, party)
CALLED_YEAR = 2026
CALLED = [
    ("AL", False, "Barry Moore", "R", "Everett Wess", "D"),
    ("AK", False, "Mary Peltola", "D", "Dan Sullivan", "R"),
    ("AR", False, "Tom Cotton", "R", "Hallie Shoffner", "D"),
    ("CO", False, "John Hickenlooper", "D", "Mark Baisley", "R"),
    ("DE", False, "Chris Coons", "D", "Mike Katz", "R"),
    ("FL", True, "Ashley Moody", "R", "Angie Nixon", "D"),
    ("GA", False, "Jon Ossoff", "D", "Mike Collins", "R"),
    ("ID", False, "Jim Risch", "R", "Todd Achilles", "I"),
    ("IL", False, "Juliana Stratton", "D", "Don Tracy", "R"),
    ("IA", False, "Josh Turek", "D", "Ashley Hinson", "R"),
    ("KS", False, "Adam Hamilton", "D", "Roger Marshall", "R"),
    ("KY", False, "Andy Barr", "R", "Charles Booker", "D"),
    ("LA", False, "Julia Letlow", "R", "Jamie Davis", "D"),
    ("ME", False, "Troy Jackson", "D", "Susan Collins", "R"),
    ("MA", False, "Ed Markey", "D", "John Deaton", "R"),
    ("MI", False, "Abdul El-Sayed", "D", "Mike Rogers", "R"),
    ("MN", False, "Peggy Flanagan", "D", "Michele Tafoya", "R"),
    ("MS", False, "Scott Colom", "D", "Cindy Hyde-Smith", "R"),
    ("MT", False, "Kurt Alme", "R", "Seth Bodnar", "I"),
    ("NE", False, "Pete Ricketts", "R", "Dan Osborn", "I"),
    ("NH", False, "Chris Pappas", "D", "John E. Sununu", "R"),
    ("NJ", False, "Cory Booker", "D", "Justin Murphy", "R"),
    ("NM", False, "Ben Ray Luján", "D", "Larry Marker", "R"),
    ("NC", False, "Roy Cooper", "D", "Michael Whatley", "R"),
    ("OH", True, "Sherrod Brown", "D", "Jon Husted", "R"),
    ("OK", False, "Kevin Hern", "R", "N'Kiyla Jasmine Thomas", "D"),
    ("OR", False, "Jeff Merkley", "D", "David Brock Smith", "R"),
    ("RI", False, "Jack Reed", "D", "Raymond McKay", "R"),
    ("SC", False, "Annie Andrews", "D", "Darline Graham", "R"),
    ("SD", False, "Mike Rounds", "R", "Brian Bengs", "I"),
    ("TN", False, "Bill Hagerty", "R", "Marquita Bradshaw", "D"),
    ("TX", False, "James Talarico", "D", "Ken Paxton", "R"),
    ("VA", False, "Mark Warner", "D", "Bert Mizusawa", "R"),
    ("WV", False, "Shelley Moore Capito", "R", "Rachel Fetty Anderson", "D"),
    ("WY", False, "Harriet Hageman", "R", "Jim Byrd", "D"),
]
CALLED_NOTE = "Called by news organizations; certified vote shares will be added."


def _extra_races() -> list[Race]:
    out = []
    for year, po, month, w, wp, wpct, r, rp, rpct, _src in EXTRA:
        cands = [Candidate(w, wp, 0)] + ([Candidate(r, rp, 0)] if r else [])
        given = {w: wpct, **({r: rpct} if r and rpct is not None else {})} if wpct is not None else {}
        out.append(Race(year=year, po=po, special=True, candidates=cands, when=month, given=given,
                        shares=wpct is not None, note=EXTRA_NOTES.get((year, po), "")))
    # Connecticut 2022 is missing from the source; votes from the FEC's "Federal Elections 2022", party lines added together
    out.append(Race(year=2022, po="CT", special=False, total=1259887,
                    candidates=[Candidate("Richard Blumenthal", "D", 723864), Candidate("Leora Levy", "R", 535943)]))
    for po, special, w, wp, r, rp in CALLED:
        out.append(Race(year=CALLED_YEAR, po=po, special=special, candidates=[Candidate(w, wp, 0), Candidate(r, rp, 0)],
                        shares=False, note=CALLED_NOTE))
    return out


def all_races(path=SENATE) -> dict[str, list[Race]]:
    """load() plus the contests the source leaves out, each state's races in date order."""
    races = load(path)
    for r in _extra_races():
        races.setdefault(r.po, []).append(r)
    month = {m: i for i, m in enumerate(("", "January", "February", "March", "April", "May", "June", "July",
                                          "August", "September", "October", "November", "December"))}
    for rs in races.values():
        # an off-cycle contest sorts by its month; a November contest sorts at 11
        rs.sort(key=lambda r: (r.year, month.get(r.when, 13) if r.when else 11, r.special))
    return races


def describe(r: Race) -> str:
    """'2017 special election (December)' / '2020 special election' / '2008 runoff' / '2024'."""
    out = str(r.year)
    if r.special:
        out += " special election"
    if r.runoff:
        out += " runoff"
    if r.when:
        out += f" ({r.when})"
    return out


def questions(name: str, races: list[Race]) -> list[tuple[str, str]]:
    """When did <state> last elect a Democratic / Republican senator? Answered from the races shown."""
    first = races[0].year if races else 1976
    plural = {"D": "Democrats", "R": "Republicans"}
    out = []
    for party, other in (("D", "R"), ("R", "D")):
        q = f"When did {name} last elect a {PARTY_NAMES[party]} senator?"
        last = last_win(races, party)
        if not last:
            a = f"Not since at least {first}, where our records begin."
            if all(r.winner.party == other for r in races):
                a += f" {plural[other]} have won all {len(races)} of its Senate elections since then."
            out.append((q, a))
            continue
        kind = "a special election" if last.special else "a runoff" if last.runoff else "the election"
        when = f"{last.when} {last.year}" if last.when else str(last.year)
        a = f"In {when}, when {last.winner.name} won {kind}."
        if last.note == CALLED_NOTE:
            a = a[:-1] + " (as called by news organizations; the result is not yet certified everywhere)."
        later = races[races.index(last) + 1:]
        if len(later) >= 2 and all(r.winner.party == other for r in later):
            n = "both" if len(later) == 2 else f"all {len(later)}"
            a += f" {plural[other]} have won {n} of its Senate elections since."
        out.append((q, a))
    return out
