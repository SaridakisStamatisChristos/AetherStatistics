"""Deny outbound sockets, then exercise the actual SDK, replay and static renderer."""
import socket
import tempfile
from pathlib import Path

from aetherstats.gallery import load_example
from aetherstats.project.bundle import pack, unpack
from aetherstats.render.static import export_figure
from aetherstats.sdk import analyze, build_plot, create_project, replay_project


def denied(*args, **kwargs):
    raise AssertionError('Network access attempted during offline smoke')


def main():
    socket.socket.connect = denied
    socket.create_connection = denied
    with tempfile.TemporaryDirectory(prefix='aether offline Ω ') as temp:
        root = Path(temp)
        project = create_project(root/'project')
        result = analyze(project, load_example(project, 'EX05'))
        assert result.values['estimate'] == -2
        export_figure(build_plot(result), root/'figure.svg')
        pack(project, root/'portable.zip')
        reopened = unpack(root/'portable.zip', root/'clean')
        assert all(r['exact_semantic_match'] for r in replay_project(reopened))
    print('Offline SDK, renderer, bundle and replay: PASS (sockets denied)')


if __name__ == '__main__':
    main()
