@echo off
set ELECTRON_MIRROR=https://registry.npmmirror.com/-/binary/electron/
node node_modules\electron\install.js
echo ---DONE---
dir node_modules\electron\dist\*.exe 2>nul