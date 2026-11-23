@echo off
rem Запуск всех тестов: test.bat
cd /d "%~dp0"
set PYTHONPATH=src
python -m unittest discover -s tests -v
