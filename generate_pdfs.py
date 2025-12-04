#!/usr/bin/env python3
"""
Автоматическая генерация PDF документов из CSV файла
"""

import csv
import os
import zipfile
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PyPDF2 import PdfReader, PdfWriter
import io

# Статические данные пользователя
STATIC_DATA = {
    'pesel': '83011322392',
    'nazwisko': 'DZEMYANISHYN',
    'imie': 'ALIAKSANDR'
}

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

def create_overlay_pdf(company_data):
    """Создает overlay PDF с данными для наложения на шаблон"""
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=A4)

    # Получаем размеры страницы
    width, height = A4

    # Данные из CSV (убираем кавычки если есть)
    nip = company_data.get('Identyfikator podatkowy NIP', '').strip('"')
    nazwa = company_data.get('Nazwa pełna', '').strip('"')
    ulica = company_data.get('Ulica', '').strip('"')
    nr_domu = company_data.get('Nr domu', '').strip('"')
    nr_lokalu = company_data.get('Nr lokalu', '').strip('"')
    kod = company_data.get('Kod pocztowy', '').strip('"')
    miasto = company_data.get('Miejscowość', '').strip('"')
    telefon = company_data.get('Telefon', '').strip('"')

    # Координаты полей (примерные - нужно будет откалибровать)
    # NIP
    can.drawString(120, height - 335, nip)

    # Nazwa pełna
    can.drawString(120, height - 365, nazwa[:80])  # Ограничиваем длину

    # Ulica
    can.drawString(120, height - 395, ulica)

    # Nr domu
    can.drawString(350, height - 395, nr_domu)

    # Nr lokalu
    if nr_lokalu:
        can.drawString(450, height - 395, nr_lokalu)

    # Kod pocztowy
    can.drawString(120, height - 425, kod)

    # Miejscowość
    can.drawString(250, height - 425, miasto)

    # Telefon
    can.drawString(450, height - 425, telefon)

    # PESEL
    can.drawString(120, height - 520, STATIC_DATA['pesel'])

    # Nazwisko użytkownika
    can.drawString(120, height - 550, STATIC_DATA['nazwisko'])

    # Imię użytkownika
    can.drawString(350, height - 550, STATIC_DATA['imie'])

    can.save()
    packet.seek(0)
    return packet

def fill_pdf(template_path, company_data, output_path):
    """Заполняет PDF шаблон данными компании"""
    try:
        # Читаем шаблон
        template_pdf = PdfReader(template_path)
        output_pdf = PdfWriter()

        # Создаем overlay с данными
        overlay_packet = create_overlay_pdf(company_data)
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

    # Ограничиваем длину
    return name[:50]

def main():
    print("🚀 Начинаем генерацию PDF документов...")

    # Пути к файлам
    csv_path = '/home/user/eurzad/clients_data.csv'
    template_path = '/home/user/eurzad/template.pdf'
    output_dir = '/home/user/eurzad/generated_pdfs'
    zip_path = '/home/user/eurzad/wnioski_all.zip'

    # Создаем директорию для PDF
    os.makedirs(output_dir, exist_ok=True)

    # Читаем данные компаний
    print(f"📄 Читаем CSV файл...")
    companies = read_csv_companies(csv_path)
    print(f"✅ Загружено {len(companies)} компаний")

    # Генерируем PDF для каждой компании
    print(f"\n📝 Генерируем PDF документы...")
    success_count = 0

    for i, company in enumerate(companies, 1):
        # Формируем имя файла
        company_name = company.get('Nazwa pełna', company.get('Identyfikator podatkowy NIP', f'company_{i}'))
        safe_name = sanitize_filename(company_name.strip('"'))
        pdf_filename = f"wniosek_{safe_name}.pdf"
        pdf_path = os.path.join(output_dir, pdf_filename)

        # Создаем PDF
        if fill_pdf(template_path, company, pdf_path):
            success_count += 1
            if i % 10 == 0:
                print(f"  Обработано: {i}/{len(companies)}")

    print(f"\n✅ Успешно создано {success_count} PDF файлов")

    # Создаем ZIP архив
    print(f"\n📦 Создаем ZIP архив...")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for filename in os.listdir(output_dir):
            file_path = os.path.join(output_dir, filename)
            # Добавляем в архив в папку wnioski/
            zipf.write(file_path, os.path.join('wnioski', filename))

    # Получаем размер архива
    zip_size_mb = os.path.getsize(zip_path) / (1024 * 1024)

    print(f"\n🎉 Готово!")
    print(f"📁 ZIP архив создан: {zip_path}")
    print(f"📊 Размер архива: {zip_size_mb:.2f} MB")
    print(f"📄 Всего документов: {success_count}")
    print(f"\nВы можете скачать файл: wnioski_all.zip")

if __name__ == '__main__':
    main()
