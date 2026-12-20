from aqip.agents.reporting import build_report

def test_report_blocks_release_on_critical_failure():
    report = build_report([{"status":"failed","priority":"P0"}], [], [])
    assert report["release_recommendation"] == "BLOCK_RELEASE"
    assert report["failed"] == 1

def test_report_requires_review_for_coverage_gaps():
    report = build_report([{"status":"passed","priority":"P1"}], [], ["Missing edge case"])
    assert report["release_recommendation"] == "REVIEW_REQUIRED"
