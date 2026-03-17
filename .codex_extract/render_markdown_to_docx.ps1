$ErrorActionPreference = "Stop"

$sourceDir = "D:\YJ"
$source = Get-ChildItem -LiteralPath $sourceDir -File |
    Where-Object { $_.Extension -eq ".md" } |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if ($null -eq $source) {
    throw "No markdown file found."
}

$output = Join-Path $sourceDir ($source.BaseName + ".docx")
$word = $null
$doc = $null

function Add-Paragraph {
    param(
        [object]$Document,
        [string]$Text,
        [int]$Align = 0,
        [double]$FontSize = 10.5,
        [bool]$Bold = $false,
        [string]$FontName = "SimSun",
        [double]$FirstLineIndent = 21
    )

    $paragraph = $Document.Content.Paragraphs.Add()
    $paragraph.Range.Text = $Text
    $paragraph.Range.Font.NameFarEast = $FontName
    $paragraph.Range.Font.NameAscii = $FontName
    $paragraph.Range.Font.Size = $FontSize
    $paragraph.Range.Font.Bold = [int]$Bold
    $paragraph.Alignment = $Align
    $paragraph.LineSpacingRule = 1
    $paragraph.LineSpacing = 18
    $paragraph.FirstLineIndent = $FirstLineIndent
    $paragraph.SpaceAfter = 0
    $paragraph.Range.InsertParagraphAfter() | Out-Null
}

try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Add()

    $doc.PageSetup.TopMargin = 70.87
    $doc.PageSetup.BottomMargin = 70.87
    $doc.PageSetup.LeftMargin = 70.87
    $doc.PageSetup.RightMargin = 70.87

    foreach ($line in Get-Content -LiteralPath $source.FullName -Encoding UTF8) {
        $trimmed = $line.TrimEnd()
        if ([string]::IsNullOrWhiteSpace($trimmed)) {
            Add-Paragraph -Document $doc -Text "" -FontSize 10.5
            continue
        }

        if ($trimmed.StartsWith("# ")) {
            Add-Paragraph -Document $doc -Text $trimmed.Substring(2) -Align 1 -FontSize 16 -Bold $true -FirstLineIndent 0
            continue
        }

        if ($trimmed.StartsWith("## ")) {
            Add-Paragraph -Document $doc -Text $trimmed.Substring(3) -FontSize 14 -Bold $true -FirstLineIndent 0
            continue
        }

        if ($trimmed.StartsWith("### ")) {
            Add-Paragraph -Document $doc -Text $trimmed.Substring(4) -FontSize 12 -Bold $true -FirstLineIndent 0
            continue
        }

        Add-Paragraph -Document $doc -Text $trimmed
    }

    $doc.SaveAs([string]$output, 16)
    $doc.Close()
    $word.Quit()
}
finally {
    if ($doc -ne $null) {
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
