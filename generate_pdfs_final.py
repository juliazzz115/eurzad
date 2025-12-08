#!/usr/bin/env python3
"""
Финальная версия генератора с поддержкой польских символов
Использует reportlab (правильная Unicode поддержка) + PyPDF2 + точные координаты
"""

import csv
import os
import zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PyPDF2 import PdfReader, PdfWriter
import io

# Статические данные
STATIC_DATA = {
    'pesel': '83011322392',
    'nazwisko': 'DZEMYANISHYN',
    'imie': 'ALIAKSANDR'
}

# Координаты полей (от другого AI, точные)
COORDS = {
    # C.1. DANE ORGANIZACJI I ADRES SIEDZIBY
    "nip": (60.00, 260.00),
    "nazwa_pelna": (61.76, 295.61),
    "ulica": (60.00, 325.00),
    "nr_domu": (358.18, 325.98),
    "nr_lokalu": (472.40, 325.98),
    "kod_pocztowy": (60.00, 360.00),
    "miejscowosc": (199.74, 360.97),
    "telefon": (389.21, 360.97),

    # D. DANE UŻYTKOWNIKA
    "pesel": (60.00, 470.00),
    "nazwisko_d": (65.06, 510.83),
    "imie_d": (312.63, 510.83),

    # Чекбоксы
    "cel_przyznanie_checkbox": (95.06, 201.62),
    "dostep_rozszerzony_checkbox": (45.36, 425.81),
}

