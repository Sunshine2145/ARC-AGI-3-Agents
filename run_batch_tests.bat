@echo off
REM Batch test all ARC AGI-3 games (Windows)

set GAMES=bp35 cd82 cn04 dc22 ft09 g50t ka59 lf52 lp85 m0r0 r11l re86 s5i5 sb26 sc25 sk48 sp80 su15 tn36 tr87 tu93 vc33 wa30
set COUNT=0

mkdir batch_logs 2>nul
mkdir batch_recordings 2>nul

for %%g in (%GAMES%) do (
    echo.
    echo === Testing %%g ===
    set /a COUNT+=1
    echo [%COUNT%/23] Testing %%g...

    REM Run with timeout (Windows timeout uses seconds, /nobreak to ignore key)
    timeout /t 120 /nobreak >nul
    uv run main.py --agent=heuristic --game=%%g 2>&1 | tee batch_logs\%%g.log

    REM Check for recording
    dir recordings\%%g-*.recording.jsonl >nul 2>&1
    if errorlevel 1 (
        echo No recording for %%g
    ) else (
        for /f "delims=" %%f in ('dir /b /o-d recordings\%%g-*.recording.jsonl') do (
            echo Recording: recordings\%%f
            goto :nextgame
        )
    )
    :nextgame
    echo.
)

echo All tests completed!
echo Logs: batch_logs\
echo Recordings: recordings\

pause
