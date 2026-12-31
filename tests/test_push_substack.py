"""Paywall and tag handling in tools/push_substack.py. No network."""
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO, os.path.join(REPO, "tools")]
import push_substack as ps  # noqa: E402
from substack_dossier import SubstackClient  # noqa: E402


class Reply:
    def __init__(self, body=None, status=200):
        self.body, self.status_code, self.text = body, status, json.dumps(body)

    def json(self):
        return self.body


class Session:
    """Fake Substack: two tags exist, and tagging a post sticks."""

    def __init__(self, fail_tag=None, forget=False):
        self.calls, self.on_post, self.fail_tag, self.forget = [], [], fail_tag, forget

    def request(self, method, url, **kw):
        path = url.split("/api/v1")[1]
        self.calls.append((method, path, kw.get("json")))
        if path == "/publication/post-tag":
            return Reply([{"id": "u-ai", "name": "AI"}, {"id": "u-inv", "name": "investing"}])
        if method == "POST" and "/tag/" in path:
            tag_id = path.rsplit("/", 1)[1]
            if tag_id == self.fail_tag:
                return Reply({"error": "no"}, 400)
            if not self.forget:
                self.on_post.append(tag_id)
            return Reply(status=204)
        if path.endswith("/tag"):
            return Reply([{"post_tag_id": t} for t in self.on_post])
        return Reply({"id": 7, "draft_section_id": 5})

    def get(self, url, **kw):
        return self.request("GET", url, **kw)

    def post(self, url, **kw):
        return self.request("POST", url, **kw)

    def put(self, url, **kw):
        return self.request("PUT", url, **kw)


def client(session):
    c = SubstackClient()
    c.session, c.pub, c.user_id = session, "x.substack.com", 1
    return c


def build(tmp_path, text):
    f = tmp_path / "post.md"
    f.write_text(text, encoding="utf-8")
    return ps.build_doc(str(f), None, True)[2]


@pytest.mark.parametrize("marker", [
    "<!--paywall-->", "<!-- PAYWALL HERE -->",
    "<!-- PAYWALL BREAK  - Everything below is for paid subscribers -->",
    "<!-- ======  PAYWALL CUT GOES HERE  ====== -->"])
def test_marker_becomes_the_break(tmp_path, marker):
    doc = build(tmp_path, f"# T\n\nfree\n\n{marker}\n\npaid\n")
    assert [n["type"] for n in doc["content"]] == ["paragraph", "paywall", "paragraph"]
    assert doc["content"][1] == {"type": "paywall"}


def test_a_mention_is_not_a_break(tmp_path):
    doc = build(tmp_path, "# T\n\nfree\n\n<!-- paywalled prompt to be inserted -->\n")
    assert not ps.has_paywall(doc)
    assert "PAYWALL: set the break" in json.dumps(doc)  # still visible to a human


def test_two_breaks_refused(tmp_path):
    with pytest.raises(SystemExit, match="second paywall"):
        build(tmp_path, "# T\n\na\n\n<!--paywall-->\n\nb\n\n<!--paywall-->\n\nc\n")


def test_tags_match_any_case_and_never_create():
    s = Session()
    added, problems = client(s).add_tags(7, ["ai", "Investing", "Typo"])
    assert added == ["AI", "investing"]
    assert len(problems) == 1 and "Typo" in problems[0]
    assert ("POST", "/publication/post-tag", None) not in s.calls


def test_tag_failures_are_reported():
    added, problems = client(Session(fail_tag="u-ai")).add_tags(7, ["AI", "investing"])
    assert added == ["investing"] and "400" in problems[0]
    added, problems = client(Session(forget=True)).add_tags(7, ["AI"])
    assert added == [] and "not on the post" in problems[0]


def run_main(monkeypatch, tmp_path, text, *flags):
    s = Session()
    c = client(s)
    monkeypatch.setattr(c, "authenticate", lambda: True)
    monkeypatch.setattr(c, "section_id_by_slug", lambda slug: 5)
    monkeypatch.setattr(ps, "SubstackClient", lambda: c)
    monkeypatch.setitem(sys.modules, "substack_gateway", None)
    f = tmp_path / "post.md"
    f.write_text(text, encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["push", str(f), "--skip-lint", *flags])
    ps.main()
    return s.calls


def test_push_with_paywall_is_paid_only_tagged_and_never_autopublished(monkeypatch, tmp_path, capsys):
    calls = run_main(monkeypatch, tmp_path,
                     "# T\n\nfree\n\n<!--tags: AI-->\n\n<!--paywall-->\n\npaid\n",
                     "--publish", "--section=data")
    create = next(j for m, p, j in calls if (m, p) == ("POST", "/drafts"))
    assert create["audience"] == "only_paid"
    assert ("POST", "/post/7/tag/u-ai", None) in calls
    assert not any(p.endswith("/publish") for _, p, _ in calls)
    assert "TAGGED:   AI" in capsys.readouterr().out


def test_push_without_paywall_is_unchanged(monkeypatch, tmp_path):
    calls = run_main(monkeypatch, tmp_path, "# T\n\nfree\n", "--publish", "--section=data")
    assert next(j for m, p, j in calls if (m, p) == ("POST", "/drafts"))["audience"] == "everyone"
    assert any(p.endswith("/publish") for _, p, _ in calls)
    assert not any("tag" in p for _, p, _ in calls)
