#!/usr/bin/env python3
"""
Упрощенная версия генератора PDF - использует pdfrw (легче установить)
Или можно использовать для генерации CSV с данными
"""

import csv
import os
import subprocess
import sys

def check_dependencies():
    """Проверяет наличие необходимых библиотек"""
    try:
        import PyPDF2
        return True, "PyPDF2"
    except ImportError:
        pass

    try:
        import pdfrw
        return True, "pdfrw"
    except ImportError:
        pass

    return False, None

def install_package(package):
    """Пытается установить пакет"""
    print(f"Пытаюсь установить {package}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except:
        return False

def main():
    print("🔍 Проверка зависимостей...")

    has_deps, lib = check_dependencies()

    if not has_deps:
        print("❌ Библиотеки PyPDF2 или pdfrw не найдены")
        print("\nПопробуйте установить одну из них:")
        print("  python3 -m pip install PyPDF2")
        print("  или")
        print("  python3 -m pip install pdfrw")
        print("\nИли используйте веб-версию: откройте index.html в браузере")
        return

    print(f"✅ Используется библиотека: {lib}")

    # Импортируем основной скрипт
    if lib == "PyPDF2":
        from generate_pdfs import main as generate_main
        generate_main()
    else:
        print("❌ pdfrw пока не поддерживается, используйте PyPDF2")

if __name__ == '__main__':
    main()
