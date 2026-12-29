@echo off
rem KCD2 merge builder launcher (Loveless Mod Fixes). Double-click to build; nothing in the game folder changes.
rem To also install it into the game's Mods folder:  Build-Merge.bat --install
title KCD2 merge builder
cd /d "%~dp0"
if exist "KCD2MergeBuilder.exe" (
  "KCD2MergeBuilder.exe" %*
  echo.
  pause
  exit /b
)
set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY where python >nul 2>&1 && set "PY=python"
if not defined PY (
  echo KCD2MergeBuilder.exe is missing from this folder. Download the zip again from
  echo https://github.com/LovelessGamer/loveless-mod-fixes/releases/latest
  pause
  exit /b 1
)
%PY% kcd2_merge_builder.py %*
echo.
pause
