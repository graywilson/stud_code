# Анализ успеваемости студентов

Скрипт для обработки CSV файлов с данными об успеваемости студентов и формирования отчётов.

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python3 main.py --files students1.csv students2.csv --report students-performance
```

## Тестирование

```bash
# Запуск тестов
pytest

# Запуск с покрытием
pytest --cov=main --cov-report=term-missing
```

## Добавление новых отчётов

Для добавления нового отчёта:

1. Создайте класс, наследующий `ReportGenerator`
2. Реализуйте метод `generate()` 
3. Добавьте класс в словарь `REPORTS` с уникальным ключом

Пример:
```python
class TeacherPerformanceReport(ReportGenerator):
    def generate(self):
        # логика формирования отчёта по преподавателям
        pass

REPORTS['teacher-performance'] = TeacherPerformanceReport
```