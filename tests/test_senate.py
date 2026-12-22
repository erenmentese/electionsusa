import pytest

from pipeline import senate


@pytest.fixture(scope="module")
def races():
    return senate.all_races()


def race(races, po, year, special=False):
    return next(r for r in races[po] if r.year == year and r.special == special)


def test_every_state_has_senate_races(races):
    assert len(races) == 50 and "DC" not in races
    for po, rs in races.items():
        assert len(rs) >= 16, po              # two seats, 1976–2024: at least 17 regular contests in all but a few
        assert all(r.candidates for r in rs)


def test_known_results(races):
    pa = race(races, "PA", 2024)
    assert pa.winner.name == "Dave McCormick" and pa.winner.party == "R" and round(pa.margin, 2) == 0.22
    mn = race(races, "MN", 2008)
    assert mn.winner.name.startswith("Al Franken") and mn.winner.party == "D"
    ct = race(races, "CT", 2006)
    assert ct.winner.party == "I" and "Lieberman" in ct.winner.name


def test_source_errors_are_corrected(races):
    wy = race(races, "WY", 1978)                # the source attaches each candidate's votes to the other
    assert wy.winner.name == "Alan K. Simpson" and wy.winner.votes == 82908
    assert race(races, "OR", 2022).winner.name == "Ron Wyden"   # "WYDEN RON" in the source
    for po, winner, share, margin in (("MO", "Eric Schmitt", 55.43, 13.26), ("IA", "Chuck Grassley", 56.01, 12.18),
                                      ("CT", "Richard Blumenthal", 57.45, 14.92)):   # the FEC's 2022 figures
        r = race(races, po, 2022)
        assert r.winner.name == winner and round(r.pct(r.winner), 2) == share and round(r.margin, 2) == margin
    assert race(races, "OH", 2022).winner.name == "JD Vance"
    ak = race(races, "AK", 2010)
    assert ak.winner.name == "Lisa Murkowski" and ak.winner.party == "R" and ak.note


def test_runoffs_use_the_final_round(races):
    ga92 = race(races, "GA", 1992)
    assert ga92.runoff and ga92.winner.name == "Paul Coverdell"
    ga08 = race(races, "GA", 2008)
    assert ga08.runoff and ga08.winner.name == "Saxby Chambliss"
    jan21 = [r for r in races["GA"] if r.year == 2020]
    assert {r.winner.name for r in jan21} == {"Jon Ossoff", "Raphael Warnock"} and all(r.runoff for r in jan21)
    assert all(r.pct(r.winner) is None for r in races["LA"])   # Louisiana: winners only


def test_off_cycle_specials_are_added(races):
    al = race(races, "AL", 2017, special=True)
    assert al.when == "December" and al.winner.name == "Doug Jones" and al.runner_up.name == "Roy Moore"
    assert round(al.margin, 2) == 1.63
    ma = [r for r in races["MA"] if r.year == 2010]
    assert ma[0].winner.name == "Scott Brown" and ma[0].winner.party == "R"
    years = [(r.year, r.when) for r in races["MA"]]
    assert years.index((2013, "June")) < years.index((2014, ""))


def test_last_win_answers(races):
    def answer(po, name, party):
        return dict(senate.questions(name, races[po]))[f"When did {name} last elect a {senate.PARTY_NAMES[party]} senator?"]
    assert answer("AL", "Alabama", "D").startswith("In December 2017, when Doug Jones won a special election.")
    assert answer("MA", "Massachusetts", "R").startswith("In January 2010, when Scott Brown won a special election.")
    assert answer("WY", "Wyoming", "D").startswith("Not since at least 1976")
    assert "Republicans have won all" in answer("WY", "Wyoming", "D")
    assert answer("ME", "Maine", "D").startswith("In 2026, when Troy Jackson won the election (as called")
    assert answer("TX", "Texas", "R").startswith("In 2024, when Ted Cruz won the election.")


def test_2026_rows_are_called_winners_without_shares(races):
    rows = [r for rs in races.values() for r in rs if r.year == 2026]
    assert len(rows) == 35 and sum(r.special for r in rows) == 2      # Ohio and Florida specials
    assert all(r.pct(r.winner) is None and r.note == senate.CALLED_NOTE and not r.unopposed for r in rows)
    me = race(races, "ME", 2024)          # the latest Maine contest before 2026: Angus King, an independent
    assert me.winner.party == "I"


def test_display_names():
    assert senate.display_name("JAMES B. (JIM) HUNT JR.") == "Jim Hunt Jr."
    assert senate.display_name("MURKOWSKI, LISA") == "Lisa Murkowski"
    assert senate.display_name("WYCHE FOWLER, JR.") == "Wyche Fowler, Jr."
    assert senate.display_name("BRIAN L BENGS") == "Brian L. Bengs"
    assert senate.display_name("ELIZABETH ANN WARREN") == "Elizabeth Warren"
    assert senate.display_name("PERKINS JO RAE", surname_first=True) == "Jo Rae Perkins"


def test_state_page_senate_section(site):
    page = (site / "states" / "alabama" / "index.html").read_text()
    assert 'id="senate"' in page and "<h3>When did Alabama last elect a Democratic senator?</h3>" in page
    assert "2017 special election (December)" in page and "Roy Moore (R)" in page
    dc = (site / "states" / "district-of-columbia" / "index.html").read_text()
    assert 'id="senate"' not in dc and "senator" not in dc
