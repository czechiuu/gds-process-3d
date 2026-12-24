"""Read GDS geometry using KLayout's installed Python, without material inference.

klayout_app.exe -b -r inspect_gds.py -rd input=device.gds -rd output=audit.json
Optional: -rd cell=TOP. Multiple top cells without cell produce candidates only.
Output must not exist. Coordinates are micrometres; dbu_um remains explicit.
"""
import hashlib
import json
import math
from pathlib import Path

import pya


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(input_path, cell_name=None):
    source = Path(input_path).resolve(strict=True)
    if source.suffix.lower() != '.gds':
        raise ValueError('Expected a .gds file')
    source_sha = digest(source)
    layout = pya.Layout()
    layout.read(str(source))
    dbu = layout.dbu
    if not math.isfinite(dbu) or dbu <= 0:
        raise ValueError('Invalid database unit')
    top_names = sorted(c.name for c in layout.top_cells())
    report = {
        'schema_version': 1, 'source_path': str(source),
        'source_sha256': source_sha, 'dbu_um': dbu,
        'coordinate_unit': 'um', 'top_cell_candidates': top_names,
        'selected_cell': None, 'layers': {},
        'geometry_policy': 'Recursive instances and arrays; merge same layer/datatype only; preserve holes; ignore text as geometry',
        'material_or_process_inferred': False,
    }
    if cell_name is None:
        if len(top_names) != 1:
            report['status'] = 'needs_cell_selection'
            return report
        cell_name = top_names[0]
    cell = layout.cell(cell_name)
    if cell is None:
        raise ValueError('Cell not found: ' + cell_name)
    report['selected_cell'] = cell_name

    def box(b):
        return [v * dbu for v in (b.left, b.bottom, b.right, b.top)]

    def polygon(p):
        return {
            'hull_um': [[q.x * dbu, q.y * dbu] for q in p.each_point_hull()],
            'holes_um': [[[q.x * dbu, q.y * dbu] for q in p.each_point_hole(i)] for i in range(p.holes())],
            'bbox_um': box(p.bbox()), 'area_um2': p.area() * dbu ** 2,
        }

    for index in layout.layer_indices():
        info = layout.get_info(index)
        count, texts = 0, []
        iterator = cell.begin_shapes_rec(index)
        while not iterator.at_end():
            shape = iterator.shape()
            if shape.is_text():
                text = shape.text.transformed(iterator.trans())
                texts.append({'text': text.string, 'source_cell': iterator.cell().name,
                              'position_um': [text.trans.disp.x * dbu, text.trans.disp.y * dbu]})
            elif shape.is_box() or shape.is_polygon() or shape.is_path():
                if shape.polygon.area() <= 0:
                    raise ValueError('Zero-area geometry in ' + str(info))
                count += 1
            else:
                raise ValueError('Unsupported shape in ' + str(info))
            iterator.next()
        if not count and not texts:
            continue
        region = pya.Region(cell.begin_shapes_rec(index))
        region.merge()
        polygons = [polygon(p) for p in region.each()]
        polygons.sort(key=lambda p: (p['bbox_um'], p['hull_um'], p['holes_um']))
        report['layers'][f'{info.layer}/{info.datatype}'] = {
            'layer': info.layer, 'datatype': info.datatype,
            'source_shape_count': count, 'polygon_count': len(polygons),
            'hole_count': sum(len(p['holes_um']) for p in polygons),
            'area_um2': region.area() * dbu ** 2,
            'bbox_um': None if region.is_empty() else box(region.bbox()),
            'polygons': polygons, 'texts': texts,
        }
    if digest(source) != source_sha:
        raise RuntimeError('Source changed during inspection')
    report['status'] = 'ready'
    return report


def export(input_path, output_path, cell_name=None):
    source = Path(input_path).resolve(strict=True)
    output = Path(output_path).resolve()
    if output == source or output.exists():
        raise FileExistsError('Refusing to overwrite source or existing output: ' + str(output))
    report = inspect(source, cell_name)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')
    return report


if __name__ == '__main__':
    parameters = globals()
    if 'input' not in parameters or 'output' not in parameters:
        raise ValueError('Required KLayout -rd input=... -rd output=...; optional -rd cell=...')
    result = export(parameters['input'], parameters['output'], parameters.get('cell'))
    print(json.dumps({'status': result['status'], 'selected_cell': result['selected_cell'],
                      'layer_count': len(result['layers'])}, ensure_ascii=False))
