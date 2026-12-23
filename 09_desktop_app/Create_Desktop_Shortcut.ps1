$desktop = [Environment]::GetFolderPath("Desktop")
$ws = New-Object -ComObject WScript.Shell
$batPath = Join-Path $PSScriptRoot "SS_Enterprises_Ops_Desktop.bat"
$lnkPath = Join-Path $desktop "SS Enterprises Ops Console.lnk"
$sc = $ws.CreateShortcut($lnkPath)
$sc.TargetPath = $batPath
$sc.WorkingDirectory = $PSScriptRoot
$sc.Description = "SS Enterprises Belsand — Live Ops, Billing & Storefront CMS"
$sc.WindowStyle = 7
$sc.Save()
Write-Output ("Desktop shortcut created: " + $lnkPath)
