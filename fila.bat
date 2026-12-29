@echo off
REM Coleta ofertas, gera a fila do WhatsApp e abre no navegador.
cd /d "%~dp0"
python -m motor.main
python -m social.whatsapp.fila 8
start "" "%~dp0saida\fila-whatsapp.html"
