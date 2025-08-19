@echo off
REM Script de desenvolvimento para IA-MARKDOWN Backend
REM Uso: dev.bat [comando]

if "%1"=="" (
    echo Executando comando help...
    powershell -ExecutionPolicy Bypass -File "scripts\dev.ps1" help
) else (
    echo Executando comando: %*
    powershell -ExecutionPolicy Bypass -File "scripts\dev.ps1" %*
)