def setup_fonts():
    """Регистрирует шрифты с поддержкой польских символов"""
    try:
        pdfmetrics.registerFont(TTFont('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
        return 'DejaVu'
    except:
        return 'Helvetica'

def read_csv_companies(csv_path):
    """Читает CSV файл с данными компаний"""
    companies = []
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        first_line = f.readline()
        delimiter = ';' if ';' in first_line else ','
        f.seek(0)
        reader = csv.DictReader(f, delimiter=delimiter)
        for row in reader:
            companies.append(row)
    return companies

def safe_text(text):
    """Безопасно обрабатывает текст"""
    if not text:
        return ''
    return str(text).strip().strip('"')

def create_overlay_pdf(company_data, font_name='DejaVu'):
    """Создает overlay PDF с данными используя reportlab"""
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=A4)

    # Устанавливаем шрифт
    can.setFont(font_name, 9)

    width, height = A4

    # Подготавливаем данные
    data = {
        "nip": safe_text(company_data.get('Identyfikator podatkowy NIP', '')),
        "nazwa_pelna": safe_text(company_data.get('Nazwa pełna', '')),
        "ulica": safe_text(company_data.get('Ulica', '')),
        "nr_domu": safe_text(company_data.get('Nr domu', '')),
        "nr_lokalu": safe_text(company_data.get('Nr lokalu', '')),
        "kod_pocztowy": safe_text(company_data.get('Kod pocztowy', '')),
        "miejscowosc": safe_text(company_data.get('Miejscowość', '')),
        "telefon": safe_text(company_data.get('Telefon', '')),
        "pesel": STATIC_DATA['pesel'],
        "nazwisko_d": STATIC_DATA['nazwisko'],
        "imie_d": STATIC_DATA['imie'],
    }

    # Вставляем текстовые поля
    # Координаты от PyMuPDF нужно конвертировать для reportlab (y от низа страницы)
    for field, value in data.items():
        if value and field in COORDS:
            x, y_from_top = COORDS[field]
            # Конвертируем координату y (в PyMuPDF y отсчитывается сверху, в reportlab снизу)
            y_from_bottom = height - y_from_top
            can.drawString(x, y_from_bottom, value)

    # Вставляем крестики в чекбоксы
    can.setFont(font_name, 12)

    # B.1 Przyznanie dostępu
    x, y_from_top = COORDS["cel_przyznanie_checkbox"]
    can.drawString(x, height - y_from_top, "X")

    # C.2 Rozszerzony
    x, y_from_top = COORDS["dostep_rozszerzony_checkbox"]
    can.drawString(x, height - y_from_top, "X")

    can.save()
    packet.seek(0)
    return packet

def fill_pdf(template_path, company_data, output_path, font_name='DejaVu'):
    """Заполняет PDF шаблон данными компании"""
    try:
        # Читаем шаблон
        template_pdf = PdfReader(template_path)
        output_pdf = PdfWriter()

        # Создаем overlay с данными
        overlay_packet = create_overlay_pdf(company_data, font_name)
        overlay_pdf = PdfReader(overlay_packet)

        # Накладываем данные на первую страницу
        page = template_pdf.pages[0]
        page.merge_page(overlay_pdf.pages[0])
        output_pdf.add_page(page)

        # Добавляем остальные страницы если есть
        for i in range(1, len(template_pdf.pages)):
            output_pdf.add_page(template_pdf.pages[i])

        # Сохраняем
        with open(output_path, 'wb') as output_file:
            output_pdf.write(output_file)

        return True
    except Exception as e:
        print(f"Ошибка: {e}")
        return False

def sanitize_filename(name):
    """Очищает имя файла"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')

    # Польские символы → латиница
    replacements = {
        'ą': 'a', 'ć': 'c', 'ę': 'e', 'ł': 'l', 'ń': 'n',
        'ó': 'o', 'ś': 's', 'ź': 'z', 'ż': 'z',
        'Ą': 'A', 'Ć': 'C', 'Ę': 'E', 'Ł': 'L', 'Ń': 'N',
        'Ó': 'O', 'Ś': 'S', 'Ź': 'Z', 'Ż': 'Z', ' ': '_'
    }
    for pl, en in replacements.items():
        name = name.replace(pl, en)

    return name[:50]

def main():
    print("🚀 Генерация PDF с полной поддержкой польских символов")
    print("=" * 60)

    # Настраиваем шрифты
    font_name = setup_fonts()
    print(f"✅ Используется шрифт: {font_name}")

    csv_path = 'clients_data.csv'
    template_path = 'template.pdf'
    output_dir = 'generated_pdfs'
    zip_path = 'wnioski_final.zip'

    if not os.path.exists(csv_path) or not os.path.exists(template_path):
        print("❌ Файлы не найдены!")
        return

    # Создаем директорию
    if os.path.exists(output_dir):
        import shutil
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)

    # Читаем CSV
    print(f"\n📄 Читаем CSV...")
    companies = read_csv_companies(csv_path)
    print(f"✅ Загружено {len(companies)} компаний")

    # Генерируем PDF
    print(f"\n📝 Генерация PDF...")
    print("=" * 60)
    success_count = 0

    for i, company in enumerate(companies, 1):
        company_name = company.get('Nazwa pełna', company.get('Identyfikator podatkowy NIP', f'company_{i}'))
        safe_name = sanitize_filename(company_name.strip('"'))
        pdf_filename = f"wniosek_{safe_name}.pdf"
        pdf_path = os.path.join(output_dir, pdf_filename)

        if fill_pdf(template_path, company, pdf_path, font_name):
            success_count += 1
            if i % 20 == 0 or i == len(companies):
                print(f"  ✓ {i}/{len(companies)} ({int(i/len(companies)*100)}%)")

    print("=" * 60)
    print(f"✅ Создано {success_count} PDF файлов")

    # Создаем ZIP
    print(f"\n📦 Создание ZIP архива...")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for filename in os.listdir(output_dir):
            file_path = os.path.join(output_dir, filename)
            zipf.write(file_path, os.path.join('wnioski', filename))

    zip_size_mb = os.path.getsize(zip_path) / (1024 * 1024)

    print("=" * 60)
    print(f"\n🎉 ГОТОВО!")
    print(f"📁 ZIP архив: {zip_path}")
    print(f"📊 Размер: {zip_size_mb:.2f} MB")
    print(f"📄 Документов: {success_count}")
    print(f"\n💾 Файл: {os.path.abspath(zip_path)}")
    print("=" * 60)

if __name__ == '__main__':
    main()
