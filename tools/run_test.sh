#!/bin/sh
# usage: run_test.sh [seconds_max]  -> launches HOI4 with the mod, waits, reports CRASH/stable/exit
L="/c/Users/NuRichter/Documents/Paradox Interactive/Hearts of Iron IV/logs"
taskkill //IM hoi4.exe //F >/dev/null 2>&1; taskkill //IM CrashReporter.exe //F >/dev/null 2>&1
rm -f "$L"/*.log
powershell -NoProfile -Command "Start-Process -FilePath 'C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV\hoi4.exe' -ArgumentList '-gdpr-compliant','-start_tag=INS','-nofilewatcher' -WorkingDirectory 'C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV'"
max=${1:-90}; prev=-1; stable=0; i=0; res=timeout
while [ $i -lt $max ]; do
  sleep 5; i=$((i+1))
  if tasklist 2>/dev/null | grep -qi CrashReporter; then res=CRASH; taskkill //IM CrashReporter.exe //F >/dev/null 2>&1; break; fi
  s=$(cat "$L"/*.log 2>/dev/null | wc -c)
  if [ "$s" = "$prev" ]; then stable=$((stable+1)); else stable=0; fi; prev=$s
  if [ $stable -ge 12 ] && [ $i -ge 30 ]; then res=stable; break; fi
  if ! tasklist 2>/dev/null | grep -qi hoi4.exe; then res=exited; break; fi
done
echo "RESULT=$res after $((i*5))s"
tail -2 "$L/setup.log" | cut -c1-160
tail -2 "$L/game.log" | cut -c1-160
