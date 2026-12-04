import xml.etree.ElementTree as ET

from PIL import Image

from aetherstats.gallery import list_examples, load_example
from aetherstats.render.spec import build_plot
from aetherstats.render.static import export_figure
from aetherstats.sdk import analyze, replay_project


def test_all_gallery_compute_and_render(project, tmp_path):
    examples = list_examples()
    assert len(examples) == 16
    for example in examples:
        result = analyze(project, load_example(project, example['id']))
        plot = build_plot(result, width=640, height=480)
        svg, png = tmp_path/(example['id']+'.svg'), tmp_path/(example['id']+'.png')
        export_figure(plot, svg)
        export_figure(plot, png)
        assert ET.parse(svg).getroot().tag.endswith('svg')
        assert Image.open(png).size == (640, 480)
    assert project.verify()['status'] == 'verified'
    assert all(r['exact_semantic_match'] for r in replay_project(project))
