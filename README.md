# Parametric AutoCAD Drawing Generator

Модуль автоматизованої генерації параметричних креслень для AutoCAD. Основна частина реалізована на Python, додатково включено AutoLISP-команди для запуску подібної логіки безпосередньо в AutoCAD.

Проєкт формує не растрові картинки, а редаговані DXF-креслення з технічними контурами, осьовими лініями, виносками, розмірами, штрихуванням, рамкою аркуша і основним написом. Для швидкого перегляду паралельно створюються SVG-файли.

## Що генерується

1. `support_bracket_multiview` - опорний кронштейн у трьох проєкціях з аксонометрією, отвором, ребрами жорсткості, розмірами і штрихуванням.
2. `slotted_disk_parametric` - пазовий диск із центральним отвором, 16 рівномірними пазами, діаметрами, перерізом і параметричним блоком.
3. `stepped_shaft_parametric` - ступінчастий вал із діаметрами, довжинами ділянок, шпонковим пазом, фасками та різьбовою ділянкою.
4. `flange_plate_parametric` - фланцева плита з центральним отвором, отворами на ділильному колі, перерізом і розмірними прив'язками.

## Структура

```text
ParametricAutoCADGenerator_max/
├── main.py
├── requirements.txt
├── run_demo.bat
├── run_demo.sh
├── examples/
│   ├── bracket.json
│   ├── disk.json
│   ├── shaft.json
│   └── flange.json
├── paramcad/
│   ├── canvas.py
│   ├── dimensions.py
│   ├── sheets.py
│   ├── geometry.py
│   ├── drawings.py
│   └── quality.py
├── autocad_lisp/
│   └── parametric_drawings.lsp
├── autocad_scripts/
│   └── run_lisp_demo.scr
├── docs/
│   ├── architecture.md
│   ├── demonstration_plan.md
│   └── report_fragment.md
└── output/
```

## Запуск

Python 3.10 або новіший. Зовнішні бібліотеки не потрібні.

### Windows

```bat
run_demo.bat
```

### macOS / Linux

```bash
chmod +x run_demo.sh
./run_demo.sh
```

### Ручний запуск

```bash
python main.py --drawing all --out output
```

або

```bash
python3 main.py --drawing all --out output
```

## Окремі креслення

```bash
python main.py --drawing bracket --params examples/bracket.json --out output
python main.py --drawing disk --params examples/disk.json --out output
python main.py --drawing shaft --params examples/shaft.json --out output
python main.py --drawing flange --params examples/flange.json --out output
```

## AutoCAD-частина

У папці `autocad_lisp` розміщено файл `parametric_drawings.lsp`. Після завантаження у AutoCAD доступні команди:

```text
PBRACKET
PDISK
PSHAFT
PFLANGE
PALLPARAM
```

Сценарій `autocad_scripts/run_lisp_demo.scr` автоматично завантажує LISP-файл і запускає демонстраційну побудову.

## Результати

Після запуску у папці `output` з'являються файли `.dxf` та `.svg`. DXF відкривається в AutoCAD або сумісній CAD-системі, SVG відкривається у браузері.
