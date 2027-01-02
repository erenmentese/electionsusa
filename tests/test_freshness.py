"""Old polls must read as old: every place an average is stated is dated by its newest poll once that poll ages."""
from datetime import date, timedelta

import pandas as pd
import pytest

from pipeline import average, build, config, dedupe, indexnow, manual_polls, og_cards, run_pipeline
from pipeline.average import RaceAverage
from pipeline.schema import POLL_COLUMNS, validate_polls

APPROVAL = config.RACE_BY_ID["approval-trump-2"]
LAST = date(2026, 11, 21)


def approval_poll(end, approve=37, disapprove=60, pollster="Gallup", source="wikipedia", pop="A", n=1000, sponsor=""):
    row = dict(poll_id=f"{pollster}{end}{source}", race_id=APPROVAL.id, pollster=pollster, sponsor=sponsor, start_date=str(end), end_date=str(end),
               sample_size=n, population=pop, source_url="https://e.org/", source_type=source, notes="", fetched_at="2026-12-01T00:00:00Z")
    return [row | dict(candidate="Approve", pct=approve), row | dict(candidate="Disapprove", pct=disapprove)]


def frame(*polls):
    return validate_polls(pd.DataFrame([r for p in polls for r in p]))


def test_an_average_on_old_polls_is_dated_by_the_last_poll():
    ra = RaceAverage(APPROVAL.id, date(2026, 12, 22), {"Approve": 37.0, "Disapprove": 60.4}, n_polls=65, n_polls_total=200,
                     latest_end_date=LAST, margin=-23.4)
    answer = build.answer_sentence(APPROVAL, ra, date(2026, 12, 22))
    assert answer == ("Trump's job approval stood at 37.0% approve and 60.4% disapprove (net −23.4) in the ElectionsUSA "
                      "average of 65 polls completed through November 21, 2026.")
    text = " ".join(q + " " + a for q, a in build.faq_items(APPROVAL, ra, answer, date(2026, 12, 22)))
    assert "today" not in text and "unchanged" not in text and "December 22" not in text
    assert "no poll that ended after November 21, 2026" in text
    card = og_cards.race_card(APPROVAL, ra, {}, date(2026, 12, 22), build.stale_since(ra, date(2026, 12, 22)))
    assert card.kicker == "Polling average · polls through November 21, 2026"
    # a poll from this week keeps the plain wording
    fresh = build.answer_sentence(APPROVAL, ra, LAST + timedelta(days=build.FRESH_DAYS))
    assert "stands at" in fresh and fresh.endswith("as of November 28, 2026.")


def test_expired_approval_average_stays_with_its_date():
    polls = frame(approval_poll(LAST), approval_poll(LAST - timedelta(days=3), pollster="Pew Research Center"))
    late = LAST + timedelta(days=90)
    assert average.compute_race(polls, APPROVAL, None, as_of=late).values == {}
    ra = average.latest_or_last(polls, APPROVAL, None, late)
    assert ra.expired and ra.as_of == LAST and ra.values["Approve"] == 37.0
    assert "completed through November 21, 2026" in build.answer_sentence(APPROVAL, ra, late)
    assert not average.latest_or_last(polls, APPROVAL, None, LAST).expired


def test_stale_approval_page(tmp_path_factory, monkeypatch):
    polls, markets, ratings = build.load_data()
    old = polls[(polls["race_id"] != APPROVAL.id) | (polls["end_date"] <= LAST)]
    monkeypatch.setattr(build, "load_data", lambda: (old, markets, ratings))
    monkeypatch.setattr(config, "DIST_DIR", tmp_path_factory.mktemp("stale") / "dist")
    dist = build.build(date(2027, 2, 1))  # past the day the average would have disappeared
    html = (dist / "approval" / "trump" / "index.html").read_text()
    assert "No newer poll in our data." in html and "the last average we could compute" in html
    assert "completed through November 21, 2026" in html and "February 1, 2027" not in html.split("<main")[-1].split("</article>")[0]
    assert "We haven't recorded a public poll" not in html
    assert "(Nov 21)" in (dist / "states" / "index.html").read_text()  # link lists date the figure too


MANUAL = ("race_id,pollster,sponsor,start_date,end_date,sample_size,population,candidate,pct,source_url,checked,notes\n"
          "approval-trump-2,Quinnipiac University,,2026-12-10,2026-12-14,1054,RV,Approve,{a},https://poll.qu.edu/x,2026-12-22,\n"
          "approval-trump-2,Quinnipiac University,,2026-12-10,2026-12-14,1054,RV,Disapprove,57,https://poll.qu.edu/x,2026-12-22,\n")


def write(tmp_path, text):
    p = tmp_path / "manual_polls.csv"
    p.write_text(text)
    return manual_polls.load(p)


def test_manual_polls_edit_and_delete_take_effect(tmp_path):
    base, empty = frame(approval_poll(LAST)), pd.DataFrame(columns=POLL_COLUMNS)
    merged = run_pipeline.merge_polls(base, empty, write(tmp_path, MANUAL.format(a=36)))
    assert merged["poll_id"].nunique() == 2
    fixed = run_pipeline.merge_polls(merged, empty, write(tmp_path, MANUAL.format(a=37)))
    q = fixed[(fixed["source_type"] == "manual") & (fixed["candidate"] == "Approve")]
    assert list(q["pct"]) == [37.0]
    moved = run_pipeline.merge_polls(fixed, empty, write(tmp_path, MANUAL.format(a=37).replace("2026-12-14", "2026-12-13")))
    assert [str(d) for d in moved.loc[moved["source_type"] == "manual", "end_date"].unique()] == ["2026-12-13"]
    assert set(run_pipeline.merge_polls(moved, empty, manual_polls.load(tmp_path / "none.csv"))["source_type"]) == {"wikipedia"}


