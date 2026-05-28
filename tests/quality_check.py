from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from paramcad.quality import scan_project

required = [
    ROOT/'output/support_bracket_multiview.dxf',
    ROOT/'output/support_bracket_multiview.svg',
    ROOT/'output/slotted_disk_parametric.dxf',
    ROOT/'output/slotted_disk_parametric.svg',
    ROOT/'output/stepped_shaft_parametric.dxf',
    ROOT/'output/stepped_shaft_parametric.svg',
    ROOT/'output/flange_plate_parametric.dxf',
    ROOT/'output/flange_plate_parametric.svg',
]
missing = [str(p.relative_to(ROOT)) for p in required if not p.exists() or p.stat().st_size < 500]
issues = scan_project(ROOT)
if missing or issues:
    if missing:
        print('Missing or too small files:')
        for m in missing: print(' -', m)
    if issues:
        print('Text scan issues:')
        for i in issues: print(' -', i)
    raise SystemExit(1)
print('Перевірка пройдена: структура, вихідні файли і службові маркери в нормі.')
