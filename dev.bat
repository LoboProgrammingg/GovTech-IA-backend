@echo off
REM
REM

if "%1"=="" (
    powershell -ExecutionPolicy Bypass -File "scripts\dev.ps1" help
) else (
    powershell -ExecutionPolicy Bypass -File "scripts\dev.ps1" %*
)