from __future__ import annotations

def frame(canvas, title: str, code: str, scale: str, material: str = '') -> None:
    canvas.rectangle(8, 8, 281, 194, 'THIN')
    canvas.rectangle(180, 8, 109, 28, 'THIN')
    for y in (16, 24):
        canvas.line((180, y), (289, y), 'THIN')
    for x in (214, 250):
        canvas.line((x, 8), (x, 36), 'THIN')
    canvas.text('Назва', (182, 29.2), 2.4)
    canvas.text(title, (216, 29.2), 2.6)
    canvas.text('Позначення', (182, 20.7), 2.4)
    canvas.text(code, (216, 20.7), 2.6)
    canvas.text('Масштаб', (182, 12.2), 2.4)
    canvas.text(scale, (216, 12.2), 2.6)
    canvas.text('Матеріал', (252, 20.7), 2.4)
    canvas.text(material or '-', (252, 12.2), 2.6)

def caption(canvas, text: str) -> None:
    canvas.text(text, (148.5, 193), 4.0, 'TEXT', 0, 'center')
