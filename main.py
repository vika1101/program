from __future__ import annotations
import argparse, json
from pathlib import Path
from paramcad import create_bracket, create_disk, create_shaft, create_flange

DEFAULT_PARAMS = {
    'bracket': 'examples/bracket.json',
    'disk': 'examples/disk.json',
    'shaft': 'examples/shaft.json',
    'flange': 'examples/flange.json',
}

def read_params(path: str | None, drawing: str) -> dict:
    file = Path(path) if path else Path(DEFAULT_PARAMS[drawing])
    with file.open('r', encoding='utf-8') as f:
        return json.load(f)

def main() -> None:
    parser = argparse.ArgumentParser(description='Parametric DXF generator for AutoCAD-compatible drawings.')
    parser.add_argument('--drawing', choices=['all','bracket','disk','shaft','flange'], default='all')
    parser.add_argument('--params', default=None, help='Path to JSON parameters for a single drawing.')
    parser.add_argument('--out', default='output')
    args = parser.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    created = []
    if args.drawing in {'all','bracket'}:
        created += list(create_bracket(out, read_params(args.params if args.drawing=='bracket' else None, 'bracket')))
    if args.drawing in {'all','disk'}:
        created += list(create_disk(out, read_params(args.params if args.drawing=='disk' else None, 'disk')))
    if args.drawing in {'all','shaft'}:
        created += list(create_shaft(out, read_params(args.params if args.drawing=='shaft' else None, 'shaft')))
    if args.drawing in {'all','flange'}:
        created += list(create_flange(out, read_params(args.params if args.drawing=='flange' else None, 'flange')))
    print('Створено файли:')
    for p in created:
        print(f' - {p}')

if __name__ == '__main__':
    main()
