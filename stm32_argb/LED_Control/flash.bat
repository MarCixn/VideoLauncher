@echo off
echo ============================================
echo   STM32 LED Control - Flash przez ST-Link
echo ============================================
echo.

set SCRIPT_DIR=C:\Users\MarCixn\VideoLauncher\stm32_argb\
set TOOLS_DIR=%SCRIPT_DIR%tools
set OPENOCD_EXE=%TOOLS_DIR%\xpack-openocd\bin\openocd.exe
set CLI_EXE=%TOOLS_DIR%\arduino-cli\arduino-cli.exe
set SKETCH_DIR=%SCRIPT_DIR%LED_Control

echo Sprawdzam narzedzia...

if not exist "%OPENOCD_EXE%" (
    echo Brak OpenOCD! Uruchom najpierw glowny flash.bat
    pause
    exit /b 1
)

if not exist "%CLI_EXE%" (
    echo Brak Arduino CLI! Uruchom najpierw glowny flash.bat
    pause
    exit /b 1
)

echo.
echo Kompilacja z USB CDC...
"%CLI_EXE%" compile --fqbn "STMicroelectronics:stm32:GenF1:pnum=BLUEPILL_F103C8,usb=CDCgen" --output-dir "%SKETCH_DIR%\build" "%SKETCH_DIR%"

if errorlevel 1 (
    echo BLAD kompilacji!
    pause
    exit /b 1
)

echo.
echo Wgrywanie na STM32...
set BIN_FILE=%SKETCH_DIR%\build\LED_Control.ino.bin
set SCRIPTS=%TOOLS_DIR%\xpack-openocd\openocd\scripts

"%OPENOCD_EXE%" -f "%SCRIPTS%\interface\stlink.cfg" -f "%SCRIPTS%\target\stm32f1x.cfg" -c "program {%BIN_FILE%} 0x08000000 verify reset exit"

if errorlevel 1 (
    echo.
    echo BLAD! Sprawdz:
    echo - ST-Link podlaczony?
    echo - Kable: SWDIO-PA13, SWCLK-PA14, GND-GND
) else (
    echo.
    echo ============================================
    echo   SUKCES! Teraz podlacz USB do telefonu
    echo ============================================
)

pause
