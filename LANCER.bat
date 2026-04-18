@echo off
title Mon Hostel — Serveur local
echo.
echo  =========================================
echo    Mon Hostel - Demarrage en cours...
echo  =========================================
echo.

:: Vérifie si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERREUR] Python n'est pas installe !
    echo.
    echo  Telechargez Python sur : https://www.python.org/downloads/
    echo  Cochez "Add Python to PATH" lors de l'installation.
    echo.
    pause
    exit /b 1
)

echo  [OK] Python detecte
echo  [OK] Lancement du serveur...
echo.
echo  Le navigateur va s'ouvrir automatiquement.
echo  Laissez cette fenetre ouverte pendant l'utilisation.
echo  Pour arreter : fermez cette fenetre ou appuyez Ctrl+C
echo.

:: Lance le serveur Python
python "%~dp0server.py"

echo.
echo  Serveur arrete.
pause
