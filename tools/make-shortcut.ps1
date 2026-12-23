# Puts an "AI Notes Manager" icon on the desktop that opens tools/manager.py.
$python = python -c "import sys, pathlib; print(pathlib.Path(sys.base_prefix, 'pythonw.exe'))"
$link = Join-Path ([Environment]::GetFolderPath("Desktop")) "AI Notes Manager.lnk"
$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($link)
$shortcut.TargetPath = $python
$shortcut.Arguments = "`"$PSScriptRoot\manager.py`""
$shortcut.WorkingDirectory = Split-Path $PSScriptRoot
$shortcut.IconLocation = "$PSScriptRoot\manager.ico"
$shortcut.Save()
"Created $link"
