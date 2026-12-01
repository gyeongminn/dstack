<#
.SYNOPSIS
  C# format cascade: dotnet format -> jb cleanupcode -> regex audit.

.DESCRIPTION
  Layer 1 (dotnet format)   : .editorconfig-driven whitespace, style, analyzers, usings.
  Layer 2 (jb cleanupcode)  : cleanup profile from <solution>.DotSettings, else "Built-in: Full Cleanup".
  Layer 3 (audit.ps1)       : Regex audit for rules CLI tools cannot fix.

  Each layer's exit code is captured; cascade continues even on non-zero so the
  caller sees the full picture. Final stdout is a JSON envelope:
    {
      "layer1": {"ran":true,"exitCode":0,"durationMs":1234},
      "layer2": {...},
      "layer3": {"findings":[...]},
      "files":  ["..."]
    }

.PARAMETER Solution
  Path to .sln or .slnx. Defaults to the first *.sln under repo root, else the first *.slnx.

.PARAMETER Files
  Subset of *.cs files to limit Layer 1/2 to. If omitted, uses git status modified.

.PARAMETER CleanupProfile
  jb cleanupcode profile name. Defaults to the SilentCleanupProfile set in
  <solution>.DotSettings, else "Built-in: Full Cleanup".

.PARAMETER SkipLayer2
  Skip jb cleanupcode (e.g., when manifest is missing and user declined install).
#>

[CmdletBinding()]
param(
    [string]$Solution,
    [string[]]$Files,
    [string]$CleanupProfile,
    [switch]$SkipLayer2
)

$ErrorActionPreference = 'Continue'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function Resolve-Solution {
    if ($Solution) { return (Resolve-Path -LiteralPath $Solution).Path }
    # The .NET 10 SDK creates .slnx by default; prefer .sln when a repo has both.
    $sln = Get-ChildItem -Path . -Recurse -Include *.sln, *.slnx -File -ErrorAction SilentlyContinue `
        | Where-Object { $_.FullName -notmatch '[\\/](bin|obj|node_modules)[\\/]' } `
        | Sort-Object { $_.Extension -ne '.sln' } `
        | Select-Object -First 1
    if (-not $sln) { throw "No .sln or .slnx found. Pass -Solution explicitly." }
    return $sln.FullName
}

function Resolve-Files {
    if ($Files -and $Files.Count -gt 0) {
        # A bash caller passes -Files as one comma-joined string ("a.cs,b.cs"); split so each path resolves (a native
        # PowerShell array call -Files a.cs,b.cs already arrives split, and splitting a comma-free string is a no-op).
        return $Files `
            | ForEach-Object { $_ -split ',' } `
            | ForEach-Object { $_.Trim() } `
            | Where-Object { $_ -and (Test-Path -LiteralPath $_) } `
            | ForEach-Object { (Resolve-Path -LiteralPath $_).Path }
    }
    $modified = git status --porcelain 2>$null `
        | Where-Object { $_ -match '\.cs$' } `
        | ForEach-Object { ($_ -replace '^...').Trim('"') }
    return $modified | Where-Object { Test-Path $_ } | ForEach-Object { (Resolve-Path -LiteralPath $_).Path }
}

function Ensure-JbManifest {
    $repoRoot = Split-Path -Parent (Resolve-Solution)
    # Older SDKs write the manifest under .config/, .NET 10 writes it at the root; dotnet tool restore reads both.
    foreach ($manifest in @('.config/dotnet-tools.json', 'dotnet-tools.json')) {
        if (Test-Path (Join-Path $repoRoot $manifest)) { return $true }
    }

    Write-Host "[layer2] No dotnet-tools.json or .config/dotnet-tools.json found at $repoRoot." -ForegroundColor Yellow
    Write-Host "         Run once: dotnet new tool-manifest && dotnet tool install JetBrains.ReSharper.GlobalTools" -ForegroundColor Yellow
    return $false
}

function Resolve-CleanupProfile {
    if ($CleanupProfile) { return $CleanupProfile }
    $dotSettings = "$(Resolve-Solution).DotSettings"
    if (Test-Path -LiteralPath $dotSettings) {
        $hit = Select-String -LiteralPath $dotSettings -Pattern 'CodeCleanup/SilentCleanupProfile/@EntryValue">([^<]+)<' | Select-Object -First 1
        if ($hit) { return [System.Net.WebUtility]::HtmlDecode($hit.Matches[0].Groups[1].Value) }
    }
    return 'Built-in: Full Cleanup'
}

function Invoke-Layer {
    param([string]$Name, [scriptblock]$Block)
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    # Send tool output to the host so it never leaks into the returned layer object and the JSON envelope.
    & $Block | Out-Host
    $code = $LASTEXITCODE
    $sw.Stop()
    return [pscustomobject]@{
        ran        = $true
        exitCode   = $code
        durationMs = [int]$sw.ElapsedMilliseconds
    }
}

$sln = Resolve-Solution
# @() keeps a single resolved file an array; splatting a bare string later passes nothing to audit.ps1.
$targetFiles = @(Resolve-Files)
# Never silently fall back to a solution-wide format when the caller asked for a subset: if -Files was given but nothing
# resolved (bad path or a mis-parsed arg), abort rather than reformatting the entire solution.
if ($Files -and $Files.Count -gt 0 -and @($targetFiles).Count -eq 0) {
    throw "-Files was provided but no path resolved: '$($Files -join '; ')'. Aborting to avoid a solution-wide format."
}
$slnDir = Split-Path -Parent $sln
# Both tools match nothing for absolute --include paths: dotnet format takes paths relative to the working directory, one
# argument each; jb cleanupcode takes paths relative to the solution folder, joined with ';'.
$formatInclude = @($targetFiles | ForEach-Object { [System.IO.Path]::GetRelativePath((Get-Location).Path, $_) })
$jbInclude = @($targetFiles | ForEach-Object { [System.IO.Path]::GetRelativePath($slnDir, $_) }) -join ';'

Write-Host "[cascade] solution=$sln" -ForegroundColor Cyan
if ($targetFiles.Count -gt 0) {
    Write-Host "[cascade] files=$($targetFiles.Count) (filtered)" -ForegroundColor Cyan
} else {
    Write-Host "[cascade] files=<all>" -ForegroundColor Cyan
}

# Layer 1
$layer1 = Invoke-Layer -Name 'dotnet format' -Block {
    Write-Host "`n[layer1] dotnet format" -ForegroundColor Green
    if ($targetFiles.Count -gt 0) {
        & dotnet format $sln --include @formatInclude
    } else {
        & dotnet format $sln
    }
}

