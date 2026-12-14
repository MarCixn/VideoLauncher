@echo off
echo ============================================
echo VideoLauncher Audio Equalizer - Instalacja
echo ============================================
echo.

:: Sprawdz uprawnienia administratora
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Uruchomiono jako administrator
) else (
    echo [!] Uruchom jako administrator dla pelnej instalacji
    echo     (prawy klik -> Uruchom jako administrator)
    echo.
)

:: Sprawdz Python
python --version >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Python znaleziony
) else (
    echo [X] Python nie znaleziony! Zainstaluj Python 3.x
    pause
    exit /b 1
)

:: Sprawdz EqualizerAPO
if exist "C:\Program Files\EqualizerAPO\config" (
    echo [OK] EqualizerAPO znaleziony
) else (
    echo.
    echo [!] EqualizerAPO NIE ZNALEZIONY!
    echo.
    echo     Pobierz i zainstaluj EqualizerAPO:
    echo     https://sourceforge.net/projects/equalizerapo/
    echo.
    echo     Po instalacji:
    echo     1. Uruchom "Configurator" z menu Start
    echo     2. Zaznacz swoje urzadzenie audio (glosniki/sluchawki)
    echo     3. Kliknij OK i uruchom ponownie komputer
    echo.
    pause
    exit /b 1
)

echo.
echo Instalacja zaleznosci Python...
echo (nie sa wymagane dodatkowe biblioteki dla EQ)
echo.

:: Utworz plik konfiguracyjny jesli nie istnieje
echo Tworzenie pliku konfiguracyjnego EQ...
python audio_eq.py --setup 2>nul
if %errorLevel% neq 0 (
    :: Uruchom na chwile zeby utworzyc config
    start /b pythonw audio_eq.py
    timeout /t 2 >nul
    taskkill /f /im pythonw.exe >nul 2>&1
)

echo.
echo ============================================
echo Instalacja zakonczona!
echo ============================================
echo.
echo Aby uruchomic equalizer:
echo   - Recznie: uruchom run_eq.bat
echo   - W tle: uruchom run_eq_hidden.vbs
echo.
echo Komendy UDP (port 5559):
echo   {action: "get_state"} - pobierz stan EQ
echo   {action: "set_band", band: "bass", value: 5}
echo   {action: "preset", name: "bass_boost"}
echo   {action: "reset"} - reset do flat
echo.
echo Dostepne presety:
echo   flat, bass_boost, sub_bass, mega_bass
echo   rock, pop, hip_hop, electronic, edm
echo   car_audio, car_bass, subwoofer
echo   vocal, movie, gaming, night
echo   ...i wiele innych!
echo.
pause
