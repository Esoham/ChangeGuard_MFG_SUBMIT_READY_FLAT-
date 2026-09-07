from app.baseline import run_simple_baseline


def test_baseline_is_deliberately_basic():
    # C05 is a BOM quantity mismatch. The basic script has no BOM traversal.
    assert run_simple_baseline("EC-1005") == set()
