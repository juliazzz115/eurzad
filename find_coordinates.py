#!/usr/bin/env python3
"""
Скрипт для определения координат полей в PDF
Создает тестовый PDF с сеткой координат
"""

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PyPDF2 import PdfReader, PdfWriter
import io

def create_coordinate_grid():
    """Создает PDF с сеткой координат для определения позиций"""
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=A4)

    width, height = A4

    # Рисуем сетку каждые 50 пикселей
    can.setFont('Helvetica', 8)
    can.setStrokeColorRGB(0.8, 0.8, 0.8)

    # Вертикальные линии
    for x in range(0, int(width), 50):
        can.line(x, 0, x, height)
        can.drawString(x + 2, height - 10, str(x))

    # Горизонтальные линии
    for y in range(0, int(height), 50):
        can.line(0, y, width, y)
        can.drawString(5, y + 2, str(int(height - y)))

    # Добавляем тестовые метки для основных полей
    can.setFont('Helvetica', 10)
    can.setFillColorRGB(1, 0, 0)

    # Пробные позиции для полей
    test_positions = [
        (150, height - 310, "NIP тест"),
        (70, height - 350, "Nazwa тест"),
        (70, height - 390, "Ulica тест"),
        (280, height - 390, "Nr domu тест"),
        (420, height - 390, "Nr lokalu тест"),
        (100, height - 425, "Kod тест"),
        (220, height - 425, "Miasto тест"),
        (420, height - 425, "Tel тест"),
        (150, height - 525, "PESEL тест"),
        (100, height - 560, "Nazwisko тест"),
        (320, height - 560, "Imie тест"),
    ]

    for x, y, label in test_positions:
        can.drawString(x, y, label)

    can.save()
    packet.seek(0)
    return packet

def overlay_grid_on_template():
    """Накладывает сетку на шаблон PDF"""
    # Читаем оригинальный шаблон
    template = PdfReader('template.pdf')
    output = PdfWriter()

    # Создаем сетку
    grid_packet = create_coordinate_grid()
    grid_pdf = PdfReader(grid_packet)

    # Накладываем сетку на первую страницу
    page = template.pages[0]
    page.merge_page(grid_pdf.pages[0])
    output.add_page(page)

    # Сохраняем
    with open('template_with_grid.pdf', 'wb') as f:
        output.write(f)

    print("✅ Создан файл: template_with_grid.pdf")
    print("📋 Откройте этот файл и посмотрите, где находятся поля")
    print("📏 Сетка показывает координаты каждые 50 пикселей")
    print("\nКрасные метки показывают текущие позиции полей")

if __name__ == '__main__':
    overlay_grid_on_template()
