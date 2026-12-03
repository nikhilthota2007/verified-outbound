"""SYNTHETIC labels, for testing the scorer's arithmetic only. Not real results."""
from collections import Counter

from evals.accuracy.score_labels import score, wilson


def row(conf, stale, chosen, nppes, cms, ok, nppes_ok=""):
    return {"stratum": f"{conf}|{'stale' if stale else 'fresh'}", "phone_confidence": conf,
            "is_stale": "true" if stale else "false", "chosen_phone": chosen, "nppes_phone": nppes,
            "cms_phones": cms, "label_phone_reaches_practice": ok, "label_nppes_phone_reaches_practice": nppes_ok}


ROWS = [
    row("High", False, "+1A", "+1A", "+1A", "Y"),
    row("High", False, "+1B", "+1B", "+1B", "Y"),
    row("Medium", True, "+1C", "+1C", "+1C", "N"),          # stale, NPPES wrong -> TP for stale flag
    row("Low", True, "+1D", "+1X", "+1D", "Y", "N"),         # stale, NPPES wrong (explicit) -> TP; CMS disagrees -> TP
    row("Low", False, "+1E", "+1Y", "+1E", "N", "Y"),        # not stale, NPPES right -> TN; CMS disagrees -> FP
    row("Low", False, "+1F", "+1F", "", "U"),                # unknown -> excluded
    row("Medium", False, "+1G", "+1G", "", ""),              # unlabeled -> excluded
]


def test_calibration_and_detectors():
    r = score(ROWS, Counter({"High|fresh": 45, "Medium|stale": 77, "Low|stale": 263, "Low|fresh": 64}))
    assert r["labeled"] == 5
    assert r["calibration"]["High"]["rate"] == 1.0
    assert r["calibration"]["Low"]["n"] == 2
    st = r["stale_flag"]
    assert (st["tp"], st["fp"], st["fn"], st["tn"]) == (2, 0, 0, 3)   # TN: rows A, B, E
    cms = r["cms_disagrees_flag"]
    assert (cms["tp"], cms["fp"]) == (1, 1)


def test_no_labels_reports_nothing():
    r = score([row("High", False, "+1A", "+1A", "+1A", "")])
    assert r["labeled"] == 0 and r["calibration"] == {} and r["stale_flag"]["n"] == 0


def test_wilson_bounds():
    lo, hi = wilson(12, 12)
    assert 0.7 < lo < 1.0 and hi == 1.0
