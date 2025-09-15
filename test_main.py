"""
Тесты для скрипта анализа успеваемости студентов.
"""

import pytest
import tempfile
import os
from unittest.mock import patch, MagicMock
from main import (
    StudentsPerformanceReport,
    read_csv_files,
    main,
    REPORTS
)


class TestStudentsPerformanceReport:
    """Тесты для отчёта по успеваемости студентов"""
    
    def test_empty_data(self):
        """Тест с пустыми данными"""
        report = StudentsPerformanceReport([])
        result = report.generate()
        assert '| student_name' in result
        assert '| grade' in result
    
    def test_single_student(self):
        """Тест с одним студентом"""
        data = [
            {'student_name': 'Иванов Иван', 'grade': '5'},
            {'student_name': 'Иванов Иван', 'grade': '4'},
        ]
        report = StudentsPerformanceReport(data)
        result = report.generate()
        
        assert 'Иванов Иван' in result
        assert '4.5' in result
    
    def test_multiple_students_sorting(self):
        """Тест сортировки студентов по оценкам"""
        data = [
            {'student_name': 'Студент А', 'grade': '3'},
            {'student_name': 'Студент Б', 'grade': '5'},
            {'student_name': 'Студент В', 'grade': '4'},
        ]
        report = StudentsPerformanceReport(data)
        result = report.generate()
        
        # Проверяем порядок в результате
        lines = result.split('\n')
        student_lines = [l for l in lines if 'Студент' in l]
        
        # Первым должен быть Студент Б (оценка 5)
        assert 'Студент Б' in student_lines[0]
        # Последним - Студент А (оценка 3)
        assert 'Студент А' in student_lines[-1]
    
    def test_average_calculation(self):
        """Тест расчёта средней оценки"""
        data = [
            {'student_name': 'Тестов Тест', 'grade': '5'},
            {'student_name': 'Тестов Тест', 'grade': '3'},
            {'student_name': 'Тестов Тест', 'grade': '4'},
        ]
        report = StudentsPerformanceReport(data)
        result = report.generate()
        
        # Среднее: (5+3+4)/3 = 4.0
        assert '4.0' in result
    
    def test_same_average_alphabetical_sort(self):
        """Тест алфавитной сортировки при одинаковых оценках"""
        data = [
            {'student_name': 'Яковлев', 'grade': '4'},
            {'student_name': 'Антонов', 'grade': '4'},
        ]
        report = StudentsPerformanceReport(data)
        result = report.generate()
        
        lines = result.split('\n')
        student_lines = [l for l in lines if 'Антонов' in l or 'Яковлев' in l]
        
        # При одинаковых оценках сортируем по алфавиту
        assert 'Антонов' in student_lines[0]
        assert 'Яковлев' in student_lines[1]


class TestReadCsvFiles:
    """Тесты для функции чтения CSV файлов"""
    
    def test_read_single_file_comma(self):
        """Тест чтения одного файла с запятыми"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write('student_name,subject,teacher_name,date,grade\n')
            f.write('Иванов,Математика,Петров,2023-01-01,5\n')
            temp_file = f.name
        
        try:
            data = read_csv_files([temp_file])
            assert len(data) == 1
            assert data[0]['student_name'] == 'Иванов'
            assert data[0]['grade'] == '5'
        finally:
            os.unlink(temp_file)
    
    def test_read_single_file_tab(self):
        """Тест чтения файла с табуляцией"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write('student_name\tsubject\tteacher_name\tdate\tgrade\n')
            f.write('Петров\tФизика\tСидоров\t2023-01-01\t4\n')
            temp_file = f.name
        
        try:
            data = read_csv_files([temp_file])
            assert len(data) == 1
            assert data[0]['student_name'] == 'Петров'
            assert data[0]['grade'] == '4'
        finally:
            os.unlink(temp_file)
    
    def test_read_multiple_files(self):
        """Тест чтения нескольких файлов"""
        files = []
        
        # Создаём два временных файла
        for i in range(2):
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
                f.write('student_name,subject,teacher_name,date,grade\n')
                f.write(f'Студент{i},Предмет,Учитель,2023-01-01,{i+3}\n')
                files.append(f.name)
        
        try:
            data = read_csv_files(files)
            assert len(data) == 2
            assert data[0]['student_name'] == 'Студент0'
            assert data[1]['student_name'] == 'Студент1'
        finally:
            for f in files:
                os.unlink(f)
    
    def test_file_not_found(self):
        """Тест обработки несуществующего файла"""
        with pytest.raises(SystemExit) as exc_info:
            read_csv_files(['nonexistent_file.csv'])
        assert exc_info.value.code == 1
    
    def test_empty_file_list(self):
        """Тест с пустым списком файлов"""
        with pytest.raises(SystemExit) as exc_info:
            read_csv_files([])
        assert exc_info.value.code == 1


class TestMain:
    """Тесты для главной функции"""
    
    def test_main_with_valid_args(self):
        """Тест main с корректными аргументами"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write('student_name,subject,teacher_name,date,grade\n')
            f.write('Тестов,Математика,Учитель,2023-01-01,5\n')
            temp_file = f.name
        
        try:
            test_args = ['main.py', '--files', temp_file, '--report', 'students-performance']
            with patch('sys.argv', test_args):
                with patch('builtins.print') as mock_print:
                    main()
                    
                    # Проверяем, что что-то было выведено
                    mock_print.assert_called()
                    output = str(mock_print.call_args[0][0])
                    assert 'Тестов' in output
                    assert '5' in output
        finally:
            os.unlink(temp_file)
    
    def test_main_missing_files_arg(self):
        """Тест main без аргумента files"""
        test_args = ['main.py', '--report', 'students-performance']
        with patch('sys.argv', test_args):
            with pytest.raises(SystemExit):
                main()
    
    def test_main_missing_report_arg(self):
        """Тест main без аргумента report"""
        test_args = ['main.py', '--files', 'file.csv']
        with patch('sys.argv', test_args):
            with pytest.raises(SystemExit):
                main()
    
    def test_main_invalid_report_type(self):
        """Тест main с неверным типом отчёта"""
        test_args = ['main.py', '--files', 'file.csv', '--report', 'invalid-report']
        with patch('sys.argv', test_args):
            with pytest.raises(SystemExit):
                main()


class TestReportsRegistry:
    """Тесты для реестра отчётов"""
    
    def test_reports_dict_exists(self):
        """Проверка наличия словаря отчётов"""
        assert 'students-performance' in REPORTS
        assert REPORTS['students-performance'] == StudentsPerformanceReport
    
    def test_extensibility(self):
        """Тест возможности расширения новыми отчётами"""
        # Создаём новый класс отчёта
        class TestReport(StudentsPerformanceReport):
            def generate(self):
                return "Test Report"
        
        # Добавляем в реестр
        REPORTS['test-report'] = TestReport
        
        # Проверяем, что добавился
        assert 'test-report' in REPORTS
        assert REPORTS['test-report'] == TestReport
        
        # Очищаем после теста
        del REPORTS['test-report']