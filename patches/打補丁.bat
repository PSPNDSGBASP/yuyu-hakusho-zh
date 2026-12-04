@echo off
chcp 65001 >nul
cd /d "%~dp0"
set ROM=original.sfc
if not exist "%ROM%" (
  echo.
  echo   [!] 搵唔到原版 ROM：%ROM%
  echo.
  echo       請將乾淨日版 ROM 放到本資料夾並改名為 original.sfc
  echo.
  pause
  exit /b 1
)
echo.
echo   《幽遊白書》漢化補丁
echo   ---------------------------
echo     1 = 繁體中文 (ZH-TW)
echo     2 = 简体中文 (ZH-CN)
echo     3 = 粵語香港 (ZH-HK)
echo     0 = 取消
echo.
set /p choice=  選擇：
if "%choice%"=="1" set PATCH=Yu_Yu_Hakusho_ZH-TW_v2.1.ips&set OUT=yuyu_hakusho_tw.sfc
if "%choice%"=="2" set PATCH=Yu_Yu_Hakusho_ZH-CN_v1.3.ips&set OUT=yuyu_hakusho_cn.sfc
if "%choice%"=="3" set PATCH=Yu_Yu_Hakusho_ZH-HK_v1.4.ips&set OUT=yuyu_hakusho_hk.sfc
if "%choice%"=="0" exit /b 0
if not exist "%PATCH%" (
  echo.
  echo   [!] 搵唔到補丁：%PATCH%
  pause
  exit /b 1
)
echo.
echo   正在套用 %PATCH% ...
python patches/ips_tool.py apply "%ROM%" "%PATCH%" "%OUT%"
if errorlevel 1 (
  echo   [X] 失敗
) else (
  echo.
  echo   [OK] 完成：%OUT%
)
echo.
pause