# Layer 2
$layer2 = $null
if ($SkipLayer2) {
    $layer2 = [pscustomobject]@{ ran = $false; exitCode = 0; durationMs = 0; reason = 'skipped' }
} elseif (-not (Ensure-JbManifest)) {
    $layer2 = [pscustomobject]@{ ran = $false; exitCode = 0; durationMs = 0; reason = 'manifest-missing' }
} else {
    $jbProfile = Resolve-CleanupProfile
    # The tool manifest sits next to the solution, and dotnet resolves local tools from the working directory.
    Push-Location $slnDir
    try {
        Write-Host "`n[layer2] dotnet tool restore" -ForegroundColor Green
        & dotnet tool restore | Out-Host
        $layer2 = Invoke-Layer -Name 'jb cleanupcode' -Block {
            Write-Host "`n[layer2] jb cleanupcode (profile: $jbProfile)" -ForegroundColor Green
            if ($targetFiles.Count -gt 0) {
                & dotnet jb cleanupcode $sln --profile=$jbProfile --include=$jbInclude
            } else {
                & dotnet jb cleanupcode $sln --profile=$jbProfile
            }
        }
    } finally {
        Pop-Location
    }
    $layer2 | Add-Member -NotePropertyName profile -NotePropertyValue $jbProfile
}

# Layer 3
Write-Host "`n[layer3] audit" -ForegroundColor Green
$auditScript = Join-Path $scriptDir 'audit.ps1'
$auditArgs = @()
if ($targetFiles) { $auditArgs = $targetFiles }
$shell = if (Get-Command pwsh -ErrorAction SilentlyContinue) { 'pwsh' } else { 'powershell' }
$auditErrFile = [System.IO.Path]::GetTempFileName()
$auditJson = (& $shell -NoProfile -File $auditScript @auditArgs 2>$auditErrFile) -join "`n"
$auditExit = $LASTEXITCODE
$auditStderr = (Get-Content -LiteralPath $auditErrFile -Raw)
Remove-Item -LiteralPath $auditErrFile -ErrorAction SilentlyContinue

# A failed audit must never read as "0 findings": callers treat count 0 as clean.
$findings = @()
$auditError = $null
if ($auditExit -ne 0) {
    $auditError = "audit.ps1 exited $auditExit. $auditStderr".Trim()
} else {
    try {
        $parsed = $auditJson | ConvertFrom-Json
        if ($null -ne $parsed) { $findings = @($parsed) }
    } catch {
        $auditError = "audit.ps1 printed output that is not JSON: $($auditJson.Substring(0, [Math]::Min(200, $auditJson.Length)))"
    }
}

$envelope = [pscustomobject]@{
    layer1 = $layer1
    layer2 = $layer2
    layer3 = [pscustomobject]@{
        findings = $findings
        count    = $(if ($auditError) { $null } else { $findings.Count })
        error    = $auditError
    }
    files  = $targetFiles
}

Write-Host "`n========== CASCADE SUMMARY ==========" -ForegroundColor Cyan
Write-Host ("layer1 dotnet format    : exit={0} ({1} ms)" -f $layer1.exitCode, $layer1.durationMs)
if ($layer2.ran) {
    Write-Host ("layer2 jb cleanupcode   : exit={0} ({1} ms)" -f $layer2.exitCode, $layer2.durationMs)
} else {
    Write-Host ("layer2 jb cleanupcode   : SKIPPED ({0})" -f $layer2.reason) -ForegroundColor Yellow
}
if ($auditError) {
    Write-Host ("layer3 audit            : ERROR {0}" -f $auditError) -ForegroundColor Red
} else {
    Write-Host ("layer3 audit findings   : {0}" -f $findings.Count)
}
Write-Host "=====================================" -ForegroundColor Cyan

$envelope | ConvertTo-Json -Depth 6 -Compress
