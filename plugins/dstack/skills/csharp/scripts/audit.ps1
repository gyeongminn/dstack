<#
.SYNOPSIS
  Regex-based audit for C# rules that dotnet format / jb cleanupcode cannot fix.

.DESCRIPTION
  Emits machine-parseable JSON to stdout: an array of {file, line, rule, snippet}.
  Designed so the calling LLM never has to re-read the source file.

.PARAMETER Files
  One or more *.cs paths. If omitted, falls back to `git status` modified C# files
  in the current working directory.

.OUTPUTS
  JSON array on stdout. Empty array `[]` means clean.

.NOTES
  Rules:
    1. guard-clause-no-unwrap     - if(cond){ return|continue|break|throw ...; } block form should be one-liner without braces.
    2. async-void-non-handler     - async void method whose signature is not (object sender, *EventArgs ...).
    3. underscore-field           - private/protected/internal field starting with `_`.
    4. acronym-3plus-allcaps      - identifier containing an all-caps acronym of 3+ letters (ROI, XML, JSON). Two-letter
                                    acronyms (UI, ID, IO) and ALL_UPPER constants (MAX_COUNT) pass, per the Hard Rules.
#>

[CmdletBinding()]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Files
)

$ErrorActionPreference = 'Stop'

if (-not $Files -or $Files.Count -eq 0) {
    $Files = (git status --porcelain 2>$null) `
        | Where-Object { $_ -match '\.cs$' } `
        | ForEach-Object { ($_ -replace '^...').Trim('"') }
}

$Files = $Files | Where-Object { $_ -and (Test-Path -LiteralPath $_) -and ($_ -like '*.cs') }

$findings = New-Object System.Collections.Generic.List[object]

$reGuardBlock = [regex]'(?m)^[ \t]*if[ \t]*\((?<cond>[^\r\n]+?)\)[ \t]*\r?\n?[ \t]*\{[ \t]*\r?\n[ \t]*(?<stmt>return\b[^;]*;|continue\s*;|break\s*;|throw\b[^;]*;)[ \t]*\r?\n[ \t]*\}'
$reGuardSameLine = [regex]'(?m)^[ \t]*if[ \t]*\((?<cond>[^\r\n]+?)\)[ \t]*\{[ \t]*(?<stmt>return\b[^;]*;|continue\s*;|break\s*;|throw\b[^;]*;)[ \t]*\}'
$reAsyncVoid = [regex]'(?m)^(?<lead>[ \t]*(?:public|private|protected|internal|static|sealed|virtual|override|new|partial|async|\s)+)\s*void\s+(?<name>\w+)\s*\((?<params>[^)]*)\)'
$reUnderscoreField = [regex]'(?m)^[ \t]*(?:\[[^\]]+\][ \t]*)*(?:public|private|protected|internal)\s+(?:readonly\s+|static\s+|volatile\s+|const\s+)*[\w<>\?,\[\]\s]+?\s+_(?<field>\w+)\s*[;=]'
$reIdentifierAcronym = [regex]'\b\w*[A-Z]{3,}\w*\b'
$reAllUpperConstant = [regex]'^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*$'

function Get-LineNumber {
    param([string]$Text, [int]$Index)
    return ([regex]::Matches($Text.Substring(0, $Index), "`n")).Count + 1
}

function Test-EventHandlerSignature {
    param([string]$Params)
    # Accepts `object? sender` and qualified or generic args such as System.EventArgs and RoutedPropertyChangedEventArgs<T>.
    return $Params -match '\bobject\??\s+\w+\s*,\s*[\w.]*EventArgs\b'
}

function Test-AcronymViolation {
    param([string]$Identifier)
    if ($reAllUpperConstant.IsMatch($Identifier)) { return $false }
    foreach ($m in [regex]::Matches($Identifier, '[A-Z]{2,}')) {
        $length = $m.Length
        # In "UIElement" the last capital of the run starts the next word, so the acronym is "UI".
        $next = $m.Index + $m.Length
        if ($next -lt $Identifier.Length -and [char]::IsLower($Identifier[$next])) { $length-- }
        if ($length -ge 3) { return $true }
    }
    return $false
}

foreach ($file in $Files) {
    $abs = (Resolve-Path -LiteralPath $file).Path
    $content = Get-Content -LiteralPath $abs -Raw
    if (-not $content) { continue }

    foreach ($m in $reGuardBlock.Matches($content)) {
        $line = Get-LineNumber -Text $content -Index $m.Index
        $findings.Add([pscustomobject]@{
            file    = $abs
            line    = $line
            rule    = 'guard-clause-no-unwrap'
            snippet = $m.Value.Trim()
        })
    }
    foreach ($m in $reGuardSameLine.Matches($content)) {
        $line = Get-LineNumber -Text $content -Index $m.Index
        $findings.Add([pscustomobject]@{
            file    = $abs
            line    = $line
            rule    = 'guard-clause-no-unwrap'
            snippet = $m.Value.Trim()
        })
    }

    foreach ($m in $reAsyncVoid.Matches($content)) {
        if ($m.Groups['lead'].Value -notmatch '\basync\b') { continue }
        $params = $m.Groups['params'].Value
        if (Test-EventHandlerSignature -Params $params) { continue }
        $line = Get-LineNumber -Text $content -Index $m.Index
        $findings.Add([pscustomobject]@{
            file    = $abs
            line    = $line
            rule    = 'async-void-non-handler'
            snippet = ($m.Value -replace '\s+', ' ').Trim()
        })
    }

    foreach ($m in $reUnderscoreField.Matches($content)) {
        $line = Get-LineNumber -Text $content -Index $m.Index
        $findings.Add([pscustomobject]@{
            file    = $abs
            line    = $line
            rule    = 'underscore-field'
            snippet = $m.Value.Trim()
        })
    }

    $stripped = [regex]::Replace($content, '"(?:[^"\\]|\\.)*"', '""')
    $stripped = [regex]::Replace($stripped, '//[^\r\n]*', '')
    $stripped = [regex]::Replace($stripped, '/\*[\s\S]*?\*/', '')
    $seen = @{}
    foreach ($m in $reIdentifierAcronym.Matches($stripped)) {
        $id = $m.Value
        if (-not (Test-AcronymViolation -Identifier $id)) { continue }
        if ($seen.ContainsKey($id)) { continue }
        $seen[$id] = $true
        $line = Get-LineNumber -Text $stripped -Index $m.Index
        $findings.Add([pscustomobject]@{
            file    = $abs
            line    = $line
            rule    = 'acronym-3plus-allcaps'
            snippet = $id
        })
    }
}

if ($findings.Count -eq 0) {
    Write-Output '[]'
} else {
    $findings | ConvertTo-Json -Depth 4 -Compress
}
