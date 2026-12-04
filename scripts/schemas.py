import sys
import tempfile
from pathlib import Path

from aetherstats.canonical import canonical
from aetherstats.contracts import AnalysisResult, AnalysisSpec, ColumnSchema
from aetherstats.registry import build_registry
from aetherstats.render.spec import PlotSpec


def main():
    output = Path('src/aetherstats/schemas')
    values = {cls.__name__: cls.model_json_schema() for cls in [AnalysisSpec, AnalysisResult, ColumnSchema, PlotSpec]}
    values.update({m.id: m.parameters.model_json_schema() for m in build_registry().methods.values()})
    from aetherstats.api.app import create_app
    with tempfile.TemporaryDirectory() as temp:
        values['OpenAPI']=create_app(temp).openapi()
    check = '--check' in sys.argv
    for name, value in values.items():
        path = output/(name+'.json')
        data = canonical(value)+b'\n'
        if check:
            if not path.is_file() or path.read_bytes() != data:
                raise SystemExit('Schema drift: '+str(path))
        else:
            path.write_bytes(data)


if __name__ == '__main__':
    main()
