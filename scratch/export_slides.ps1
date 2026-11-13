$pptxPath = (Resolve-Path 'RuralScan_AI_Astronomy_Template.pptx').Path
$exportDir = Join-Path (Resolve-Path 'scratch').Path 'exported_slides'
if (!(Test-Path $exportDir)) {
    New-Item -ItemType Directory -Path $exportDir | Out-Null
}

$ppt = New-Object -ComObject PowerPoint.Application
try {
    # Open(FileName, ReadOnly, Untitled, WithWindow)
    $pres = $ppt.Presentations.Open($pptxPath, 1, 0, 0)
    $pres.Export($exportDir, 'PNG', 1920, 1080)
    $pres.Close()
    Write-Output "Export complete to $exportDir"
} catch {
    Write-Output ("Export failed: " + $_.Exception.Message)
} finally {
    $ppt.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
