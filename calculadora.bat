@echo off
cd /d "%~dp0"
title CALCULADORA
color 0A
:menu
echo CALCULADORA
echo ================================
echo   Seleccione una opción:
echo ================================
echo 1. Calculadora Tabuladora/Graficadora
echo 2. Calculadora Matricial
echo                                         presiona "e" (exit)                   
echo ================================
set /p opcion=Ingrese el número de opción (1-2): 

if "%opcion%"=="1" goto opcion1
if "%opcion%"=="2" goto opcion2
if "%opcion%"=="e" goto opcione

echo Opción inválida. Intente de nuevo.
pause
cls
goto menu

:opcion1
python ModeloLineal.py
pause
cls
goto menu

:opcion2
python Matriz.py
pause
cls
goto menu

:opcione 
echo Copyright (c) - García Aparicio Erik Alejandro
pause
exit /b 0
