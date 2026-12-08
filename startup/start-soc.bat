@echo off
set /p IP=soc-core public IP:
powershell -Command "(Get-Content '%USERPROFILE%\.ssh\config.template') -replace 'SOCIP','%IP%' | Set-Content '%USERPROFILE%\.ssh\config'"
start "soc-core" cmd /k ssh -t soc-core "PS1='[soc-core] \u@\h:\w\$ ' bash --norc"
timeout /t 8 >nul
start "victim" cmd /k ssh -t victim "PS1='[victim] \u@\h:\w\$ ' bash --norc"
start "attacker" cmd /k ssh -t attacker "PS1='[attacker] \u@\h:\w\$ ' bash --norc"
start https://localhost:3443
start https://localhost:8443
start https://localhost:8889
