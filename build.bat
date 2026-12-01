@echo off
echo === Install library ===
python -m pip install mysql-connector-python openpyxl reportlab matplotlib pyinstaller
echo.
echo === Membuat aplikasi .exe ===
python -m PyInstaller --noconfirm --onefile --noconsole --name AplikasiAlumni --collect-submodules mysql.connector main.py
echo.
echo Selesai. File aplikasi: dist\AplikasiAlumni.exe
pause
