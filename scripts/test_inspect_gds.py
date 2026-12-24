"""Run using klayout_app.exe -b -r test_inspect_gds.py. No fixture installation."""
import importlib.util
import json
from pathlib import Path
import tempfile

import pya

spec = importlib.util.spec_from_file_location('gds_inspector', Path(__file__).with_name('inspect_gds.py'))
inspector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inspector)


def close(actual, expected):
    assert abs(actual - expected) < 1e-12, (actual, expected)


def rejected(action, exception):
    try:
        action()
    except exception:
        return
    raise AssertionError('Expected ' + exception.__name__)


with tempfile.TemporaryDirectory(prefix='gds-skill-test-') as directory:
    folder = Path(directory)
    layout = pya.Layout()
    layout.dbu = .002
    top = layout.create_cell('DEVICE')
    child = layout.create_cell('ELEMENT')
    donut = pya.Region(pya.Box(0, 0, 100, 80)) - pya.Region(pya.Box(20, 20, 40, 40))
    top.shapes(layout.layer(61, 4)).insert(donut)
    top.shapes(layout.layer(61, 7)).insert(pya.Box(0, 0, 10, 10))
    child.shapes(layout.layer(8, 0)).insert(pya.Box(0, 0, 10, 20))
    child.shapes(layout.layer(9, 0)).insert(pya.Text('marker', pya.Trans(5, 6)))
    child.shapes(layout.layer(11, 0)).insert(pya.Path([pya.Point(0, 0), pya.Point(10, 0)], 4))
    top.insert(pya.CellInstArray(child.cell_index(), pya.Trans(1, True, 200, 200),
                                pya.Vector(50, 0), pya.Vector(0, 70), 2, 2))
    source = folder / 'single.gds'
    layout.write(str(source))
    before = inspector.digest(source)
    result = inspector.export(source, folder / 'single.json')
    assert result['status'] == 'ready' and result['selected_cell'] == 'DEVICE'
    close(result['dbu_um'], .002)
    assert result['layers']['61/4']['hole_count'] == 1
    close(result['layers']['61/4']['area_um2'], .0304)
    assert result['layers']['61/7']['polygon_count'] == 1
    close(result['layers']['61/7']['area_um2'], .0004)
    array = result['layers']['8/0']
    assert array['polygon_count'] == 4 and array['source_shape_count'] == 4
    close(array['area_um2'], .0032)
    for actual, expected in zip(array['bbox_um'], [.4, .4, .54, .56]):
        close(actual, expected)
    texts = result['layers']['9/0']
    assert texts['polygon_count'] == 0 and len(texts['texts']) == 4
    assert any(all(abs(a - b) < 1e-12 for a, b in zip(t['position_um'], [.412, .410])) for t in texts['texts'])
    assert all(t['source_cell'] == 'ELEMENT' for t in texts['texts'])
    close(result['layers']['11/0']['area_um2'], .00064)
    assert not result['material_or_process_inferred'] and inspector.digest(source) == before
    rejected(lambda: inspector.export(source, folder / 'single.json'), FileExistsError)
    rejected(lambda: inspector.export(source, source), FileExistsError)
    rejected(lambda: inspector.inspect(source, 'ABSENT'), ValueError)

    layout.create_cell('SECOND_TOP').shapes(layout.layer(61, 4)).insert(pya.Box(0, 0, 2, 3))
    multiple = folder / 'multiple.gds'
    layout.write(str(multiple))
    candidates = inspector.export(multiple, folder / 'candidates.json')
    assert candidates['status'] == 'needs_cell_selection' and candidates['selected_cell'] is None
    assert candidates['top_cell_candidates'] == ['DEVICE', 'SECOND_TOP'] and candidates['layers'] == {}
    selected = inspector.export(multiple, folder / 'selected.json', 'DEVICE')
    assert selected['selected_cell'] == 'DEVICE' and selected['layers'] == result['layers']
    subcell = inspector.inspect(multiple, 'ELEMENT')
    assert subcell['selected_cell'] == 'ELEMENT' and subcell['layers']['8/0']['polygon_count'] == 1
    print(json.dumps({'checks_passed': 13, 'checks_failed': 0,
                      'checks': ['single-top selection', 'dbu scaling', 'hole preserved', 'datatype separation',
                                 'array rotation mirror transform', 'text metadata only', 'path area',
                                 'no source mutation or material inference', 'existing output refusal',
                                 'source overwrite refusal', 'unknown cell refusal', 'ambiguous top candidates',
                                 'explicit top and subcell selection']}))
