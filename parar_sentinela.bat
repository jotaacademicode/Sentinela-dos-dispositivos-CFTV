@echo off
echo Encerrando processos do Sentinela CFTV...
powershell -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*sentinela.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo Sentinela finalizado.
pause
