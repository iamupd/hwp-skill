# rhwp-skill installer (Windows PowerShell).
# One-liner:
#   iwr -useb https://raw.githubusercontent.com/iamupd/rhwp-skill/main/install.ps1 | iex

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding           = [System.Text.Encoding]::UTF8

$RepoUrl     = if ($env:RHWP_SKILL_REPO) { $env:RHWP_SKILL_REPO } else { 'https://github.com/iamupd/rhwp-skill.git' }
$InstallDir  = if ($env:RHWP_SKILL_DIR)  { $env:RHWP_SKILL_DIR }  else { Join-Path $HOME '.rhwp-skill' }
$ClaudeDir   = Join-Path $HOME '.claude\skills\rhwp'
$CursorDir   = Join-Path $HOME '.cursor\rules'
$ReinstallOnly = ($args -contains '--reinstall-only')

function Log($msg)  { Write-Host "[rhwp-skill] $msg" }
function Fail($msg) { Write-Error "[rhwp-skill][error] $msg"; exit 1 }
function Need($cmd) {
  if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { Fail "missing required tool: $cmd" }
}

Need git
Need node
Need python

if (-not $ReinstallOnly) {
  if (Test-Path (Join-Path $InstallDir '.git')) {
    Log "updating $InstallDir"
    git -C $InstallDir pull --ff-only
  } else {
    Log "cloning into $InstallDir"
    git clone --depth=1 $RepoUrl $InstallDir
  }

  Log 'installing Node dependencies (@rhwp/core, sharp)'
  Push-Location $InstallDir
  npm ci --omit=dev --no-fund --no-audit
  Pop-Location

  Log 'installing Python dependencies (lxml, markdown-it-py)'
  python -m pip install --upgrade --quiet -e $InstallDir
  if ($LASTEXITCODE -ne 0) {
    python -m pip install --upgrade --quiet --user -e $InstallDir
  }
}

Log "placing Claude skill at $ClaudeDir"
New-Item -ItemType Directory -Force -Path (Split-Path $ClaudeDir -Parent) | Out-Null
if (Test-Path $ClaudeDir) { Remove-Item -Recurse -Force $ClaudeDir }
Copy-Item -Recurse (Join-Path $InstallDir 'skill') $ClaudeDir

if (Test-Path (Join-Path $HOME '.cursor')) {
  Log "placing Cursor rule at $CursorDir\rhwp.mdc"
  New-Item -ItemType Directory -Force -Path $CursorDir | Out-Null
  Copy-Item -Force (Join-Path $InstallDir 'adapters\cursor\rhwp.mdc') (Join-Path $CursorDir 'rhwp.mdc')
} else {
  Log 'cursor not detected — skipping .cursor/rules placement'
}

Log 'running smoke test'
$env:PYTHONIOENCODING = 'utf-8'
python (Join-Path $InstallDir 'skill\scripts\to_markdown.py') `
  (Join-Path $InstallDir 'skill\evals\fixtures\sample.hwpx') | Out-Null

Log "done. installed at $InstallDir"
Log "  Claude skill: $ClaudeDir"
Log "  update later: cd $InstallDir; git pull; powershell -File install.ps1 --reinstall-only"
