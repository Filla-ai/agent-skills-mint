<#
.SYNOPSIS
    Skanner filer eller mapper for API-nøkler, passord, tokens, private nøkler og innloggingsdetaljer
    før publisering til GitHub eller internett.

.DESCRIPTION
    Returnerer exit code 0 hvis alt er rent, 1 hvis hemmeligheter/sensitive filer ble funnet,
    og 2 ved feil i parametere. Maskerer ALLTID funn i utskriften slik at rå nøkler aldri lekkes.

.PARAMETER Path
    Fil eller mappe som skal skannes. Standard er gjeldende mappe.

.PARAMETER GitStaged
    Hvis satt, skannes kun staged filer i Git-repoet på -Path.

.PARAMETER Redact
    Hvis satt, erstattes funn i tekstfiler med trygge <SENSURERT_...>-plassholdere.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$Path = ".",

    [switch]$GitStaged,

    [switch]$Redact
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $Path)) {
    Write-Error "Finner ikke stien: $Path"
    exit 2
}

$resolvedRoot = (Resolve-Path -LiteralPath $Path).Path

# Mapper og filtyper som hoppes over ved tekstskanning
$ignoredDirs = @(
    ".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache",
    "dist", "build", "bin", "obj", ".next", ".nuxt", ".cache"
)

$binaryExtensions = @(
    ".exe", ".dll", ".so", ".dylib", ".bin", ".pdb", ".lib", ".obj",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico", ".tiff", ".psd",
    ".mp4", ".mov", ".mkv", ".avi", ".webm", ".mp3", ".wav", ".ogg", ".flac", ".m4a",
    ".zip", ".7z", ".rar", ".tar", ".gz", ".bz2", ".xz",
    ".pdf", ".woff", ".woff2", ".ttf", ".otf", ".eot", ".sqlite", ".db", ".pyc", ".pth", ".safetensors", ".onnx"
)

# Sensitive filnavn som aldri bør publiseres direkte
$blockedFilePatterns = @(
    '^\.env($|\.(?!example$|sample$|template$|dist$).+)',
    '^github-config\.json$',
    '^credentials\.json$',
    '^secrets\.(json|ya?ml|toml|ini|txt)$',
    '^service[-_]?account.*\.json$',
    '^id_(rsa|dsa|ecdsa|ed25519)$',
    '\.(pem|key|p12|pfx|jks|keystore)$',
    '^\.netrc$',
    '^\.pypirc$'
)

# Verdi-mønstre som er trygge plassholdere (ignoreres for å unngå falske positiver)
$placeholderPattern = '(?i)^(<[^>]+>|\$\{?[A-Z0-9_]+\}?|YOUR_[A-Z0-9_]+|DIN_[A-Z0-9_]+|PLACEHOLDER|EXAMPLE|CHANGEME|REPLACE_ME|SENSURERT|REDACTED|DUMMY|TEST_ONLY|xxxx+|\*+|\.\.\.)$'

