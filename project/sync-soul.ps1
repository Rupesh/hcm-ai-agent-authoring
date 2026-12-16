param([switch]$Check, [string]$SessionDigest)
if ($PSBoundParameters.ContainsKey('SessionDigest') -and
    (!$Check -or $SessionDigest -notmatch '^[0-9a-fA-F]{64}$')) {
    throw 'SessionDigest requires -Check and a SHA-256 value'
}
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$utf = [Text.UTF8Encoding]::new($false,$true)
$source = Join-Path $root 'SOUL.md'
$guide = [IO.File]::ReadAllText($source,$utf)
$start = '<!-- BEGIN GENERATED SOUL.md -->'
$end = '<!-- END GENERATED SOUL.md -->'
if ($guide -notmatch '(?m)^Version: \d+\.\d+' -or
    !$guide.Contains('## Terminology') -or $guide.Contains($start) -or $guide.Contains($end)) {
    throw 'Unexpected SOUL.md format'
}
$hash = [Security.Cryptography.SHA256]::Create()
try {
    $digest = [BitConverter]::ToString($hash.ComputeHash($utf.GetBytes($guide))).Replace('-','').ToLowerInvariant()
} finally { $hash.Dispose() }
$targets = @((Join-Path $root 'AGENTS.md'))
$parentGuide = Join-Path (Split-Path $root) 'AGENTS.md'
if ([IO.File]::Exists($parentGuide) -and
    [IO.File]::ReadAllText($parentGuide,$utf).Contains('`hcm-ai-agent-authoring` child. Apply the embedded SOUL.md')) {
    $targets += $parentGuide
}
foreach ($file in $targets) {
    $old = [IO.File]::ReadAllText($file,$utf)
    $i = $old.IndexOf($start)
    $j = $old.IndexOf($end)
    if ($i -lt 0 -and $j -lt 0) {
        if (!$old.Contains('embedded SOUL.md')) { throw "Unconfigured target $file" }
        $oldBlock = $old.TrimEnd() + "`n`n"
        $tail = "`n"
    } else {
        if ($i -lt 0 -or $j -lt $i -or $old.LastIndexOf($start) -ne $i -or $old.LastIndexOf($end) -ne $j) {
            throw "Invalid markers in $file"
        }
        $oldBlock = $old.Substring(0,$i)
        $tail = $old.Substring($j+$end.Length)
    }
    $new = $oldBlock + $start + "`n" + $guide.Replace("`r`n","`n").TrimEnd([char[]]"`n") + "`n" + $end + $tail
    if ($utf.GetByteCount($new) -gt 32768) { throw "Startup limit exceeded in $file" }
    if ($old -ceq $new) { continue }
    if ($Check) { throw "Stale guide in $file" }
    $tmp = "$file.$PID.tmp"
    try {
        [IO.File]::WriteAllText($tmp,$new,$utf)
        if ([IO.File]::ReadAllText($file,$utf) -cne $old) { throw "Concurrent edit in $file" }
        [IO.File]::Replace($tmp,$file,"$tmp.bak")
        [IO.File]::Delete("$tmp.bak")
    } finally { [IO.File]::Delete($tmp) }
}

if ($Check) {
    if ([IO.File]::ReadAllText($source,$utf) -cne $guide) { throw 'Guide changed during inspection' }
    if ($SessionDigest -and $SessionDigest -ne $digest) {
        throw 'Session guide is stale. Read the current guide and resolve any conflict before continuing.'
    }
    [PSCustomObject]@{ guideSha256 = $digest; synchronized = $true } | ConvertTo-Json -Compress
}
