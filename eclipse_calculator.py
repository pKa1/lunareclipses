"""
Модуль для расчёта лунных затмений через экселигмос
"""
import datetime
from typing import List, Dict, Optional


class EclipseCalculator:
    """Класс для расчёта дат лунных затмений через период экселигмоса"""
    
    # Период повторения в годах и днях
    PERIOD_YEARS = 54
    PERIOD_DAYS = 33
    # Точность в днях в году (тропический год)
    DAYS_IN_YEAR = 365.2421881314
    # Поправка для перевода в григорианский календарь
    CALENDAR_CORRECTION = 36
    
    def __init__(self):
        self.total_period_days = self.PERIOD_YEARS * self.DAYS_IN_YEAR + self.PERIOD_DAYS
    
    def calculate_future_eclipses(
        self, 
        day: int, 
        month: int, 
        year: int, 
        start_year: int, 
        end_year: int,
        apply_correction: bool = True
    ) -> List[Dict]:
        """
        Рассчитывает даты аналогичных затмений в заданном диапазоне
        
        Args:
            day: День исходного затмения
            month: Месяц исходного затмения
            year: Год исходного затмения
            start_year: Начальный год периода для поиска
            end_year: Конечный год периода для поиска
            apply_correction: Применять ли коррекцию календаря (36 дней)
        
        Returns:
            Список словарей с информацией о найденных затмениях
        """
        try:
            original_date = datetime.date(year, month, day)
        except ValueError as e:
            raise ValueError(f"Некорректная исходная дата: {day}.{month}.{year}") from e
        
        results = []
        current_year = start_year
        
        while current_year <= end_year:
            test_date = original_date
            periods_count = 0
            
            # Продолжаем прибавлять период, пока год тестовой даты меньше текущего
            while test_date.year < current_year:
                test_date = test_date + datetime.timedelta(days=self.total_period_days)
                periods_count += 1
            
            # Проверяем, совпадает ли год
            if test_date.year == current_year:
                # Применяем коррекцию если необходимо
                final_date = test_date
                if apply_correction:
                    final_date = test_date + datetime.timedelta(days=self.CALENDAR_CORRECTION)
                
                results.append({
                    'original_date': original_date,
                    'calculated_date': test_date,
                    'final_date': final_date,
                    'periods_count': periods_count,
                    'years_difference': current_year - year,
                    'correction_applied': apply_correction
                })
            
            current_year += 1
        
        return results
    
    def format_results(self, results: List[Dict]) -> str:
        """Форматирует результаты расчёта для вывода"""
        if not results:
            return "В указанном диапазоне аналогичных затмений не найдено."
        
        output = []
        output.append(f"\nНайдено {len(results)} аналогичных затмений:\n")
        
        for i, result in enumerate(results, 1):
            orig = result['original_date']
            final = result['final_date']
            periods = result['periods_count']
            
            output.append(
                f"{i}. Исходное: {orig.strftime('%d.%m.%Y')} → "
                f"Повтор через {periods} периодов: {final.strftime('%d.%m.%Y')} "
                f"({result['years_difference']} лет)"
            )
        
        return "\n".join(output)
    
    def verify_chronicle_date(
        self, 
        chronicle_day: int,
        chronicle_month: int, 
        chronicle_year: int,
        calculated_eclipses: List[Dict]
    ) -> Optional[Dict]:
        """
        Проверяет достоверность даты затмения из летописи
        
        Args:
            chronicle_day: День из летописи
            chronicle_month: Месяц из летописи
            chronicle_year: Год из летописи
            calculated_eclipses: Список известных затмений
        
        Returns:
            Информация о совпадении или None
        """
        try:
            chronicle_date = datetime.date(chronicle_year, chronicle_month, chronicle_day)
        except ValueError:
            return None
        
        # Проверяем совпадения с известными затмениями
        for eclipse in calculated_eclipses:
            final_date = eclipse['final_date']
            
            # Допускаем погрешность в несколько дней
            days_diff = abs((final_date - chronicle_date).days)
            
            if days_diff <= 3:  # Допустимая погрешность 3 дня
                return {
                    'verified': True,
                    'chronicle_date': chronicle_date,
                    'matched_eclipse': eclipse,
                    'days_difference': days_diff,
                    'accuracy': 'Точное совпадение' if days_diff == 0 else f'Погрешность {days_diff} дн.'
                }
        
        return {
            'verified': False,
            'chronicle_date': chronicle_date,
            'matched_eclipse': None,
            'reason': 'Не найдено совпадений с известными затмениями'
        }


def main():
    """Пример использования калькулятора"""
    calculator = EclipseCalculator()
    
    # Пример: частное лунное затмение 24 марта 1122 года
    print("=== Расчёт лунных затмений через экселигмос ===\n")
    print("Исходное затмение: 24 марта 1122 года")
    
    results = calculator.calculate_future_eclipses(
        day=24,
        month=3,
        year=1122,
        start_year=1980,
        end_year=2025
    )
    
    print(calculator.format_results(results))


if __name__ == "__main__":
    main()