def test_manual_poll_wins_over_a_wikipedia_copy(tmp_path):
    manual = write(tmp_path, MANUAL.format(a=37).replace("1054", ""))
    copy = pd.DataFrame(approval_poll(date(2026, 12, 14), 37, 57, "Quinnipiac", pop="RV") )
    copy["start_date"] = "2026-12-10"
    other = copy.assign(pollster="Quinnipiac University Polling Institute", poll_id="other")
    for fresh in (copy, other):
        merged = run_pipeline.merge_polls(pd.DataFrame(columns=POLL_COLUMNS), fresh, manual)
        if fresh is copy:
            assert set(merged["source_type"]) == {"manual"} and merged["poll_id"].nunique() == 1
    assert dedupe.plan(manual) == {}


@pytest.mark.parametrize("old,new", [("https://poll", "http://poll"), ("Approve,37", "Approves,37"), ("2026-12-22", "2026-12-01"),
                                     ("Approve,37", "Approve,370")])
def test_manual_polls_reject_bad_rows(tmp_path, old, new):
    with pytest.raises(ValueError):
        write(tmp_path, MANUAL.format(a=37).replace(old, new))


def test_the_manual_file_loads():
    polls = manual_polls.load()  # raises on a bad row
    assert {why for why, _ in dedupe.plan(polls).values()} <= {"population"}  # several populations are fine, a poll entered twice is not


def test_a_manual_poll_for_two_populations_counts_once(tmp_path):
    voters = MANUAL.format(a=37)
    adults = "".join(voters.splitlines(keepends=True)[1:]).replace(",RV,", ",A,")
    kept = dedupe.collapse(write(tmp_path, voters + adults))
    assert len(average.to_wide(kept, APPROVAL)) == 1
    assert average.compute_race(kept, APPROVAL, build.load_data()[2], as_of=date(2026, 12, 23)).values["Approve"] == 37


@pytest.mark.parametrize("latest,said", [(date(2026, 12, 10), "In polls completed through December 10, 2026, "), (date(2026, 11, 21), "We can't say yet")])
def test_the_month_change_is_given_unless_no_poll_ended_in_the_month(latest, said):
    polls = validate_polls(pd.DataFrame(approval_poll(date(2026, 11, 20), 36) + approval_poll(latest, 38, pollster="Marist"), columns=POLL_COLUMNS))
    ra = average.compute_race(polls, APPROVAL, build.load_data()[2], as_of=date(2026, 12, 23))
    answer = dict(build.faq_items(APPROVAL, ra, "x"))["How has it changed over the last month?"]
    assert answer.startswith(said)


def test_a_matchup_name_does_not_end_a_description():
    text = "Averages for 2028: " + "Vance vs. Newsom: Newsom +6.2; " * 6
    assert not build.clip(text).endswith("vs.")


def test_a_note_names_its_speaker():
    assert build.with_subject("Mark Kelly", "Said on May 1: no.") == "Mark Kelly said on May 1: no."
    assert build.with_subject("Marco Rubio", "Asked about 2028, said no.") == "Asked about 2028, Marco Rubio said no."
    for name, (_, note, _) in config.CANDIDATE_STATUS_2028.items():
        assert name in build.with_subject(name, note)


def test_indexnow_submits_nothing_without_a_real_previous_sitemap(tmp_path, monkeypatch):
    sent = []
    monkeypatch.setattr(indexnow, "submit", lambda urls: sent.append(urls) or 200)
    url = "<url><loc>https://e.org/{}/</loc><lastmod>2026-11-0{}</lastmod></url>"
    new = tmp_path / "new.xml"
    new.write_text("<urlset>" + url.format("a", 1) + url.format("b", 3) + "</urlset>")
    challenge = tmp_path / "challenge.html"
    challenge.write_text("<html>Just a moment...</html>")
    for previous in (tmp_path / "missing.xml", challenge):
        assert indexnow.main(["--sitemap", str(new), "--previous", str(previous)]) == 0
    assert sent == []
    old = tmp_path / "old.xml"
    old.write_text("<urlset>" + url.format("a", 1) + url.format("b", 1) + "</urlset>")
    assert indexnow.main(["--sitemap", str(new), "--previous", str(old)]) == 0
    assert sent == [["https://e.org/b/"]]


def test_pollster_titles_never_double_the_word_polls(site):
    import re
    for page in (site / "pollsters").glob("*/index.html"):
        title = re.search(r"<title>(.*?)</title>", page.read_text()).group(1)
        assert not re.search(r"\bPoll(s|ing)? Polls\b", title), title


def test_senate_2028_seats(site):
    seats = pd.read_csv(config.DATA_DIR / "elections" / "2028-senate.csv").fillna("")
    assert len(seats) == 35 and seats["state_po"].is_unique and (seats["class"] == "3").sum() == 34
    assert dict(seats["party"].value_counts()) == {"R": 19, "D": 16}
    assert (seats["margin"] > 0).all() and (seats["winner_pct"] < 100).all()
    assert seats["result_source"].str.startswith("https://").all()
    said = seats[seats["plan"] != "none"]
    assert said["statement_url"].str.startswith("https://").all()  # a plan is never stated without its source
    page = (site / "2028" / "senate" / "index.html").read_text()
    assert "35 U.S. Senate seats are up" in page and page.count("#senate") >= 35
    assert "/2028/senate/</loc>" in (site / "sitemap.xml").read_text()


def test_debates_page_is_linked_and_says_what_is_not_set(site):
    page = (site / "2028" / "debates" / "index.html").read_text()
    assert "No schedule announced" in page and "June 2027" in page
    for other in ("2028", "2028/calendar"):
        assert 'href="/2028/debates/"' in (site / other / "index.html").read_text()
