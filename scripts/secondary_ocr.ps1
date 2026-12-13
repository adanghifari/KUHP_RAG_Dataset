param([string]$InputDir = (Join-Path $PSScriptRoot '..\plan\rendered'), [string]$Output = (Join-Path $PSScriptRoot '..\audit\secondary_ocr_pages.jsonl'), [int]$Limit = 0)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Storage.FileAccessMode, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.SoftwareBitmap, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType=WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1
} | Select-Object -First 1
function Await-Result($Operation, [Type]$ResultType) {
    $task = $asTask.MakeGenericMethod($ResultType).Invoke($null, @($Operation))
    $task.GetAwaiter().GetResult()
}
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('en-US'))
if ($null -eq $engine) { throw 'Windows OCR en-US unavailable' }
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$sources = (Get-Content -Raw (Join-Path $root source_manifest.json) | ConvertFrom-Json).sources
$files = Get-ChildItem -LiteralPath $InputDir -File | Where-Object { $_.Name -match '^all(2023|2026)-\d{3}\.png$' } | Sort-Object Name
if ($Limit -gt 0) { $files = $files | Select-Object -First $Limit }
$temporary = "$Output.tmp"
$writer = [IO.StreamWriter]::new($temporary, $false, [Text.UTF8Encoding]::new($false))
try {
    foreach ($file in $files) {
        if ($file.Name -notmatch '^all(2023|2026)-(\d{3})\.png$') { continue }
        $law = 'UU-1-' + $Matches[1]
        $page = [int]$Matches[2]
        $src = $sources | Where-Object id -eq $law
        $memory = [IO.MemoryStream]::new([IO.File]::ReadAllBytes($file.FullName))
        $stream = [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($memory)
        try {
            $decoder = Await-Result ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
            $bitmap = Await-Result ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
            try {
                $result = Await-Result ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult, Windows.Foundation, ContentType=WindowsRuntime])
                $words = @(foreach ($line in $result.Lines) {
                    foreach ($word in $line.Words) {
                        $rect = $word.BoundingRect
                        [ordered]@{t=$word.Text;x=[math]::Round($rect.X,1);y=[math]::Round($rect.Y,1);w=[math]::Round($rect.Width,1);h=[math]::Round($rect.Height,1)}
                    }
                })
                $row = [ordered]@{law_id=$law; pdf_page=$page; source_sha256=$src.sha256; image_sha256=(Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant(); method='Windows.Media.Ocr en-US from 120 dpi Poppler image'; raw_text=($result.Lines.Text -join "`n"); words=$words}
                $writer.WriteLine(($row | ConvertTo-Json -Compress -Depth 5))
                $writer.Flush()
            } finally { $bitmap.Dispose() }
        } finally { $stream.Dispose() }
    }
} finally { $writer.Dispose() }


Move-Item -LiteralPath $temporary -Destination $Output -Force
