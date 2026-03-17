$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$sourceDir = "D:\YJ"
$outputDir = Join-Path $sourceDir ".codex_extract"
$files = Get-ChildItem -LiteralPath $sourceDir -File |
    Where-Object { $_.Extension -in @(".doc", ".docx", ".pdf") -and $_.Name -notlike "~$*" } |
    Sort-Object Name

$word = $null
$documents = @()

try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0

    foreach ($file in $files) {
        $name = $file.BaseName
        $target = Join-Path $outputDir ($name + ".txt")
        $document = $word.Documents.Open($file.FullName, $false, $true)
        $documents += $document
        $document.SaveAs([string]$target, 2)
        $document.Close()
    }
}
finally {
    if ($word -ne $null) {
        $word.Quit()
    }

    foreach ($doc in $documents) {
        try {
            [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc)
        }
        catch {
        }
    }

    if ($word -ne $null) {
        try {
            [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word)
        }
        catch {
        }
    }

    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
