"""Presentation controls cannot mutate scientific series or provenance."""
import pytest

from aetherstats.errors import AetherStatsError
from aetherstats.render.spec import build_plot
from aetherstats.sdk import analyze


@pytest.mark.parametrize("settings", [{"result_id": "forged"}, {"series": []}, {"annotations": []}])
def test_figure_cannot_replace_evidence(settings):
    result = analyze(None, {"method": "distribution.normal"}, publish=False)
    with pytest.raises(AetherStatsError):
        build_plot(result, **settings)


def test_presentation_options_preserve_series():
    result = analyze(None, {"method": "distribution.normal"}, publish=False)
    original = build_plot(result)
    edited = build_plot(result, x_limits=[-1., 1.], show_legend=False,
                        font_size=16., user_annotation="Lab note")
    assert edited.result_id == original.result_id
    assert edited.series == original.series
    assert not edited.show_legend
    assert edited.annotations[-1] == "User annotation: Lab note"


def test_invalid_log_bar_baseline():
    result = analyze(None, {"method": "distribution.binomial"}, publish=False)
    with pytest.raises(ValueError, match="linear y axis"):
        build_plot(result, y_scale="log")
