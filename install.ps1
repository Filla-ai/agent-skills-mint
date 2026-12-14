# ==============================================================================
# install.ps1 - Installasjon av Agent Skills for Windows 11
# ==============================================================================

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillsSrc = Join-Path $ScriptDir "skills"
$PluginsSrc = Join-Path $ScriptDir "plugins"

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "🚀 INSTALLERER AGENT SKILLS FOR WINDOWS 11 (Antigravity & Hermes)" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan

$TargetAgents = Join-Path $HOME ".agents\skills"
$TargetHermes = Join-Path $HOME ".hermes\skills"
$TargetGemini = Join-Path $HOME ".gemini\config\skills"
$TargetPlugins = Join-Path $HOME ".gemini\config\plugins"

New-Item -ItemType Directory -Path $TargetAgents, $TargetHermes, $TargetGemini, $TargetPlugins -Force | Out-Null

# Kopier skills
Get-ChildItem -Path $SkillsSrc -Directory | ForEach-Object {
    $dst1 = Join-Path $TargetAgents $_.Name
    $dst2 = Join-Path $TargetHermes $_.Name
    $dst3 = Join-Path $TargetGemini $_.Name
    Copy-Item -Path $_.FullName -Destination $dst1 -Recurse -Force
    Copy-Item -Path $_.FullName -Destination $dst2 -Recurse -Force
    Copy-Item -Path $_.FullName -Destination $dst3 -Recurse -Force
}
Write-Host "✅ Kopierte alle skills til .agents, .hermes og .gemini" -ForegroundColor Green

# Kopier plugins
if (Test-Path $PluginsSrc) {
    Copy-Item -Path "$PluginsSrc\*" -Destination $TargetPlugins -Recurse -Force
    Write-Host "✅ Kopierte plugins til $TargetPlugins" -ForegroundColor Green
}

& python (Join-Path $ScriptDir "verify_installation.py")
Write-Host "🎉 INSTALLASJON FULLFØRT PÅ WINDOWS!" -ForegroundColor Green
