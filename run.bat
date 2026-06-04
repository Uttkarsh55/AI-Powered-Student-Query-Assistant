@echo off
echo =================================================================
echo        Starting AI-Powered Student Query Assistant
echo =================================================================
echo.

if not exist ".venv\Scripts\activate.bat" goto err_venv

echo Activating Python 3.11 Virtual Environment...
call ".venv\Scripts\activate.bat"

echo Launching Streamlit Dashboard...
python -m streamlit run app.py

goto end

:err_venv
echo [ERROR] Virtual environment (.venv) not found.
echo Please run setup instructions or create the virtual environment first:
echo   py -3.11 -m venv .venv
echo   .venv\Scripts\python.exe -m pip install -r requirements.txt
echo.
pause

:end
