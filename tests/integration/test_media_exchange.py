
import pytest

from aetherstats.data.tables import load_table
from aetherstats.render.frames import export_animation, frame_plot
from aetherstats.render.plans import animation_plan
from aetherstats.sdk import analyze, exchange_export, exchange_import


def test_neutral_roundtrip(project, table, tmp_path):
    tid = table(['x','label'], [[0,''],[None,'Ω'],[1,None]], ['float64','string'], x={'unit':'m'})
    exchange_export(project, tid, tmp_path/'exchange')
    new = exchange_import(project, tmp_path/'exchange')
    assert new != tid
    original, cols, rows = load_table(project, tid)
    imported, newcols, newrows = load_table(project, new)
    assert cols == newcols and rows == newrows and original['row_ids'] == imported['row_ids']


def test_animation_plans_use_production(project):
    for name in ['AN01','AN02','AN03','AN04','AN05']:
        specs = animation_plan(project, name, duration=.1, fps=24)
        assert len(specs) == 3
        for spec in (specs[0], specs[-1]):
            assert analyze(project, spec).status in {'ok','warning'}


@pytest.mark.media
@pytest.mark.slow
def test_48_frames_and_ffprobe(project, tmp_path):
    r = analyze(project, {'method':'experiment.monte_carlo','parameters':{'repetitions':48}}).to_dict()
    assert frame_plot(r, 10, 48) == frame_plot(r, 10, 48)
    output = tmp_path/'animation.mp4'
    manifest = export_animation(r, output, duration=2., fps=24, width=640, height=480)
    assert manifest['frame_count'] == 48 and manifest['duration'] == 2.
    assert len(list((tmp_path/'animation.frames').glob('frame-*.png'))) == 48
    assert manifest['encoder']['codec'] == 'h264'
    assert frame_plot(r,47,48).series[0].y[-1] == r['values']['checkpoints'][-1]['mean']
