"""
Модуль для работы с данными о лунных затмениях из Excel
"""
import openpyxl
from typing import List, Dict, Optional
import os


class EclipseDataManager:
    """Класс для управления данными о затмениях из Excel файла"""
    
    def __init__(self, excel_file: str = "Экселигмос.xlsx"):
        self.excel_file = excel_file
        self.data = []
        
    def load_data(self) -> bool:
        """Загружает данные из Excel файла"""
        if not os.path.exists(self.excel_file):
            return False
        
        try:
            wb = openpyxl.load_workbook(self.excel_file)
            ws = wb.active
            
            # Пропускаем первые 2 строки (заголовки)
            for row_idx, row in enumerate(ws.iter_rows(min_row=3, values_only=True), start=3):
                if row[0] is None:  # Пропускаем пустые строки
                    continue
                    
                eclipse_data = {
                    'row_number': row_idx,
                    'day_chronicle': row[0],
                    'month_chronicle': row[1],
                    'year_chronicle': row[2],
                    'period': row[3] if len(row) > 3 else None,
                    'chronicle': row[4] if len(row) > 4 else None,
                    'observations': row[5] if len(row) > 5 else None,
                    'day_calculated': row[7] if len(row) > 7 else None,
                    'month_calculated': row[8] if len(row) > 8 else None,
                    'year_calculated': row[9] if len(row) > 9 else None,
                    'time_calculated': row[10] if len(row) > 10 else None,
                    'eclipse_type': row[11] if len(row) > 11 else None,
                    'periods_count': row[17] if len(row) > 17 else None,
                    'saros_cycle': row[15] if len(row) > 15 else None,
                }
                
                self.data.append(eclipse_data)
            
            wb.close()
            return True
            
        except Exception as e:
            print(f"Ошибка при загрузке данных: {e}")
            return False
    
    def get_all_eclipses(self) -> List[Dict]:
        """Возвращает все затмения из базы"""
        return self.data
    
    def search_by_year(self, year: int) -> List[Dict]:
        """Поиск затмений по году из летописи"""
        results = []
        for eclipse in self.data:
            year_str = str(eclipse.get('year_chronicle', ''))
            if year_str and str(year) in year_str:
                results.append(eclipse)
        return results
    
    def search_by_chronicle(self, chronicle_name: str) -> List[Dict]:
        """Поиск затмений по названию летописи"""
        results = []
        for eclipse in self.data:
            chronicle = eclipse.get('chronicle', '')
            if chronicle and chronicle_name.lower() in str(chronicle).lower():
                results.append(eclipse)
        return results
    
    def get_statistics(self) -> Dict:
        """Возвращает статистику по базе данных"""
        if not self.data:
            return {}
        
        total = len(self.data)
        
        # Подсчёт типов затмений
        eclipse_types = {}
        for eclipse in self.data:
            eclipse_type = eclipse.get('eclipse_type', 'Неизвестно')
            if eclipse_type:
                eclipse_types[str(eclipse_type)] = eclipse_types.get(str(eclipse_type), 0) + 1
        
        # Диапазон лет
        years = []
        for eclipse in self.data:
            year_str = str(eclipse.get('year_chronicle', ''))
            # Извлекаем год (после дефиса)
            if '-' in year_str:
                try:
                    year = int(year_str.split('-')[1].strip())
                    years.append(year)
                except:
                    pass
        
        return {
            'total_eclipses': total,
            'eclipse_types': eclipse_types,
            'year_range': {
                'min': min(years) if years else None,
                'max': max(years) if years else None
            }
        }
    
    def format_eclipse_info(self, eclipse: Dict) -> str:
        """Форматирует информацию о затмении для вывода"""
        lines = []
        
        # Основная информация
        year_chronicle = eclipse.get('year_chronicle', 'N/A')
        lines.append(f"Год по летописи: {year_chronicle}")
        
        day = eclipse.get('day_chronicle')
        month = eclipse.get('month_chronicle')
        if day and month:
            lines.append(f"Дата: {day} {self._get_month_name(month)}")
        
        chronicle = eclipse.get('chronicle')
        if chronicle:
            lines.append(f"Летопись: {chronicle}")
        
        eclipse_type = eclipse.get('eclipse_type')
        if eclipse_type:
            lines.append(f"Тип затмения: {eclipse_type}")
        
        # Расчётные данные
        year_calc = eclipse.get('year_calculated')
        if year_calc:
            day_calc = eclipse.get('day_calculated')
            month_calc = eclipse.get('month_calculated')
            lines.append(f"\nРасчётная дата повтора: {day_calc}.{month_calc}.{year_calc}")
        
        periods = eclipse.get('periods_count')
        if periods:
            lines.append(f"Количество периодов экселигмоса: {periods}")
        
        saros = eclipse.get('saros_cycle')
        if saros:
            lines.append(f"Цикл Сароса: {saros}")
        
        return "\n".join(lines)
    
    def _get_month_name(self, month: int) -> str:
        """Возвращает название месяца по номеру"""
        months = {
            1: 'января', 2: 'февраля', 3: 'марта', 4: 'апреля',
            5: 'мая', 6: 'июня', 7: 'июля', 8: 'августа',
            9: 'сентября', 10: 'октября', 11: 'ноября', 12: 'декабря'
        }
        return months.get(int(month), str(month))


# Известные затмения из летописей
KNOWN_ECLIPSES = [
    {
        'date': '24.03.1122',
        'year_chronicle': '6630',
        'chronicle': 'Лаврентьевская летопись',
        'type': 'частное',
        'description': 'Бысть знаменье в солнци, месяца марта в 10 день; и в луне бысть знаменье того же месяца в 24 день',
        'modern_date': '07.10.1987',
        'periods': 16
    },
    {
        'date': '20.11.1146',
        'year_chronicle': '6654',
        'chronicle': 'Никоновская летопись',
        'type': 'полное',
        'description': 'Того же лета бысть знамение на небеси: солнечныа лучя погибоша, а луна кровява',
        'modern_date': None,
        'periods': None
    },
    {
        'date': '12.02.1161',
        'year_chronicle': '6669',
        'chronicle': 'Ипатьевская летопись',
        'type': 'полное',
        'description': 'бысть образ ея яко сукно черно, и пакы бысть яко кровава',
        'modern_date': '26.07.1972',
        'periods': 15
    },
    {
        'date': '07.08.1161',
        'year_chronicle': '6669',
        'chronicle': 'Ипатьевская летопись',
        'type': 'полное',
        'description': 'Том же лете бысть знамение в луне, яко погыбнути ему всему',
        'modern_date': '18.01.1973',
        'periods': 15
    },
    {
        'date': '22.12.1200',
        'year_chronicle': '6709',
        'chronicle': 'Лаврентьевская летопись',
        'type': 'полное',
        'description': 'тое же зимы явися знаменье в луне',
        'modern_date': '04.06.2012',
        'periods': 15
    },
    {
        'date': '03.02.1208',
        'year_chronicle': '6715',
        'chronicle': 'Лаврентьевская летопись',
        'type': 'полное',
        'description': 'тое же зимы бысть знаменье в луне: бысть помрачена вся',
        'modern_date': '17.07.2019',
        'periods': 15
    },
    {
        'date': '07.06.1248',
        'year_chronicle': '6756',
        'chronicle': 'Никоновская летопись',
        'type': 'полное',
        'description': 'бысть знаменье в луне: бысть кровава вся и погибе',
        'modern_date': '17.10.2005',
        'periods': 14
    },
]

