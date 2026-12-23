$desktop = [Environment]::GetFolderPath("Desktop")
$ws = New-Object -ComObject WScript.Shell

# 1. Ops Admin Console Desktop Shortcut (with SS Enterprises Ops Logo)
$opsBat = Join-Path $PSScriptRoot "SS_Enterprises_Ops_Desktop.bat"
$opsIco = Join-Path $PSScriptRoot "ss_enterprises_ops.ico"
$opsLnk = Join-Path $desktop "SS Enterprises Ops Console.lnk"
$sc1 = $ws.CreateShortcut($opsLnk)
$sc1.TargetPath = $opsBat
$sc1.WorkingDirectory = $PSScriptRoot
$sc1.Description = "SS Enterprises Belsand — Live Ops, Billing & Storefront CMS"
if (Test-Path $opsIco) { $sc1.IconLocation = "$opsIco,0" }
$sc1.WindowStyle = 7
$sc1.Save()
Write-Output ("Desktop shortcut created: " + $opsLnk)

# 2. Customer Storefront Desktop Shortcut (with SS Enterprises Storefront Logo)
$storeBat = Join-Path $PSScriptRoot "SS_Enterprises_Storefront_Desktop.bat"
$storeIco = Join-Path $PSScriptRoot "ss_enterprises_store.ico"
$storeLnk = Join-Path $desktop "SS Enterprises Storefront.lnk"
$sc2 = $ws.CreateShortcut($storeLnk)
$sc2.TargetPath = $storeBat
$sc2.WorkingDirectory = $PSScriptRoot
$sc2.Description = "SS Enterprises Belsand — Online Storefront & Catalog"
if (Test-Path $storeIco) { $sc2.IconLocation = "$storeIco,0" }
$sc2.WindowStyle = 7
$sc2.Save()
Write-Output ("Desktop shortcut created: " + $storeLnk)
