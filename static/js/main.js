/**
 * Основные JavaScript функции для приложения "Экселигмос"
 */

// Инициализация при загрузке страницы
$(document).ready(function() {
    console.log('Приложение "Экселигмос" загружено');
    
    // Инициализация Bootstrap tooltips
    initTooltips();
    
    // Анимация появления элементов
    animateElements();
    
    // Плавная прокрутка к якорям
    smoothScroll();
});

/**
 * Инициализация Bootstrap tooltips
 */
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Анимация появления элементов при прокрутке
 */
function animateElements() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
            }
        });
    }, {
        threshold: 0.1
    });
    
    // Наблюдаем за карточками
    document.querySelectorAll('.card').forEach(card => {
        observer.observe(card);
    });
}

/**
 * Плавная прокрутка к якорям
 */
function smoothScroll() {
    $('a[href^="#"]').on('click', function(event) {
        const target = $(this.getAttribute('href'));
        if (target.length) {
            event.preventDefault();
            $('html, body').stop().animate({
                scrollTop: target.offset().top - 80
            }, 800);
        }
    });
}

/**
 * Форматирование даты в русском формате
 */
function formatDateRu(dateStr) {
    const months = [
        'января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
        'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'
    ];
    
    const parts = dateStr.split('.');
    if (parts.length === 3) {
        const day = parseInt(parts[0]);
        const month = parseInt(parts[1]) - 1;
        const year = parseInt(parts[2]);
        return `${day} ${months[month]} ${year} года`;
    }
    return dateStr;
}

/**
 * Показать уведомление (toast)
 */
function showToast(message, type = 'info') {
    const toastColors = {
        'success': 'bg-success',
        'error': 'bg-danger',
        'warning': 'bg-warning',
        'info': 'bg-info'
    };
    
    const toastHtml = `
        <div class="toast align-items-center text-white ${toastColors[type]} border-0" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;
    
    // Создаём контейнер для тостов если его нет
    let toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }
    
    // Добавляем toast
    const toastElement = $(toastHtml);
    $(toastContainer).append(toastElement);
    
    const toast = new bootstrap.Toast(toastElement[0], {
        autohide: true,
        delay: 3000
    });
    toast.show();
    
    // Удаляем toast после скрытия
    toastElement[0].addEventListener('hidden.bs.toast', function() {
        toastElement.remove();
    });
}

/**
 * Валидация даты
 */
function validateDate(day, month, year) {
    if (month < 1 || month > 12) {
        return { valid: false, error: 'Месяц должен быть от 1 до 12' };
    }
    
    if (day < 1 || day > 31) {
        return { valid: false, error: 'День должен быть от 1 до 31' };
    }
    
    // Проверка корректности дня для конкретного месяца
    const daysInMonth = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    
    // Високосный год
    if ((year % 4 === 0 && year % 100 !== 0) || (year % 400 === 0)) {
        daysInMonth[1] = 29;
    }
    
    if (day > daysInMonth[month - 1]) {
        return { valid: false, error: `В этом месяце не может быть ${day} дней` };
    }
    
    return { valid: true };
}

/**
 * Экспорт таблицы в CSV
 */
function exportTableToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    if (!table) {
        showToast('Таблица не найдена', 'error');
        return;
    }
    
    let csv = [];
    const rows = table.querySelectorAll('tr');
    
    for (let i = 0; i < rows.length; i++) {
        const row = [];
        const cols = rows[i].querySelectorAll('td, th');
        
        for (let j = 0; j < cols.length; j++) {
            let text = cols[j].innerText;
            // Экранируем запятые и кавычки
            text = text.replace(/"/g, '""');
            if (text.includes(',')) {
                text = `"${text}"`;
            }
            row.push(text);
        }
        
        csv.push(row.join(','));
    }
    
    // Создаём и скачиваем файл
    const csvContent = '\uFEFF' + csv.join('\n'); // BOM для корректного отображения кириллицы
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showToast('Данные экспортированы', 'success');
}

/**
 * Копирование текста в буфер обмена
 */
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showToast('Скопировано в буфер обмена', 'success');
        }).catch(err => {
            console.error('Ошибка копирования:', err);
            showToast('Ошибка копирования', 'error');
        });
    } else {
        // Fallback для старых браузеров
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        
        try {
            document.execCommand('copy');
            showToast('Скопировано в буфер обмена', 'success');
        } catch (err) {
            showToast('Ошибка копирования', 'error');
        }
        
        document.body.removeChild(textarea);
    }
}

/**
 * Дебаунс функции (для оптимизации поиска)
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Подсветка синтаксиса для JSON
 */
function syntaxHighlight(json) {
    if (typeof json !== 'string') {
        json = JSON.stringify(json, undefined, 2);
    }
    json = json.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    return json.replace(/("(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)/g, function (match) {
        let cls = 'number';
        if (/^"/.test(match)) {
            if (/:$/.test(match)) {
                cls = 'key';
            } else {
                cls = 'string';
            }
        } else if (/true|false/.test(match)) {
            cls = 'boolean';
        } else if (/null/.test(match)) {
            cls = 'null';
        }
        return '<span class="' + cls + '">' + match + '</span>';
    });
}

/**
 * Получение параметров из URL
 */
function getUrlParameter(name) {
    name = name.replace(/[\[]/, '\\[').replace(/[\]]/, '\\]');
    const regex = new RegExp('[\\?&]' + name + '=([^&#]*)');
    const results = regex.exec(location.search);
    return results === null ? '' : decodeURIComponent(results[1].replace(/\+/g, ' '));
}

/**
 * Показать/скрыть спиннер загрузки
 */
function toggleLoader(show, elementId = 'loadingSpinner') {
    const loader = document.getElementById(elementId);
    if (loader) {
        loader.style.display = show ? 'block' : 'none';
    }
}

/**
 * Форматирование числа с разделителями тысяч
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
}

/**
 * Проверка на мобильное устройство
 */
function isMobile() {
    return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
}

// Глобальный обработчик ошибок AJAX
$(document).ajaxError(function(event, jqxhr, settings, thrownError) {
    console.error('AJAX Error:', thrownError);
    if (jqxhr.status === 0) {
        showToast('Нет соединения с сервером', 'error');
    } else if (jqxhr.status === 404) {
        showToast('Запрошенный ресурс не найден', 'error');
    } else if (jqxhr.status === 500) {
        showToast('Внутренняя ошибка сервера', 'error');
    } else {
        showToast('Произошла ошибка: ' + thrownError, 'error');
    }
});

// Экспорт функций для глобального использования
window.EclipseApp = {
    formatDateRu,
    showToast,
    validateDate,
    exportTableToCSV,
    copyToClipboard,
    debounce,
    syntaxHighlight,
    getUrlParameter,
    toggleLoader,
    formatNumber,
    isMobile
};

