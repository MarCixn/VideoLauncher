====================================
  STM32 LED Control - USB OTG PWA
====================================

CZESC 1: FIRMWARE STM32
-----------------------
1. Podlacz ST-Link do Blue Pill:
   - SWDIO -> PA13 (SWDIO)
   - SWCLK -> PA14 (SWCLK)
   - GND   -> GND
   - 3.3V  -> 3.3V (opcjonalnie)

2. Uruchom flash.bat
   - Skompiluje i wgra firmware

3. Po flashowaniu odlacz ST-Link


CZESC 2: APLIKACJA PWA NA TELEFON
---------------------------------
Web Serial API wymaga HTTPS!

OPCJA A - Lokalne hostowanie (najlatwiejsze):
1. Na komputerze zainstaluj npx: npm install -g npx
2. W folderze pwa uruchom: npx serve
3. Polacz telefon do tej samej sieci WiFi
4. Otworz Chrome na telefonie: http://[IP_KOMPUTERA]:3000
5. Zainstaluj jako aplikacje (menu -> Dodaj do ekranu)

OPCJA B - GitHub Pages (darmowe HTTPS):
1. Utworz repo na GitHub
2. Wrzuc zawartosc folderu pwa
3. Settings -> Pages -> Source: main
4. Otworz na telefonie: https://[user].github.io/[repo]

OPCJA C - Netlify Drop:
1. Wejdz na https://app.netlify.com/drop
2. Przeciagnij folder pwa
3. Dostaniesz link HTTPS


UZYCIE:
-------
1. Podlacz STM32 do telefonu przez USB OTG
2. Otworz aplikacje PWA w Chrome
3. Kliknij "Polacz"
4. Wybierz urzadzenie USB (CDC Serial)
5. Kliknij ON/OFF aby sterowac dioda


KOMENDY SERIAL:
---------------
1 - Wlacz LED (PC13)
0 - Wylacz LED
? - Sprawdz stan


WYMAGANIA:
----------
- Android 10+ z Chrome 89+
- Kabel USB OTG
- STM32 Blue Pill z wgranym firmware

