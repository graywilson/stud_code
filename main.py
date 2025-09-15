#!/usr/bin/env python3
"""
Скрипт для анализа успеваемости студентов.
Читает CSV файлы с оценками и формирует отчёты.
"""

import argparse
import csv
import sys
from typing import List, Dict, Any
from tabulate import tabulate


class ReportGenerator:
    """Базовый класс для генераторов отчётов"""
    
    def __init__(self, data: List[Dict[str, Any]]):
        """
        Инициализация генератора отчёта.
        
        Args:
            data: Список словарей с данными из CSV файлов
        """
        self.data = data
    
    def generate(self) -> str:
        """Генерирует отчёт. Должен быть переопределён в наследниках."""
        raise NotImplementedError("Метод generate должен быть реализован")


class StudentsPerformanceReport(ReportGenerator):
    """Генератор отчёта по успеваемости студентов"""
    
    def generate(self) -> str:
        """
        Генерирует отчёт со средними оценками студентов.
        
        Returns:
            Строка с таблицей отчёта
        """
        # Группируем оценки по студентам
        student_grades = {}
        for row in self.data:
            name = row['student_name']
            grade = int(row['grade'])
            
            if name not in student_grades:
                student_grades[name] = []
            student_grades[name].append(grade)
        
        # Считаем средние оценки
        averages = []
        for name, grades in student_grades.items():
            avg = sum(grades) / len(grades)
            averages.append({'student_name': name, 'grade': round(avg, 1)})
        
        # Сортируем по убыванию средней оценки
        averages.sort(key=lambda x: (-x['grade'], x['student_name']))
        
        # Готовим данные для таблицы
        table_data = []
        for i, item in enumerate(averages, 1):
            table_data.append([i, item['student_name'], item['grade']])
        
        # Формируем таблицу
        headers = ['', 'student_name', 'grade']
        return tabulate(table_data, headers=headers, tablefmt='grid', floatfmt='.1f')


def read_csv_files(file_paths: List[str]) -> List[Dict[str, Any]]:
    """
    Читает данные из CSV файлов.
    
    Args:
        file_paths: Список путей к CSV файлам
        
    Returns:
        Список словарей с данными
        
    Raises:
        FileNotFoundError: Если файл не найден
        Exception: При ошибке чтения файла
    """
    all_data = []
    
    for file_path in file_paths:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # Пробуем разные разделители
                sample = f.read(1024)
                f.seek(0)
                
                # Определяем разделитель
                if '\t' in sample:
                    delimiter = '\t'
                else:
                    delimiter = ','
                
                reader = csv.DictReader(f, delimiter=delimiter)
                for row in reader:
                    # Очищаем названия колонок от пробелов
                    clean_row = {k.strip(): v.strip() for k, v in row.items()}
                    all_data.append(clean_row)
                    
        except FileNotFoundError:
            print(f"Ошибка: Файл '{file_path}' не найден")
            sys.exit(1)
        except Exception as e:
            print(f"Ошибка при чтении файла '{file_path}': {e}")
            sys.exit(1)
    
    if not all_data:
        print("Ошибка: Не удалось прочитать данные из файлов")
        sys.exit(1)
    
    return all_data


# Словарь доступных отчётов
REPORTS = {
    'students-performance': StudentsPerformanceReport,
}


def main():
    """Главная функция программы"""
    
    # Настраиваем парсер аргументов командной строки
    parser = argparse.ArgumentParser(
        description='Анализ успеваемости студентов'
    )
    parser.add_argument(
        '--files',
        nargs='+',
        required=True,
        help='Пути к CSV файлам с данными'
    )
    parser.add_argument(
        '--report',
        required=True,
        choices=REPORTS.keys(),
        help='Тип отчёта для генерации'
    )
    
    # Парсим аргументы
    args = parser.parse_args()
    
    # Читаем данные из файлов
    data = read_csv_files(args.files)
    
    # Создаём и генерируем отчёт
    report_class = REPORTS[args.report]
    report = report_class(data)
    result = report.generate()
    
    # Выводим результат
    print(result)


if __name__ == '__main__':
    main()