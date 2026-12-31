#!/usr/bin/env python3
"""Post the nightly Tomorrow's Map as a Substack Note.

Reads the JSON sidecar written by tools/gamma_tomorrow.mjs, uploads the PNG to
Substack, and publishes a note with the chart attached.

  python3 tools/post_gamma_note.py /tmp/gamma/spy_tomorrow_2026-09-26.json [--dry-run] [--force]

The note is deliberately machine-generated: levels and the if/else, nothing
written in Michael's voice. The chart is the post; the words are a caption.

Guards, because this runs unattended:
  - refuses a book that was measured mid-session (sessionClosed false)
  - refuses a sidecar older than 20 hours
  - one note per calendar day, tracked in data/gamma_maps/.note_state.json

Changelog: any entry in data/gamma_maps/CHANGELOG.json with "posted": null is
appended to the next note under "What changed", then stamped with the date it
went out, so each change is announced exactly once. Whenever the levels, the
grading or the reported record change, add an entry there (cosmetic chart fixes
stay out): one or two plain sentences a reader who
has never seen the code would follow, saying what changed and why. Entries over
MAX_CHANGE_CHARS or using relative days are held back and printed as HELD.

Auth: SUBSTACK_SID in secrets.env, same cookie the rest of the pipeline uses.
"""
import argparse
import base64
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

REPO = Path(__file__).resolve().parent.parent
STATE = REPO / "data/gamma_maps/.note_state.json"
CHANGELOG = REPO / "data/gamma_maps/CHANGELOG.json"
# Was a fixed UTC-4, which is EDT only: every winter the once-a-day guard would
# roll over at 8pm ET instead of midnight.
ET = ZoneInfo("America/New_York")
# The longest entries were engineering write-ups (1476 chars, half the note); the
# ones that read right on 10/08 ran 155 to 224.
MAX_CHANGE_CHARS = 280
# Rebuilt nightly by gamma_tomorrow.mjs from the ledger.
RECORD_URL = "https://mphinance.github.io/mphinance/gamma-record/"
# The nightly job writes "yesterday" about a session that closed that same day.
RELATIVE_DAY = re.compile(r"\b(tonight|yesterday|last night)\b", re.I)
# A byLevel row is only worth quoting to a reader once it has roughly as many
# tries as the flip had when the split was first noticed (SKILL.md: ceiling 2/2
# and shelf 0/1 are too small to read). Below this the row is noise.
MIN_LEVEL_ROW = 10


def secrets():
    out = {}
    for line in (REPO / "secrets.env").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k] = v.strip().strip('"')
    return out


