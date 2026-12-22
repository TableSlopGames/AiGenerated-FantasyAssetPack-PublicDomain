param(
  [Parameter(Mandatory = $true)][string]$Version,      # e.g. v0.1.0
  [Parameter(Mandatory = $true)][string]$Description   # e.g. "Initial asset drop"
)

$ErrorActionPreference = "Stop"

$Repo      = "D:\AiGenerated-FantasyAssetPack-PublicDomain"
$RemoteUrl = "https://TableSlopGames@github.com/TableSlopGames/AiGenerated-FantasyAssetPack-PublicDomain.git"

# Per-repo identity (local to THIS repo only; does not change your global/other account)
$AuthorName  = "TableSlopGames"                 # <-- dev account display name
$AuthorEmail = "https://www.facebook.com/profile.php?id=61590648846396" # <-- dev account email

Set-Location $Repo

# Initialize repo if needed
if (-not (Test-Path ".git")) {
  git init
  git branch -M main
}

# Force commit identity to the dev account (repo-local)
git config user.name  $AuthorName
git config user.email $AuthorEmail

# Force remote to the dev account repo (username in URL selects the right login)
$existingRemote = git remote 2>$null
if ($existingRemote -contains "origin") {
  git remote set-url origin $RemoteUrl
} else {
  git remote add origin $RemoteUrl
}

# Commit
git add -A
git commit -m "${Version}: $Description" -m $Description

# Version tag (annotated)
git tag -a $Version -m "$Version - $Description"

# Push commit + tag (sign in as TableSlopGames if prompted)
git push -u origin HEAD
git push origin $Version

Write-Host ""
Write-Host "Done: pushed $Version as $AuthorName <$AuthorEmail> to $RemoteUrl"