import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_dashboard import build_dashboard_data
from build_dashboard import build_html


def test_dashboard_data_has_required_sections():
    data = build_dashboard_data()
    assert set(data) == {
        "channel_summary",
        "customer_channels",
        "cohorts",
        "bootstrap",
    }
    assert data["channel_summary"]
    assert data["customer_channels"]
    assert data["cohorts"]
    assert data["bootstrap"]


def test_dashboard_is_standalone_html():
    data = build_dashboard_data()
    html = build_html(data)
    assert "<!doctype html>" in html.lower()
    assert "Marketing ROI &amp; Customer Retention" in html
    assert "const data =" in html
    assert "heatStops" in html
    assert "function heatColor" in html