# Deteksjonsregler: navn, regex, erstatning ved -Redact
$rules = @(
    @{
        Name        = "Privat nøkkel (PEM/SSH/PGP)"
        Pattern     = '-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----'
        Replacement = '<SENSURERT_PRIVAT_NOKKEL>'
        GroupIndex  = 0
    },
    @{
        Name        = "OpenAI API-nøkkel"
        Pattern     = '\bsk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_\-]{20,}\b'
        Replacement = '<SENSURERT_OPENAI_API_NOKKEL>'
        GroupIndex  = 0
    },
    @{
        Name        = "Anthropic API-nøkkel"
        Pattern     = '\bsk-ant-[A-Za-z0-9_\-]{20,}\b'
        Replacement = '<SENSURERT_ANTHROPIC_API_NOKKEL>'
        GroupIndex  = 0
    },
    @{
        Name        = "Google / Gemini API-nøkkel"
        Pattern     = '\bAIza[0-9A-Za-z_\-]{30,45}\b'
        Replacement = '<SENSURERT_GOOGLE_API_NOKKEL>'
        GroupIndex  = 0
    },
    @{
        Name        = "GitHub Token"
        Pattern     = '\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b'
        Replacement = '<SENSURERT_GITHUB_TOKEN>'
        GroupIndex  = 0
    },
    @{
        Name        = "AWS Access Key ID"
        Pattern     = '\b(?:AKIA|ASIA)[0-9A-Z]{16}\b'
        Replacement = '<SENSURERT_AWS_ACCESS_KEY>'
        GroupIndex  = 0
    },
    @{
        Name        = "HuggingFace Token"
        Pattern     = '\bhf_[A-Za-z0-9]{20,}\b'
        Replacement = '<SENSURERT_HF_TOKEN>'
        GroupIndex  = 0
    },
    @{
        Name        = "Stripe Live/Restricted Key"
        Pattern     = '\b(?:sk|rk)_live_[0-9A-Za-z]{16,}\b'
        Replacement = '<SENSURERT_STRIPE_NOKKEL>'
        GroupIndex  = 0
    },
    @{
        Name        = "Slack Token"
        Pattern     = '\bxox[baprs]-[0-9A-Za-z\-]{10,}\b'
        Replacement = '<SENSURERT_SLACK_TOKEN>'
        GroupIndex  = 0
    },
    @{
        Name        = "Discord Webhook URL"
        Pattern     = 'https://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/webhooks/[0-9]+/[A-Za-z0-9_\-]+'
        Replacement = '<SENSURERT_DISCORD_WEBHOOK>'
        GroupIndex  = 0
    },
    @{
        Name        = "Telegram Bot Token"
        Pattern     = '\b[0-9]{8,10}:[A-Za-z0-9_\-]{35}\b'
        Replacement = '<SENSURERT_TELEGRAM_TOKEN>'
        GroupIndex  = 0
    },
    @{
        Name        = "JWT Token"
        Pattern     = '\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b'
        Replacement = '<SENSURERT_JWT_TOKEN>'
        GroupIndex  = 0
    },
    @{
        Name        = "Authorization Header (Bearer/Basic)"
        Pattern     = '(?i)(Authorization\s*[:=]\s*["'']?(?:Bearer|Basic)\s+)([A-Za-z0-9_\-\.=+/]{12,})'
        Replacement = '$1<SENSURERT_AUTH_TOKEN>'
        GroupIndex  = 2
    },
    @{
        Name        = "URL med innloggingsdetaljer (user:pass@host)"
        Pattern     = '(?i)\b((?:https?|ftps?|postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|amqp|smtp)://[^/\s:@"'']+:)([^/\s@"'']{4,})(@)'
        Replacement = '$1<SENSURERT_PASSORD>$3'
        GroupIndex  = 2
    },
    @{
        Name        = "Hardkodet passord / hemmelighet / API-nøkkel"
        Pattern     = '(?i)((?:api[_-]?key|apikey|access[_-]?token|refresh[_-]?token|auth[_-]?token|client[_-]?secret|private[_-]?key|secret[_-]?key|aws[_-]?secret[_-]?access[_-]?key|password|passwd|pwd|passord|hemlighet|hemmelighet|_authToken)\s*["'']?\s*[:=]\s*["''])([^"'']{6,})(["''])'
        Replacement = '$1<SENSURERT_HEMMELIGHET>$3'
        GroupIndex  = 2
    },
    @{
        Name        = "Hardkodet nøkkel/passord (uten anførselstegn, f.eks. .env/ini)"
        Pattern     = '(?im)^(\s*(?:export\s+)?(?:[A-Z0-9_]*(?:API_KEY|SECRET|TOKEN|PASSWORD|PASSWD|PWD|PASSORD|PRIVATE_KEY)[A-Z0-9_]*)\s*=\s*)([^\s#"'']{8,})'
        Replacement = '$1<SENSURERT_HEMMELIGHET>'
        GroupIndex  = 2
    }
)

function Mask-Secret {
    param([string]$Value)
    if ([string]::IsNullOrEmpty($Value)) { return "****" }
    if ($Value.Length -le 8) { return "****" }
    return $Value.Substring(0, 4) + "...****"
}

function Test-IsPlaceholder {
    param([string]$Value)
    if ([string]::IsNullOrWhiteSpace($Value)) { return $true }
    $trimmed = $Value.Trim()
    if ($trimmed -match $placeholderPattern) { return $true }
    if ($trimmed -match '(?i)SENSURERT|REDACTED') { return $true }
    return $false
}

function Get-TargetFiles {
    param([string]$RootPath, [bool]$UseGitStaged)

    if ($UseGitStaged) {
        $gitOutput = & git -C $RootPath diff --cached --name-only --diff-filter=ACMR 2>&1
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Klarte ikke å lese staged Git-filer fra '$RootPath': $gitOutput"
            exit 2
        }
        $files = @()
        foreach ($rel in $gitOutput) {
            if (-not [string]::IsNullOrWhiteSpace($rel)) {
                $full = Join-Path $RootPath $rel
                if (Test-Path -LiteralPath $full -PathType Leaf) {
                    $files += Get-Item -LiteralPath $full
                }
            }
        }
        return $files
    }

    $item = Get-Item -LiteralPath $RootPath
    if (-not $item.PSIsContainer) {
        return @($item)
    }

    $result = New-Object System.Collections.Generic.List[System.IO.FileInfo]
    $queue = New-Object System.Collections.Generic.Queue[System.IO.DirectoryInfo]
    $queue.Enqueue($item)

    while ($queue.Count -gt 0) {
        $dir = $queue.Dequeue()
        try {
            foreach ($sub in $dir.GetDirectories()) {
                if ($ignoredDirs -notcontains $sub.Name) {
                    $queue.Enqueue($sub)
                }
            }
            foreach ($file in $dir.GetFiles()) {
                $result.Add($file)
            }
        } catch {
            # Hopp over mapper uten lesetilgang
        }
    }
    return $result
}

