@echo off
rem Downloads the Wikipedia text that his library is read from. Run it again to carry on where it stopped.
rem Source: Wikimedia's official downloads (dumps.wikimedia.org), the dump of 1 December 2026.
rem This is the only part of the project that downloads anything. eyes.py itself never does.
rem It asks before each of the two Wikipedias, and skips every file that is already here and whole.
setlocal
set "DIR=%~dp0wikipedia"
set "UA=Mozilla/5.0 (compatible; library-fetch)"
set "S=https://dumps.wikimedia.org/simplewiki/20261201/simplewiki-20261201-pages-articles-multistream"
set "E=https://dumps.wikimedia.org/enwiki/20261201/enwiki-20261201-pages-articles-multistream"
echo This fetches Wikipedia's text from dumps.wikimedia.org into:
echo   %DIR%
echo Files that are already there and whole are not fetched again.
echo.
echo 1. The Simple English Wikipedia, 0.4 GB. This is what he reads.
choice /C YN /M "   Fetch it"
if errorlevel 2 goto english
if not exist "%DIR%" mkdir "%DIR%"
call :get "%S%-index.txt.bz2" 5283145
call :get "%S%.xml.bz2" 391867777
:english
echo.
echo 2. The whole English Wikipedia, 27.4 GB (Windows shows it as 25.5 GB). It can take hours.
echo    He does not read it at present: it is switched off in eyes.py (see the README, "His library").
choice /C YN /M "   Fetch it"
if errorlevel 2 goto done
if not exist "%DIR%" mkdir "%DIR%"
call :get "%E%-index.txt.bz2" 286507574
call :get "%E%.xml.bz2" 27131096080
:done
echo.
echo %date% %time% all done
goto :eof

:get
set "F=%DIR%\%~nx1"
if exist "%F%" for %%Z in ("%F%") do if "%%~zZ"=="%~2" (
  echo %date% %time% have %~nx1
  goto :eof
)
echo %date% %time% start %~nx1
curl.exe -L -# -C - --retry 40 --retry-delay 15 --retry-all-errors -A "%UA%" -o "%F%" "%~1"
echo %date% %time% end %~nx1, curl exit code %errorlevel%
goto :eof
