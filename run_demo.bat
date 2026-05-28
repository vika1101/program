@echo off
python main.py --drawing all --out output
python tests\quality_check.py
echo.
echo Готово. Файли створено у папці output.
pause