$filesToScan = @(Get-TargetFiles -RootPath $resolvedRoot -UseGitStaged:$GitStaged)
$findings = New-Object System.Collections.Generic.List[object]
$redactedFiles = New-Object System.Collections.Generic.List[string]

foreach ($file in $filesToScan) {
    $fileName = $file.Name
    $ext = $file.Extension.ToLowerInvariant()

    # 1. Sjekk om selve filnavnet er en sensitiv konfigurasjons-/nøkkelfil
    foreach ($bp in $blockedFilePatterns) {
        if ($fileName -imatch $bp) {
            $findings.Add([PSCustomObject]@{
                File     = $file.FullName
                Line     = 0
                Category = "Sensitiv fil (bør ekskluderes/.gitignore)"
                Masked   = $fileName
            })
            break
        }
    }

    # Hopp over binærfiler og svært store filer (> 5 MB)
    if ($binaryExtensions -contains $ext) { continue }
    if ($file.Length -gt 5MB) { continue }

    $lines = $null
    try {
        $lines = Get-Content -LiteralPath $file.FullName -Encoding UTF8 -ErrorAction Stop
    } catch {
        continue
    }

    if ($null -eq $lines) { continue }
    if ($lines -is [string]) { $lines = @($lines) }

    $fileModified = $false
    $newLines = New-Object System.Collections.Generic.List[string]

    for ($i = 0; $i -lt $lines.Count; $i++) {
        $lineText = $lines[$i]
        $updatedLine = $lineText

        foreach ($rule in $rules) {
            $matches = [regex]::Matches($updatedLine, $rule.Pattern)
            foreach ($m in $matches) {
                $secretVal = if ($rule.GroupIndex -gt 0 -and $m.Groups.Count -gt $rule.GroupIndex) {
                    $m.Groups[$rule.GroupIndex].Value
                } else {
                    $m.Value
                }

                if (Test-IsPlaceholder -Value $secretVal) { continue }

                $findings.Add([PSCustomObject]@{
                    File     = $file.FullName
                    Line     = ($i + 1)
                    Category = $rule.Name
                    Masked   = (Mask-Secret -Value $secretVal)
                })
            }

            if ($Redact -and $matches.Count -gt 0) {
                $candidate = [regex]::Replace($updatedLine, $rule.Pattern, {
                    param($match)
                    $val = if ($rule.GroupIndex -gt 0 -and $match.Groups.Count -gt $rule.GroupIndex) {
                        $match.Groups[$rule.GroupIndex].Value
                    } else {
                        $match.Value
                    }
                    if (Test-IsPlaceholder -Value $val) {
                        return $match.Value
                    }
                    return $match.Result($rule.Replacement)
                })
                if ($candidate -ne $updatedLine) {
                    $updatedLine = $candidate
                    $fileModified = $true
                }
            }
        }

        $newLines.Add($updatedLine)
    }

    if ($Redact -and $fileModified) {
        [System.IO.File]::WriteAllLines($file.FullName, $newLines, (New-Object System.Text.UTF8Encoding($false)))
        $redactedFiles.Add($file.FullName)
    }
}

Write-Output ("Skannet {0} fil(er) i: {1}" -f $filesToScan.Count, $resolvedRoot)

if ($findings.Count -eq 0) {
    Write-Output "OK: Ingen API-nøkler, passord eller sensitive filer funnet."
    exit 0
}

Write-Output ("ADVARSEL: Fant {0} mulig(e) hemmelighet(er) eller sensitiv(e) fil(er):" -f $findings.Count)
foreach ($f in $findings) {
    $loc = if ($f.Line -gt 0) { "$($f.File):$($f.Line)" } else { $f.File }
    Write-Output ("  - [{0}] {1}  (maskert: {2})" -f $f.Category, $loc, $f.Masked)
}

if ($Redact -and $redactedFiles.Count -gt 0) {
    Write-Output ("Sensurerte {0} fil(er) med plassholdere. Kjør skanneren på nytt uten -Redact for å bekrefte 0 funn." -f $redactedFiles.Count)
}

exit 1
