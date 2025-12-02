import re
from collections import Counter
from datetime import datetime


class LogAnalyzer:
    def __init__(self, log_file):
        self.log_file = log_file
        self.errors = []
        self.warnings = []
        self.error_patterns = {
            'ERROR': r'ERROR.*',
            'WARNING': r'WARNING.*',
            'HTTP 4xx': r'HTTP.*4\d{2}',
            'HTTP 5xx': r'HTTP.*5\d{2}',
            'Timeout': r'timeout|Timeout|TIMEOUT',
            'Exception': r'Exception|exception',
        }

    def analyze(self):
        """Анализ лог-файла"""
        print(f"Анализируем файл: {self.log_file}")

        with open(self.log_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()

        stats = {
            'total_lines': len(lines),
            'error_count': 0,
            'warning_count': 0,
            'error_types': Counter(),
            'hourly_errors': Counter(),
        }

        for line in lines:
            for error_type, pattern in self.error_patterns.items():
                if re.search(pattern, line):
                    stats['error_types'][error_type] += 1

                    if error_type == 'ERROR':
                        stats['error_count'] += 1
                        self.errors.append(line.strip())
                    elif error_type == 'WARNING':
                        stats['warning_count'] += 1
                        self.warnings.append(line.strip())

            time_match = re.search(r'(\d{2}):\d{2}:\d{2}', line)
            if time_match:
                hour = time_match.group(1)
                if any(pattern in line for pattern in ['ERROR', 'WARNING']):
                    stats['hourly_errors'][hour] += 1

        return stats

    def generate_report(self, stats):
        """Генерация отчета"""
        print("\n" + " "*50)
        print("ОТЧЕТ ПО АНАЛИЗУ ЛОГОВ")
        print(" "*50)
        print(f"\nОбщая статистика:")
        print(f"   Всего строк: {stats['total_lines']}")
        print(f"   Ошибок (ERROR): {stats['error_count']}")
        print(f"   Предупреждений (WARNING): {stats['warning_count']}")

        print(f"\nТипы ошибок:")
        for error_type, count in stats['error_types'].most_common():
            print(f"   {error_type}: {count}")

        print(f"\nРаспределение ошибок по часам:")
        for hour in sorted(stats['hourly_errors']):
            print(f"   {hour}:00 - {stats['hourly_errors'][hour]} ошибок")

        if self.errors:
            print(f"\nПоследние 3 ошибки:")
            for error in self.errors[:3]:
                print(f"   - {error}")

        print(f"\nПроверка качества:")
        error_rate = (stats['error_count'] / stats['total_lines']) * 100
        print(f"   Процент ошибок: {error_rate:.2f}%")

        if error_rate < 1:
            print("Уровень ошибок в пределах нормы")
        else:
            print("Высокий уровень ошибок")

        return error_rate < 1


def create_test_log():
    log_content = """2024-01-15 10:30:15 INFO Application started
2025-01-01 10:31:22 WARNING Deprecated API used
2025-01-01 10:32:45 ERROR Database connection timeout
2025-01-01 11:15:30 INFO User login successful
2025-01-01 11:20:15 ERROR HTTP 500 - Internal server error
2025-01-01 12:05:22 WARNING High memory usage detected
2025-01-01 13:30:45 INFO Backup completed
2025-01-01 14:22:10 ERROR FileNotFoundException
2025-01-01 14:25:30 WARNING Cache size exceeded limit
2025-01-01 15:10:15 INFO 100 requests processed
"""

    with open('test.log', 'w') as f:
        f.write(log_content)


if __name__ == "__main__":
    create_test_log()

    analyzer = LogAnalyzer('test.log')
    stats = analyzer.analyze()
    is_passed = analyzer.generate_report(stats)

    print(f"\nИтог: {'ТЕСТ ПРОЙДЕН' if is_passed else 'ТЕСТ НЕ ПРОЙДЕН'}")
