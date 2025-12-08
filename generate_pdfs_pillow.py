#!/usr/bin/env python3
"""
Генератор PDF с использованием PIL/Pillow - гарантированная поддержка польских символов
"""

import csv
import os
import zipfile
from PIL import Image, ImageDraw, ImageFont
import fitz  # PyMuPDF для конвертации PDF в изображение и обратно

# Пути к TTF-шрифту для разных ОС
FONT_CANDIDATES = [
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "DejaVuSans.ttf"),  # рядом со скриптом
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",          # Linux
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",     # macOS - Arial Unicode
    "/Library/Fonts/Arial Unicode.ttf",                         # macOS
    "/System/Library/Fonts/Helvetica.ttc",                      # macOS - Helvetica
    "C:/Windows/Fonts/arial.ttf",                               # Windows
]

_loaded_font_path = None

def load_font(size):
    """Ищет подходящий TTF-шрифт и возвращает его"""
    global _loaded_font_path

    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                font = ImageFont.truetype(path, size)
                if _loaded_font_path is None:
                    _loaded_font_path = path
                    print(f"✅ Используется шрифт: {path}")
                return font
            except Exception as e:
                print(f"⚠️  Не удалось загрузить {path}: {e}")
                continue

    raise RuntimeError(
        "❌ Не найден подходящий шрифт!\n"
        "Положите DejaVuSans.ttf рядом со скриптом."
    )

# Статические данные
STATIC_DATA = {
    'pesel': '83011322392',
    'nazwisko': 'DZEMYANISHYN',
    'imie': 'ALIAKSANDR'
}

# Координаты полей (от другого AI, точные)
COORDS = {
    "nip": (60.00, 260.00),
    "nazwa_pelna": (61.76, 295.61),
    "ulica": (60.00, 325.00),
    "nr_domu": (358.18, 325.98),
    "nr_lokalu": (472.40, 325.98),
    "kod_pocztowy": (60.00, 360.00),
    "miejscowosc": (199.74, 360.97),
    "telefon": (389.21, 360.97),
    "pesel": (60.00, 470.00),
    "nazwisko_d": (65.06, 510.83),
    "imie_d": (312.63, 510.83),
    "cel_przyznanie_checkbox": (95.06, 201.62),
    "dostep_rozszerzony_checkbox": (40.0, 424.0),  # Чекбокс "Rozszerzony" в C.2
}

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

def fill_pdf_with_pillow(template_path, company_data, output_path):
    """Заполняет PDF используя PIL/Pillow для гарантированной поддержки Unicode"""
    try:
        # Открываем template PDF
        doc = fitz.open(template_path)
        page = doc[0]

        # Конвертируем первую страницу в изображение высокого разрешения
        mat = fitz.Matrix(2.0, 2.0)  # 2x увеличение для качества
        pix = page.get_pixmap(matrix=mat)
        img_data = pix.tobytes("png")

        # Загружаем изображение в PIL
        from io import BytesIO
        img = Image.open(BytesIO(img_data))
        draw = ImageDraw.Draw(img)

        # Загружаем шрифт с поддержкой польских символов
        # Увеличенный размер для читаемости (при matrix 2.0)
        font = load_font(28)           # обычный текст
        font_checkbox = load_font(32)  # крестики в чекбоксах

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

        # Рисуем текст на изображении (координаты умножаем на 2 из-за matrix 2.0)
        for field, value in data.items():
            if value and field in COORDS:
                x, y = COORDS[field]
                draw.text((x * 2, y * 2), value, fill='black', font=font)

        # Рисуем чекбоксы
        x, y = COORDS["cel_przyznanie_checkbox"]
        draw.text((x * 2, y * 2), "X", fill='black', font=font_checkbox)

        x, y = COORDS["dostep_rozszerzony_checkbox"]
        draw.text((x * 2, y * 2), "X", fill='black', font=font_checkbox)

        # Сохраняем изображение во временный файл
        temp_img_path = output_path.replace('.pdf', '_temp.png')
        img.save(temp_img_path, 'PNG', dpi=(144, 144))

        # Конвертируем изображение обратно в PDF
        img_doc = fitz.open(temp_img_path)
        pdf_bytes = img_doc.convert_to_pdf()
        img_doc.close()

        # Создаем новый PDF документ
        output_doc = fitz.open("pdf", pdf_bytes)
        output_doc.save(output_path)
        output_doc.close()

        # Удаляем временное изображение
        os.remove(temp_img_path)

        doc.close()
        return True

    except Exception as e:
        print(f"Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False

def sanitize_filename(name):
    """Очищает имя файла"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')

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
    print("🚀 Генерация PDF с PIL/Pillow (100% поддержка польских символов)")
    print("=" * 60)

    csv_path = 'clients_data.csv'
    template_path = 'template.pdf'
    output_dir = 'generated_pdfs'
    zip_path = 'wnioski_pillow.zip'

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

        if fill_pdf_with_pillow(template_path, company, pdf_path):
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
