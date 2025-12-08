#!/usr/bin/env python3
"""
Улучшенная версия генератора PDF с поддержкой польских символов
"""

import csv
import os
import zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from PyPDF2 import PdfReader, PdfWriter
import io

# Статические данные пользователя
STATIC_DATA = {
    'pesel': '83011322392',
    'nazwisko': 'DZEMYANISHYN',
    'imie': 'ALIAKSANDR'
}

def setup_fonts():
    """Настраивает шрифты с поддержкой польских символов"""
    try:
        # Пробуем зарегистрировать DejaVu шрифт (поддерживает польские символы)
        pdfmetrics.registerFont(TTFont('DejaVu', '/System/Library/Fonts/Supplemental/DejaVuSans.ttf'))
        return 'DejaVu'
    except:
        try:
            # Пробуем Helvetica (встроенный)
            return 'Helvetica'
        except:
            return 'Helvetica'

def read_csv_companies(csv_path):
    """Читает CSV файл с данными компаний"""
    companies = []

    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        # Определяем разделитель
        first_line = f.readline()
        delimiter = ';' if ';' in first_line else ','
        f.seek(0)

        reader = csv.DictReader(f, delimiter=delimiter)
        for row in reader:
            companies.append(row)

    return companies

def safe_text(text, max_length=100):
    """Безопасно обрабатывает текст"""
    if not text:
        return ''
    # Убираем кавычки
    text = str(text).strip().strip('"').strip()
    # Ограничиваем длину
    return text[:max_length]

def create_overlay_pdf(company_data, font_name='Helvetica'):
    """Создает overlay PDF с данными"""
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=A4)

    # Устанавливаем шрифт
    can.setFont(font_name, 10)

    # Получаем размеры страницы
    width, height = A4

    # Данные из CSV
    nip = safe_text(company_data.get('Identyfikator podatkowy NIP', ''), 10)
    nazwa = safe_text(company_data.get('Nazwa pełna', ''), 60)
    ulica = safe_text(company_data.get('Ulica', ''), 40)
    nr_domu = safe_text(company_data.get('Nr domu', ''), 10)
    nr_lokalu = safe_text(company_data.get('Nr lokalu', ''), 10)
    kod = safe_text(company_data.get('Kod pocztowy', ''), 10)
    miasto = safe_text(company_data.get('Miejscowość', ''), 40)
    telefon = safe_text(company_data.get('Telefon', ''), 20)

    # Правильные координаты для польского PDF шаблона
    # Секция C.1 - DANE IDENTYFIKACYJNE ORGANIZACJI

    # 2. NIP - поле для ввода цифр
    if nip:
        can.drawString(150, height - 320, nip)

    # 3. Nazwa pełna
    if nazwa:
        can.drawString(70, height - 350, nazwa)

    # 4. Ulica
    if ulica:
        can.drawString(70, height - 380, ulica)

    # 5. Nr domu
    if nr_domu:
        can.drawString(320, height - 380, nr_domu)

    # 6. Nr lokalu
    if nr_lokalu:
        can.drawString(430, height - 380, nr_lokalu)

    # 7. Kod pocztowy
    if kod:
        can.drawString(100, height - 410, kod)

    # 8. Miejscowość
    if miasto:
        can.drawString(280, height - 410, miasto)

    # 9. Telefon
    if telefon:
        can.drawString(460, height - 410, telefon)

    # Секция D - DANE UŻYTKOWNIKA
    # 10. PESEL
    can.drawString(150, height - 510, STATIC_DATA['pesel'])

    # 11. Nazwisko
    can.drawString(100, height - 540, STATIC_DATA['nazwisko'])

    # 12. Imię
    can.drawString(350, height - 540, STATIC_DATA['imie'])

    can.save()
    packet.seek(0)
    return packet

def fill_pdf(template_path, company_data, output_path, font_name='Helvetica'):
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
        print(f"Ошибка при создании PDF: {e}")
        return False

def sanitize_filename(name):
    """Очищает имя файла от недопустимых символов"""
    # Убираем недопустимые символы
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')

    # Заменяем польские символы на латиницу
    replacements = {
        'ą': 'a', 'ć': 'c', 'ę': 'e', 'ł': 'l', 'ń': 'n',
        'ó': 'o', 'ś': 's', 'ź': 'z', 'ż': 'z',
        'Ą': 'A', 'Ć': 'C', 'Ę': 'E', 'Ł': 'L', 'Ń': 'N',
        'Ó': 'O', 'Ś': 'S', 'Ź': 'Z', 'Ż': 'Z'
    }
    for pl, en in replacements.items():
        name = name.replace(pl, en)

    # Ограничиваем длину
    return name[:50]

def main():
    print("🚀 Начинаем генерацию PDF документов...")
    print("=" * 60)

    # Настраиваем шрифты
    font_name = setup_fonts()
    print(f"✅ Используется шрифт: {font_name}")

    # Пути к файлам
    csv_path = 'clients_data.csv'
    template_path = 'template.pdf'
    output_dir = 'generated_pdfs'
    zip_path = 'wnioski_all.zip'

    # Проверяем наличие файлов
    if not os.path.exists(csv_path):
        print(f"❌ Файл {csv_path} не найден!")
        print("   Убедитесь, что вы в папке eurzad")
        return

    if not os.path.exists(template_path):
        print(f"❌ Файл {template_path} не найден!")
        return

    # Создаем директорию для PDF
    if os.path.exists(output_dir):
        import shutil
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)

    # Читаем данные компаний
    print(f"\n📄 Читаем CSV файл...")
    companies = read_csv_companies(csv_path)
    print(f"✅ Загружено {len(companies)} компаний")

    # Генерируем PDF для каждой компании
    print(f"\n📝 Генерируем PDF документы...")
    print("=" * 60)
    success_count = 0

    for i, company in enumerate(companies, 1):
        # Формируем имя файла
        company_name = company.get('Nazwa pełna', company.get('Identyfikator podatkowy NIP', f'company_{i}'))
        safe_name = sanitize_filename(company_name.strip('"'))
        pdf_filename = f"wniosek_{safe_name}.pdf"
        pdf_path = os.path.join(output_dir, pdf_filename)

        # Создаем PDF
        if fill_pdf(template_path, company, pdf_path, font_name):
            success_count += 1
            if i % 20 == 0 or i == len(companies):
                print(f"  ✓ Обработано: {i}/{len(companies)} ({int(i/len(companies)*100)}%)")

    print("=" * 60)
    print(f"✅ Успешно создано {success_count} PDF файлов")

    # Создаем ZIP архив
    print(f"\n📦 Создаем ZIP архив...")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for filename in os.listdir(output_dir):
            file_path = os.path.join(output_dir, filename)
            zipf.write(file_path, os.path.join('wnioski', filename))

    # Получаем размер архива
    zip_size_mb = os.path.getsize(zip_path) / (1024 * 1024)

    print("=" * 60)
    print(f"\n🎉 ГОТОВО!")
    print(f"📁 ZIP архив создан: {zip_path}")
    print(f"📊 Размер архива: {zip_size_mb:.2f} MB")
    print(f"📄 Всего документов: {success_count}")
    print(f"\n💾 Файл находится в: {os.path.abspath(zip_path)}")
    print("=" * 60)

if __name__ == '__main__':
    main()
