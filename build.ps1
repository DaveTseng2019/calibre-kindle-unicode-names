# Build dist\kindle_unicode_names.zip. The zip root holds the plugin files directly.
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$dist = Join-Path $root 'dist'
$zip = Join-Path $dist 'kindle_unicode_names.zip'
New-Item -ItemType Directory -Force -Path $dist | Out-Null
if (Test-Path $zip) { Remove-Item $zip -Force }
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$src = Join-Path $root 'src'
$fs = [System.IO.File]::Open($zip, 'Create')
$arc = New-Object System.IO.Compression.ZipArchive($fs, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    Get-ChildItem $src -Recurse -File | Where-Object { $_.FullName -notmatch '__pycache__' } | ForEach-Object {
        # Zip entry names use forward slashes, relative to src.
        $rel = $_.FullName.Substring($src.Length + 1).Replace('\', '/')
        [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($arc, $_.FullName, $rel)
    }
} finally {
    $arc.Dispose()
    $fs.Dispose()
}
$item = Get-Item $zip
"{0} ({1} bytes)" -f $item.FullName, $item.Length
