import json
import subprocess
from unittest.mock import patch

import pytest

from src.solver import Solver


def response(data):
    return subprocess.CompletedProcess([], 0, stdout=json.dumps(data))


def linked(nodes):
    return response({"data": {"repository": {"issue": {
        "closedByPullRequestsReferences": {"nodes": nodes}
    }}}})


def check():
    return Solver.__new__(Solver)._check_existing_prs("org", "repo", 42)


def test_linked_pr_without_issue_number_in_title():
    with patch("src.solver.subprocess.run", return_value=linked([{"url": "linked"}])) as run:
        assert check() == "linked"
        run.assert_called_once()
        assert "includeClosedPrs: false" in " ".join(run.call_args.args[0])


@pytest.mark.parametrize(("title", "expected"), [
    ("Fix crash (#42)", "match"),
    ("Resolve #420", None),
    ("Resolve Org/Repo#42", "match"),
    ("Resolve other/project#42", None),
    ("Unrelated", None),
])
def test_unlinked_title_references(title, expected):
    prs = response([{"title": title, "url": "match"}])

    def respond(args, **kwargs):
        return linked([]) if args[1] == "api" else prs

    with patch("src.solver.subprocess.run", side_effect=respond):
        assert check() == expected


def test_title_fallback_when_link_lookup_times_out():
    prs = response([{"title": "Fix #42", "url": "match"}])
    with patch("src.solver.subprocess.run", side_effect=[subprocess.TimeoutExpired("gh", 15), prs]):
        assert check() == "match"
