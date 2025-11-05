@echo off
REM Скрипт для запуска веб-приложения "Экселигмос" на Windows

echo 🌙 Запуск приложения 'Экселигмос'...
echo.

REM Проверка наличия виртуального окружения
if not exist "venv" (
    echo ⚠️  Виртуальное окружение не найдено. Создаём...
    python -m venv venv
    echo ✅ Виртуальное окружение создано
)

REM Активация виртуального окружения
echo 🔄 Активация виртуального окружения...
call venv\Scripts\activate.bat

REM Проверка и установка зависимостей
if not exist "venv\installed" (
    echo 📦 Установка зависимостей...
    pip install -r requirements.txt
    echo. > venv\installed
    echo ✅ Зависимости установлены
) else (
    echo ✅ Зависимости уже установлены
)

REM Запуск приложения
echo.
echo 🚀 Запуск Flask приложения...
echo 📍 Приложение будет доступно по адресу: http://localhost:5000
echo.
echo Нажмите Ctrl+C для остановки
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.

python app.py

