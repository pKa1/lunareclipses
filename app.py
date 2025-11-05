"""
Веб-приложение для расчёта лунных затмений по летописям
"""
from flask import Flask, render_template, request, jsonify
from eclipse_calculator import EclipseCalculator
from data_manager import EclipseDataManager, KNOWN_ECLIPSES
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Инициализация калькулятора и менеджера данных
calculator = EclipseCalculator()
data_manager = EclipseDataManager()

# Загружаем данные из Excel при запуске
if os.path.exists('Экселигмос.xlsx'):
    data_manager.load_data()


@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')


@app.route('/calculator')
def calculator_page():
    """Страница калькулятора затмений"""
    return render_template('calculator.html')


@app.route('/verify')
def verify_page():
    """Страница проверки достоверности"""
    return render_template('verify.html', known_eclipses=KNOWN_ECLIPSES)


@app.route('/database')
def database_page():
    """Страница базы данных затмений"""
    eclipses = data_manager.get_all_eclipses()
    stats = data_manager.get_statistics()
    return render_template('database.html', eclipses=eclipses, stats=stats)


@app.route('/about')
def about_page():
    """Страница о проекте"""
    return render_template('about.html')


@app.route('/instructions')
def instructions_page():
    """Страница с инструкциями"""
    return render_template('instructions.html')


@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    """API для расчёта затмений"""
    try:
        data = request.get_json()
        
        day = int(data.get('day'))
        month = int(data.get('month'))
        year = int(data.get('year'))
        start_year = int(data.get('start_year'))
        end_year = int(data.get('end_year'))
        apply_correction = data.get('apply_correction', True)
        
        results = calculator.calculate_future_eclipses(
            day, month, year, start_year, end_year, apply_correction
        )
        
        # Форматируем результаты для JSON
        formatted_results = []
        for result in results:
            formatted_results.append({
                'original_date': result['original_date'].strftime('%d.%m.%Y'),
                'calculated_date': result['calculated_date'].strftime('%d.%m.%Y'),
                'final_date': result['final_date'].strftime('%d.%m.%Y'),
                'periods_count': result['periods_count'],
                'years_difference': result['years_difference'],
                'correction_applied': result['correction_applied']
            })
        
        return jsonify({
            'success': True,
            'results': formatted_results,
            'count': len(formatted_results)
        })
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Ошибка сервера: {str(e)}'
        }), 500


@app.route('/api/verify', methods=['POST'])
def api_verify():
    """API для проверки достоверности даты из летописи"""
    try:
        data = request.get_json()
        
        chronicle_day = int(data.get('day'))
        chronicle_month = int(data.get('month'))
        chronicle_year = int(data.get('year'))
        
        # Получаем список известных затмений для сравнения
        # Здесь можно использовать предварительно рассчитанные данные
        known_eclipses_data = []
        for known in KNOWN_ECLIPSES:
            if known.get('modern_date'):
                # Парсим дату
                parts = known['date'].split('.')
                if len(parts) == 3:
                    known_day = int(parts[0])
                    known_month = int(parts[1])
                    known_year = int(parts[2])
                    
                    # Рассчитываем современные повторения
                    results = calculator.calculate_future_eclipses(
                        known_day, known_month, known_year,
                        1950, 2030, True
                    )
                    known_eclipses_data.extend(results)
        
        verification = calculator.verify_chronicle_date(
            chronicle_day, chronicle_month, chronicle_year,
            known_eclipses_data
        )
        
        if verification:
            response = {
                'success': True,
                'verified': verification.get('verified', False),
                'chronicle_date': verification['chronicle_date'].strftime('%d.%m.%Y'),
            }
            
            if verification.get('verified'):
                matched = verification['matched_eclipse']
                response['matched_eclipse'] = {
                    'original_date': matched['original_date'].strftime('%d.%m.%Y'),
                    'final_date': matched['final_date'].strftime('%d.%m.%Y'),
                    'periods_count': matched['periods_count']
                }
                response['days_difference'] = verification['days_difference']
                response['accuracy'] = verification['accuracy']
            else:
                response['reason'] = verification.get('reason', 'Не найдено совпадений')
            
            return jsonify(response)
        else:
            return jsonify({
                'success': False,
                'error': 'Ошибка при проверке даты'
            }), 400
            
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Ошибка сервера: {str(e)}'
        }), 500


@app.route('/api/search', methods=['GET'])
def api_search():
    """API для поиска в базе данных"""
    try:
        search_type = request.args.get('type', 'year')
        query = request.args.get('query', '')
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'Не указан поисковый запрос'
            }), 400
        
        if search_type == 'year':
            results = data_manager.search_by_year(int(query))
        elif search_type == 'chronicle':
            results = data_manager.search_by_chronicle(query)
        else:
            return jsonify({
                'success': False,
                'error': 'Неизвестный тип поиска'
            }), 400
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Ошибка поиска: {str(e)}'
        }), 500


@app.route('/api/statistics')
def api_statistics():
    """API для получения статистики"""
    try:
        stats = data_manager.get_statistics()
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Ошибка получения статистики: {str(e)}'
        }), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