def session():
    s = requests.Session()
    sec = secrets()
    s.cookies.set("substack.sid", sec.get("SUBSTACK_SID", ""), domain=".substack.com")
    s.headers.update({"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    return s, sec.get("SUBSTACK_PUB_URL", "mphinance.substack.com")


def change_problem(c):
    if len(c["text"]) > MAX_CHANGE_CHARS:
        return f"{len(c['text'])} chars, cap is {MAX_CHANGE_CHARS}"
    m = RELATIVE_DAY.search(c["text"])
    return f'says "{m.group()}", use the date' if m else None


def pending_changes():
    """Unposted entries fit to publish. The rest stay unposted until rewritten."""
    if not CHANGELOG.exists():
        return []
    ready = []
    for c in json.loads(CHANGELOG.read_text()):
        if c.get("posted"):
            continue
        problem = change_problem(c)
        if problem:
            print(f"changelog HELD, rewrite it ({problem}): {c['text'][:70]}")
        else:
            ready.append(c)
    return ready


def _day(iso):
    """2026-09-23 -> Sep 23."""
    dt = datetime.strptime(iso, "%Y-%m-%d")
    return f"{dt:%b} {dt.day}"


def last_call_line(d):
    """How the previous map actually did, in plain words.

    The chart has carried a LAST CALL row for weeks but the note never did, so a
    reader on Substack saw tomorrow's claim and never the last one being scored.
    Dated rather than "last night": on a Sunday run the graded session is Friday.
    Grades are on the close, which is why a wick through a level is reported here
    as a hold and not a miss.
    """
    lc = d.get("lastCall") or {}
    if not lc.get("day") or not lc.get("summary"):
        return None
    total = lc.get("total") or 0
    if total:
        head = (
            f"The last map, graded on the {_day(lc['day'])} close: {lc.get('hits', 0)} of "
            f"{total} level{'' if total == 1 else 's'} price actually reached closed on "
            f"the right side."
        )
    elif lc.get("untested"):
        # A level price never approached is not a hit or a miss, and scoring it
        # either way is how a quiet session flatters a map.
        head = (
            f"The last map, graded on the {_day(lc['day'])} close: price came nowhere "
            f"near the levels it named, so there was nothing to score."
        )
    else:
        # The other way to score nothing, and it is not the same thing at all:
        # every level the map named was one it reports but never scores. A put
        # wall is a crowd rather than a floor, an accelerant is a level price
        # speeds through, and the pin is only graded on a day price goes nowhere.
        # Saying "came nowhere near" here would be false -- on 2026-11-04 price
        # ran straight through the 755 the map named and closed 11.82 above it.
        head = (
            f"The last map, graded on the {_day(lc['day'])} close: every level it "
            f"named was one the map reports but does not score, so there was nothing "
            f"to score. That is not price missing the map, it is the map naming "
            f"nothing it was willing to be graded on."
        )
    detail = "; ".join(p.strip() for p in lc["summary"].split("·") if p.strip())
    if not detail:
        return head
    return f"{head} {detail[0].upper()}{detail[1:]}."


def scoreable_history(hard, hist):
    """How nights that went in this thin have ended up, as one trailing sentence.

    Shared by both captions so the prospective count cannot drift between them
    (same discipline as the 11-12/11-24/11-25 marker counts, which were hoisted
    for the same reason). Reported only: nothing is graded differently, and the
    sentence can only ever make the map read as a narrower claim.
    """
    hist = hist or {}
    thin, rest, none = hist.get("thin") or {}, hist.get("rest") or {}, hist.get("none") or {}
    if len(hard) <= 1 and thin.get("sessions") and thin.get("blank"):
        out = (
            f" Of the {thin['sessions']} sessions that went in this thin, "
            f"{thin['blank']} ended up scoring nothing at all."
        )
        # A night that commits NOTHING is thinner than the bucket above, which
        # lumps it in with nights that committed exactly one level and so quotes
        # the friendlier number. Print the exact bucket too, with its own count,
        # once it is past noise.
        if not hard and none.get("sessions", 0) >= 5:
            out += (
                f" {none['sessions']} of those went in naming nothing at all, "
                f"as this one does, and {none['blank']} of them scored nothing."
            )
        return out
    if len(hard) > 1 and rest.get("sessions"):
        return (
            f" {rest['sessions']} sessions have gone in with two or more, and "
            f"{rest['blank']} of those still scored nothing."
        )
    return ""


def compose(d, changes=()):
    """The caption. Short, factual, no voice."""
    sym = d["symbol"]
    # "Next session" is not always the next day. On a holiday eve the map covers
    # a session two or more days out, and it is worth naming when that is true,
    # along with an early close: the roads are scaled to a full day's range.
    nxt = d.get("nextSession")
    when = ""
    if nxt and not d.get("nextSessionIsTomorrow", True):
        dt = datetime.strptime(nxt, "%Y-%m-%d")
        when = f" ({dt:%A} {_day(nxt)}, the market is closed before it)"
    elif nxt and d.get("nextSessionShort"):
        when = f" ({_day(nxt)})"
    short = ""
    if d.get("nextSessionShort"):
        short = (
            " That session closes early at 13:00 ET, so it has about half the hours "
            "the typical-day yardstick below is measured over."
        )
    lines = [f"{sym} next session{when}, from the book as it settled.{short}"]

    # An accuracy number is a claim, and a claim needs a sample. Until the ledger
    # has enough graded sessions this says how many days are on the clock and
    # nothing about how well it has done.
    rec = d.get("record") or {}
    # Always say how long the map has run and when the record restarted. Counting
    # only from the restart ("1 session graded") made a two-week-old map look new.
    history = ""
    if rec.get("firstMap") and rec.get("restartedOn"):
        old = (rec.get("inSample") or {}).get("sessions", 0)
        history = (
            f"This map has posted nightly since {_day(rec['firstMap'])}. The grading rules "
            f"were fixed on {_day(rec['restartedOn'])}, so the record restarted then"
            + (f" ({old} earlier sessions are kept as history, not counted)" if old else "")
            + ". "
        )
    if rec.get("publishable"):
        # Never a rate without its baseline: the same number of plain $5 round
        # numbers, scored the same way on the same days. On SPY the gamma brakes
        # are often round strikes, so the gap between the two IS the claim.
        lines.append(
            history
            + f"Since the restart: {rec['hits']}/{rec['total']} tested levels closed on the "
            f"right side across {rec['sessions']} sessions. Plain $5 round numbers, "
            f"same days, same rule: {rec.get('nullHits', 0)}/{rec.get('nullTotal', 0)}."
        )
        # A rate quoted "across N sessions" reads as N sessions of evidence. It
        # is not: a session where every level was out of reach, or was a kind the
        # map reports but never scores, contributes nothing to the fraction while
        # still being counted in the session total. Six of the first 22 live
        # sessions were blank that way, so the denominator a reader infers is 22
        # and the real one is 16. Say it next to the rate rather than letting the
        # session count do work it cannot do.
        blank = rec.get("blank") or 0
        if blank:
            covered = rec["sessions"] - blank
            # "Named nothing" was true of only 2 of the first 6. A level price
            # never reached is a level the map was willing to be graded on.
            why = []
            if rec.get("blankNothing"):
                why.append(f"on {rec['blankNothing']} the map named no level it scores")
            if rec.get("blankOutOfReach"):
                why.append(f"on {rec['blankOutOfReach']} it named levels price never reached")
            # And whether the missing sessions are random. They are not: the
            # blanks pile onto one road, which means the rate is an average over
            # the days the map had something to say, not over all days. Printed
            # only when one road holds most of them, so a scattered split does
            # not get written up as a pattern.
            # 2026-12-15: with no denominator the road count cannot be read.
            # "16 of the blanks walked DOWN" is damning if there were 26 DOWN
            # sessions and meaningless if there were 45. Quote the share of that
            # road's sessions and the share of every other road beside it, so
            # the sentence says what it has always been trying to say: the rate
            # under-samples one kind of day, not blank days in general.
            lean = ""
            by = rec.get("blankByBranch") or {}
            tot_by = rec.get("sessionsByBranch") or {}
            if by:
                road, n = max(by.items(), key=lambda kv: kv[1])
                road_tot = tot_by.get(road)
                if n > blank / 2 and road != "unknown" and road_tot:
                    other_tot = rec["sessions"] - road_tot
                    other_blank = blank - n
                    lean = (
                        f" {n} of the {road_tot} sessions that walked the {road} road scored "
                        f"nothing, against {other_blank} of the other {other_tot}, so the rate "
                        f"is built mostly on days that did not go that way."
                    )
            lines.append(
                f"{blank} of those {rec['sessions']} sessions scored nothing: {', '.join(why)}. "
                f"So that rate covers {covered} sessions, not {rec['sessions']}." + lean
            )
        # One rate over every level type reads as one thing being 47% right. It is
        # six different things averaged, and they do not behave alike: through
        # 2026-11-09 the ceiling is 2/2 and the gamma flip is 4/12, and the flip is
        # 12 of the 30 tries, so it drags the headline more than any other level
        # while a reader has no way to see it. Print the whole table, sorted by
        # tries, and name the level carrying the most misses. Never phrase it as
        # "the map is X% once you drop the flip": the split was read off the record
        # after the fact, so it is a thing to watch, not a result, and the note says
        # so in the same breath.
        by_level = rec.get("byLevel") or {}
        rows = sorted(
            ((k, v) for k, v in by_level.items() if v.get("total")),
            key=lambda kv: (-kv[1]["total"], kv[0]),
        )
        misses = rec["total"] - rec["hits"]
        flip_in_table = False
        if len(rows) > 1 and misses:
            parts = ", ".join(f"{k} {v['hits']}/{v['total']}" for k, v in rows)
            flip_in_table = any(k == "flip" for k, _ in rows)
            name, worst = max(rows, key=lambda kv: kv[1]["total"] - kv[1]["hits"])
            worst_misses = worst["total"] - worst["hits"]
            lines.append(
                f"That rate averages level types that do not behave alike. By type: "
                f"{parts}. The {name} alone is {worst_misses} of the {misses} misses. "
                f"This split was read off the record after the fact, so it is something "
                f"to watch, not a finding."
            )

        # The map already acts on the flip's record: once it has more misses than
        # hits it stops leading the IF row, and it also steps aside when it sits on
        # top of spot and says nothing. A reader could see the flip's 4/13 in the
        # table but had no way to tell the map had changed what it points at first,
        # which made the split look like a problem nobody was acting on. Say the
        # demotion out loud, and say that it changes what is quoted, not what is
        # scored: the flip is still drawn and still graded either way.
        flip_row = by_level.get("flip") or {}
        if d.get("flipLeadOK") is False and flip_row.get("total"):
            if d.get("flipOnPrice"):
                why_flip = (
                    f"The flip sits on top of the price tonight, so the IF row leads "
                    f"with another level instead"
                )
            elif flip_in_table:
                # The by-type table two paragraphs up already prints the flip's
                # fraction, and the "worst carrier" sentence leans on it again, so
                # restating it here made the same number appear three times in
                # three consecutive paragraphs. Refer back instead of repeating.
                why_flip = (
                    "Because of that record, the IF row above does not lead with the flip"
                )
            else:
                why_flip = (
                    f"Because the flip is behind at {flip_row['hits']}/{flip_row['total']}, "
                    f"the IF row above does not lead with it"
                )
            lines.append(
                f"{why_flip}. It is still drawn on the chart and still graded the same "
                f"way; what changes is which number the map quotes first."
            )

        # Two fractions side by side read as a gap, and a gap reads as an edge. The
        # level-by-level odds this used to print assumed 29 independent tests, and
        # levels on the same day share one market move. Count sessions instead.
        paired = rec.get("paired") or {}
        if paired.get("both"):
            decided = paired["mapBetter"] + paired["roundBetter"]
            lines.append(
                f"Levels on the same day share one market move, so the fair count is by "
                f"session. Both sides scored on {paired['both']} sessions: the map did better "
                f"on {paired['mapBetter']}, round numbers on {paired['roundBetter']}, and "
                f"{paired['tied']} tied."
            )
            if paired.get("inNoise"):
                lines.append(
                    f"That is {decided} session{'' if decided == 1 else 's'} of evidence, not an "
                    f"edge, so treat the two as the same until the sample grows."
                )
            else:
                odds = max(1, round(paired["p"] * 100))
                lines.append(
                    f"Chance alone produces a split at least that lopsided about {odds} times in 100."
                )
            lines.append("Every session, both grades:")
            lines.append(RECORD_URL)
    elif rec.get("sessions"):
        need = rec.get("minSessions", 10)
        lines.append(
            history
            + f"{rec['sessions']} of {need} sessions graded under the current rules. "
            f"No hit rate until there are {need}."
        )

    # The last session's grade goes before tomorrow's roads: the record is the
    # reason to read the forecast, so it should not be buried under it.
    graded = last_call_line(d)
    if graded:
        lines.append(graded)

    for b in d["branches"]:
        lines.append(f"{b['kind']} {b['cond']} -> {b['rule']}")

    # The three roads are exhaustive but not comparable: when an IF trigger sits
    # a rounding error from the close, that road has already fired at the bell.
    # Saying so beats letting the reader assume the ELSE is the default branch.
    if d.get("triggerNote"):
        lines.append(f"Read the roads with this: {d['triggerNote']}")

    # Both IF rows routinely quote a short-gamma strike: a trapdoor or put wall
    # below, an accelerant above. SKILL.md is explicit that those are crowds and
    # accelerants, not floors and ceilings, so the map reports them and the
    # grader never scores them. The IF row prints them in the same voice as a
    # shelf, so without this the numbers read as claims the record cannot test.
    # Through 11-27 both fired on most nights and printed as two consecutive
    # near-identical paragraphs (flagged 11-24, 11-25, 11-27); when both fire
    # they are now one sentence naming both roads. Reported only, nothing is
    # graded differently, and this can only make the map read as a weaker claim.
    trig = d.get("triggers") or {}
    rec = d.get("record") or {}
    dn = trig.get("downScored") is False and bool(trig.get("downKind"))
    up = trig.get("upScored") is False and trig.get("upKind") == "accelerant"

    dm = rec.get("downMarker") or {}
    um = rec.get("upMarker") or {}
    dn_often = (
        f"the down road has quoted one on {dm['marker']} of {dm['known']} sessions"
        if dm.get("known") and dm.get("marker")
        else ""
    )
    up_often = (
        f"the up road on {um['marker']} of {um['known']}"
        if um.get("known") and um.get("marker")
        else ""
    )
    # Each road's own count has been in the note since 11-12 and 11-24. The
    # sharper number, asked for on 11-25, is how often BOTH roads quoted an
    # unscoreable level on the same session: on those nights every level a
    # reader is handed is one the record never tests. Printed alongside the
    # per-road counts so the caveat cannot read as narrower than it is.
    bm = rec.get("bothMarker") or {}
    both_often = (
        f" On {bm['marker']} of those {bm['known']} sessions it was true of both roads "
        f"at once, so on those days nothing the roads named was a level the record tests."
        if bm.get("known") and bm.get("marker")
        else ""
    )

    if dn and up:
        both = (
            f"One caveat on both roads: {trig['down']} is a {trig['downKind']} and "
            f"{trig['up']} is an accelerant, both short-gamma strikes. Dealers sell into "
            f"the one below and have to buy into strength at the one above, so the map "
            f"draws each as a marker of where price moves faster and the record scores "
            f"neither a floor nor a ceiling."
        )
        if dn_often and up_often:
            both += f" On the record {dn_often}, and {up_often}."
        elif dn_often:
            both += f" On the record {dn_often}."
        elif up_often:
            both += f" On the record {up_often} sessions."
        lines.append(both + both_often)
    elif dn:
        how_often = (
            f" That has been the case on {dm['marker']} of the {dm['known']} "
            f"sessions where the kind is on record."
            if dn_often
            else ""
        )
        lines.append(
            f"One caveat on the down road: {trig['down']} is a {trig['downKind']}, a "
            f"short-gamma strike. Dealers sell into it rather than defend it, so the map "
            f"draws it as a marker and the record never scores it as a floor."
            + how_often
            + both_often
        )
    elif up:
        how_often_up = (
            f" The up road has quoted a level the record never scores on "
            f"{um['marker']} of {um['known']} sessions."
            if up_often
            else ""
        )
        lines.append(
            f"One caveat on the up road: {trig['up']} is an accelerant, a short-gamma "
            f"strike. Dealers have to buy into strength there, so the map draws it as a "
            f"marker of where a move speeds up and the record never scores it as a ceiling."
            + how_often_up
            + both_often
        )

    # How much of tomorrow's map the record will be able to score, said before
    # the session instead of reported as a blank after it. The note has counted
    # blank sessions since 11-08, but only in hindsight; the number of levels a
    # map commits to the record is known the night it is drawn. Reported only:
    # nothing is graded differently, and this can only ever make the map read as
    # a narrower claim.
    sc = d.get("scoreable") or {}
    hard, soft = sc.get("hard") or [], sc.get("soft") or []
    if sc:
        named = ", ".join(f"{h['lvl']} {h['kind']}" for h in hard)
        if len(hard) == 1:
            head = f"Of the levels above, only one is a claim the record can score: the {named}."
        elif hard:
            head = f"Of the levels above, {len(hard)} are claims the record can score: the {named}."
        else:
            head = (
                "None of the levels above is a claim the record can score: they are all "
                "short-gamma markers the map reports and never grades."
            )
        if soft:
            head += f" The {soft[0]['lvl']} pin is added to that only if the day grades RANGE."
        head += scoreable_history(hard, sc.get("history"))
        lines.append(head)

    lines.append(
        f"Flip {d['flip']:.2f}. Pin {d['pin']}. "
        f"A typical day from here is about {d['expected']:.2f} points."
    )
    if (d.get("expiringShare") or 0) >= 0.005:
        # Runs at 21:00 ET, so "expires tonight" is already past tense, and on a
        # Sunday run nothing expired that night at all.
        lines.append(
            f"Levels exclude the {d['expiringShare'] * 100:.0f}% of gamma that does not "
            f"survive into the next session."
        )
    if changes:
        # One paragraph per item: the note body is paragraphs split on blank
        # lines, and a bare newline inside a paragraph does not render.
        lines.append("What changed in the map:")
        lines.extend(f"- {c['text']}" for c in changes)
    lines.append("Where dealers are long gamma they brake, where they are short they chase. Not advice.")
    return "\n\n".join(lines)


def _cap(s):
    """Capitalise each sentence start; the chart rows are lower-case fragments."""
    return re.sub(r"(^|\. )([a-z])", lambda m: m.group(1) + m.group(2).upper(), s.strip())


def _join_levels(hard):
    names = [f"{h['lvl']} {h['kind']}" for h in hard]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def last_call_short(d):
    """The previous map's grade in one sentence. Misses stay plain and specific."""
    lc = d.get("lastCall") or {}
    if not lc.get("day") or not lc.get("summary"):
        return None
    head = f"Last map ({_day(lc['day'])} close): "
    total = lc.get("total") or 0
    if total:
        detail = "; ".join(p.strip() for p in lc["summary"].split("\u00b7") if p.strip())
        tail = f" {detail[0].upper()}{detail[1:]}." if detail else ""
        return (
            f"{head}{lc.get('hits', 0)} of {total} level{'' if total == 1 else 's'} price "
            f"reached closed on the right side.{tail}"
        )
    if lc.get("untested"):
        return head + "price never reached the levels it named, so there was nothing to score."
    return head + "every level it named was a marker the map never grades, so there was nothing to score."


def compose_short(d, changes=()):
    """The short note: the session, the three roads, then one honest line on the record.

    Everything the long caption explains at length (history, by-type table, flip
    demotion, marker caveats) lives on the record page behind RECORD_URL. The
    long caption is still available with --style long. The scoreable-history
    count moved out of that list on 2026-12-06 and now ships here too, on the
    "Graded tonight" paragraph, via `scoreable_history`.
    """
    sym = d["symbol"]
    nxt = d.get("nextSession")
    day = ""
    if nxt:
        dt = datetime.strptime(nxt, "%Y-%m-%d")
        day = f" for {dt:%A} {_day(nxt)}"
    early = ", early close at 1:00 PM ET" if d.get("nextSessionShort") else ""
    lines = [
        f"{sym} map{day}{early}. Spot {d['spot']:.2f}, a typical day is about "
        f"{d['expected']:.1f} points."
    ]

    for b in d["branches"]:
        lead = "Else" if str(b["kind"]).upper() == "ELSE" else "If"
        lines.append(f"{lead} {b['cond']}: {_cap(b['rule'])}")

    trig = d.get("triggers") or {}
    if d.get("triggerNote"):
        # RULE (2026-12-30): print the chart's own sentence, always. This used to
        # branch on "both gaps are known", which is true on nearly every map, and
        # then assert "Both triggers sit close to spot" and "the middle branch is
        # the narrow one" off a test it never ran. On the 12-31 map it printed
        # that with the up trigger 7.39 away against a typical day of 6.9 (more
        # than a full session) and a quiet band 8.00 wide: two false claims, both
        # contradicted by the numbers in the same sentence. `triggerNote` names
        # only the trigger(s) that passed NEAR_TRIGGER and only calls the band
        # narrow when it measured it, so the note and the chart can no longer
        # disagree. Wording only.
        lines.append(_cap(d["triggerNote"]))

    sc = d.get("scoreable") or {}
    hard, soft = sc.get("hard") or [], sc.get("soft") or []
    if sc:
        # How often BOTH roads at once have quoted a level the grade never tests
        # (candidate logged 11-25). Each road's own count has been in the long
        # note since 11-12 and 11-24; the short note never carried either, and
        # the sharper number is the session where every level a reader is handed
        # is outside what the grade tests. Reported only.
        bm = (d.get("record") or {}).get("bothMarker") or {}
        both_marker = ""
        if bm.get("known") and bm.get("marker"):
            both_marker = (
                f" On {bm['marker']} of {bm['known']} graded sessions that was true "
                f"of both roads at once."
            )
        if hard:
            g = f"Graded tonight: {_join_levels(hard)}."
            if soft:
                g += f" The {soft[0]['lvl']} pin counts only if the day grades RANGE."
            if trig.get("downScored") is False or trig.get("upScored") is False:
                g += " The other levels above are markers the map reports and never grades."
                g += both_marker
        else:
            # "No level above" was written to mean "above in this note" and on a
            # gamma map a reader reads it as "above spot", which is a different
            # and wrong claim. Say which levels are meant.
            #
            # The both-roads count was only ever on the `hard` path, so the one
            # night it is certainly true (no gradeable level at all means both
            # roads are quoting markers by construction) published the claim
            # with no scale beside it. Same class of omission as the soft-pin
            # gap fixed 12-16: a sentence stated on the common branch and left
            # off the empty one. Reported only; nothing is graded differently.
            g = "No level on either road is one the record can grade, they are all markers."
            g += both_marker
        # How nights this thin have ended up, asked before the session instead
        # of reported as a blank after it. The long caption has carried it since
        # 11-17 but the long caption is not the published path (12-03 finding),
        # so a reader has only ever been told the count in hindsight. It belongs
        # on this paragraph rather than its own: the paragraph is already about
        # what tomorrow's grade can rest on, and this is the same idea.
        g += scoreable_history(hard, sc.get("history"))
        # The soft pin was only ever disclosed on the `hard` path, so a night
        # with no hard level and a pin (2026-12-17 is one) published a flat "the
        # record can grade nothing" while the ledger still scores the pin if the
        # day grades RANGE. Name it on this path too, after the history count so
        # "went in naming nothing at all, as this one does" still reads straight.
        if not hard and soft:
            g += (
                f" The {soft[0]['lvl']} pin is the one level that can still be graded, "
                f"and only if the day grades RANGE."
            )
        lines.append(g)

        # That list names the flip, often first, on a night when the tool has
        # already demoted it out of the IF row for its record (flipLeadOK). The
        # long caption explains the demotion; the short one named the level and
        # gave the reader none of the reason, so the weakest level on the board
        # read exactly like the strongest. Say it once, only when the flip is
        # actually being graded on the next session, and only when the row has
        # enough tries to be worth quoting. No superlative: the gate is "behind
        # in its own record", which is checkable, not "worst of tonight's set",
        # which depends on rows too small to rank.
        rec_now = d.get("record") or {}
        flip_row = (rec_now.get("byLevel") or {}).get("flip") or {}
        if (
            any(l.get("kind") == "flip" for l in hard)
            and rec_now.get("publishable")
            and flip_row.get("total", 0) >= MIN_LEVEL_ROW
            and flip_row["hits"] * 2 < flip_row["total"]
            and d.get("flipLeadOK") is False
            and not d.get("flipOnPrice")
        ):
            flip_misses = flip_row["total"] - flip_row["hits"]
            all_misses = (rec_now.get("total") or 0) - (rec_now.get("hits") or 0)
            share = f", {flip_misses} of the {all_misses} misses so far," if all_misses else ""
            # "one of them" pointed at the Graded-tonight list two sentences
            # back, and on a one-level night (2026-12-07 map: the flip alone)
            # there was no "them" for it to point at. Name the list instead of
            # pronouning it, and say so when the flip IS the whole list, which
            # is the night the caveat matters most. Wording only; the numbers,
            # the gates and the grade are untouched.
            whole = (
                "the only name on that list"
                if len(hard) == 1
                else "one of the names on that list"
            )
            lines.append(
                f"The flip is {whole} and it is behind in the record at "
                f"{flip_row['hits']} of {flip_row['total']}{share} which is why the IF row "
                f"above does not lead with it. That split was read off the record after the "
                f"fact, so it is a thing to watch, not a finding."
            )

    graded = last_call_short(d)
    if graded:
        lines.append(graded)

    rec = d.get("record") or {}
    if rec.get("publishable"):
        since = f"Since {_day(rec['restartedOn'])}" if rec.get("restartedOn") else "Since the restart"
        rl = (
            f"{since}: {rec['hits']} of {rec['total']} graded levels closed on the right side. "
            f"Plain $5 round numbers, same days, same rule: {rec.get('nullHits', 0)} of "
            f"{rec.get('nullTotal', 0)}."
        )
        blank = rec.get("blank") or 0
        if blank:
            rl += (
                f" {blank} of {rec['sessions']} sessions scored nothing, so the rate covers "
                f"{rec['sessions'] - blank}."
            )
            # The blanks are not scattered across the three roads: through
            # 2026-12-03, 11 of the 15 walked DOWN. That makes the published
            # rate an average over the days the map had a level it was willing
            # to be graded on, not over all days, and it is the one blank-
            # session fact a reader cannot reconstruct from the bare count.
            # It has been in the long caption since 11-08 and the published
            # note has never carried it. Printed only when one road holds more
            # than half, so a scattered split is not written up as a pattern.
            # Reported only; nothing is graded differently.
            # Carries the denominator since 2026-12-15. "16 of those walked the
            # DOWN road" left a reader no way to judge the count: it needs the
            # number of DOWN sessions beside it, and the other roads' blank rate
            # to compare against, or it is a number with no scale.
            by = rec.get("blankByBranch") or {}
            tot_by = rec.get("sessionsByBranch") or {}
            if by:
                road, n = max(by.items(), key=lambda kv: kv[1])
                road_tot = tot_by.get(road)
                if n > blank / 2 and road != "unknown" and road_tot:
                    other_tot = rec["sessions"] - road_tot
                    other_blank = blank - n
                    rl += (
                        f" {n} of the {road_tot} sessions that walked the {road} road scored "
                        f"nothing, against {other_blank} of the other {other_tot}, so the rate "
                        f"is built mostly on days that did not go that way."
                    )
        paired = rec.get("paired") or {}
        if paired.get("both"):
            rl += (
                f" Session by session the map did better on {paired['mapBetter']}, round "
                f"numbers on {paired['roundBetter']}, and {paired['tied']} tied."
            )
            if paired.get("inNoise"):
                rl += " That is not an edge yet."
            else:
                odds = max(1, round(paired["p"] * 100))
                rl += f" Chance alone splits that lopsided about {odds} times in 100."
        lines.append(rl)
        lines.append("Every session, both grades:")
        lines.append(RECORD_URL)
    elif rec.get("sessions"):
        need = rec.get("minSessions", 10)
        lines.append(
            f"{rec['sessions']} of {need} sessions graded under the current rules. "
            f"No hit rate until there are {need}."
        )

    if changes:
        lines.append("What changed in the map:")
        lines.extend(f"- {c['text']}" for c in changes)
    lines.append("Where dealers are long gamma they brake, where they are short they chase. Not advice.")
    return "\n\n".join(lines)


def text_node(para):
    """A paragraph that is only a URL goes out as a link; a Note will not autolink it."""
    node = {"type": "text", "text": para}
    if para.startswith("https://") and " " not in para:
        node["marks"] = [{"type": "link", "attrs": {
            "href": para, "target": "_blank", "rel": "noopener noreferrer nofollow", "class": None}}]
    return node


def body_json(text):
    return {
        "type": "doc",
        "attrs": {"schemaVersion": "v1"},
        "content": [
            {"type": "paragraph", "content": [text_node(para)]}
            for para in text.split("\n\n")
        ],
    }


def upload_png(s, path):
    b64 = "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()
    r = s.post("https://substack.com/api/v1/image", json={"image": b64}, timeout=90)
    r.raise_for_status()
    return r.json()["url"]


def attach_image(s, pub, url):
    r = s.post(f"https://{pub}/api/v1/comment/attachment/",
               json={"url": url, "type": "image"}, timeout=60)
    r.raise_for_status()
    return r.json()["id"]


def publish(s, pub, text, attachment_ids):
    payload = {
        "bodyJson": body_json(text),
        "tabId": "for-you",
        "surface": "feed",
        "replyMinimumRole": "everyone",
    }
    if attachment_ids:
        payload["attachmentIds"] = attachment_ids
    r = s.post(f"https://{pub}/api/v1/comment/feed/", json=payload, timeout=60)
    r.raise_for_status()
    return r.json()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sidecar")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="ignore the once-a-day guard")
    ap.add_argument("--no-discord", action="store_true", help="accepted and ignored: the Discord share was removed")
    ap.add_argument("--style", choices=("short", "long"), default="short",
                    help="caption style; long is the old 20-paragraph audit caption")
    a = ap.parse_args()

    d = json.loads(Path(a.sidecar).read_text())

    if not d.get("sessionClosed") and not a.force:
        sys.exit("refusing: this book was measured mid-session, so it is not a map of tomorrow")

    age = datetime.now(timezone.utc) - datetime.fromisoformat(d["asOf"].replace("Z", "+00:00"))
    if age > timedelta(hours=20) and not a.force:
        sys.exit(f"refusing: sidecar is {age.total_seconds() / 3600:.1f}h old, regenerate it first")

    today = datetime.now(ET).strftime("%Y-%m-%d")
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    if state.get("lastPosted") == today and not a.force:
        sys.exit(f"already posted a note today ({today}); use --force to override")

    changes = pending_changes()
    text = (compose if a.style == "long" else compose_short)(d, changes)
    print("─" * 70)
    print(text)
    print("─" * 70)
    print(f"chart: {d['png']}")

    if a.dry_run:
        print("\n[dry run] nothing posted (Substack and Discord skipped)")
        return

    s, pub = session()
    img = upload_png(s, d["png"])
    print(f"uploaded: {img}")
    att = attach_image(s, pub, img)
    print(f"attachment: {att}")
    res = publish(s, pub, text, [att])
    nid = res.get("id") or (res.get("comment") or {}).get("id")
    print(f"posted note {nid}")

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"lastPosted": today, "noteId": nid}, indent=2) + "\n")

    if changes:
        log = json.loads(CHANGELOG.read_text())
        announced = {c["text"] for c in changes}
        for c in log:
            if not c.get("posted") and c["text"] in announced:
                c["posted"] = today
                c["noteId"] = nid
        CHANGELOG.write_text(json.dumps(log, indent=2) + "\n")
        print(f"changelog: announced {len(changes)} change(s)")


if __name__ == "__main__":
    main()
