
Write-Host "--- Setting up SoX for Gandharwa (Final Fix) ---"
$url = "https://sourceforge.net/projects/sox/files/sox/14.4.2/sox-14.4.2-win32.zip/download"
$zipFile = "$PSScriptRoot\sox.zip"
$extractPath = "$PSScriptRoot\sox_install"

# 0. Clean Setup
Write-Host "Cleaning up old files..."
if (Test-Path $extractPath) { Remove-Item $extractPath -Recurse -Force }

# 1. Download / Verify Loop
while ($true) {
    if (-not (Test-Path $zipFile)) {
        Write-Host "Attempting automatic download..."
        try {
            # Try curl first
            if (Get-Command "curl.exe" -ErrorAction SilentlyContinue) {
                & curl.exe -L -o "$zipFile" "$url"
            } else {
                Invoke-WebRequest -Uri $url -OutFile $zipFile -UserAgent "Mozilla/5.0"
            }
        } catch {
            Write-Warning "Download failed."
        }
    }

    # Validation: Size and Extraction
    if (Test-Path $zipFile) {
        $size = (Get-Item $zipFile).Length
        Write-Host "Checking file... Size: $size bytes"
        
        if ($size -lt 3000000) { # 6MB approx, so <3MB is suspicious
            Write-Warning "File too small (likely corrupt/HTML). Deleting..."
            Remove-Item $zipFile -Force
        } else {
            # Try Extracting
            Write-Host "Extracting..."
            try {
                Expand-Archive -Path $zipFile -DestinationPath $extractPath -Force -ErrorAction Stop
                
                # Check contents
                $items = Get-ChildItem -Path $extractPath -Recurse
                if ($items.Count -gt 0) {
                    Write-Host "Extraction successful!"
                    break # Success break
                } else {
                    Write-Warning "Extraction resulted in empty folder. Zip invalid."
                    Remove-Item $zipFile -Force
                }
            } catch {
                Write-Warning "Extraction failed ($($_.Exception.Message)). Zip invalid."
                Remove-Item $zipFile -Force
            }
        }
    }

    # MANUAL FALLBACK
    Write-Host "`n!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!"
    Write-Host "AUTOMATIC SETUP FAILED (SourceForge blocked the download)."
    Write-Host "YOU MUST DOWNLOAD MANUALLY."
    Write-Host "!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!"
    Write-Host "1. I am opening the browser..."
    Start-Process "https://sourceforge.net/projects/sox/files/sox/14.4.2/sox-14.4.2-win32.zip/download"
    Write-Host "2. Save the file as 'sox.zip' inside THIS folder:"
    Write-Host "   ---> $PSScriptRoot"
    Write-Host "   (Overwrite if asked)"
    Write-Host "3. AFTER you save the file, press ENTER here to continue."
    Write-Host "!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!"
    Read-Host "Paused"
}

# 2. Setup PATH
$soxExe = Get-ChildItem -Path $extractPath -Recurse -Filter "sox.exe" | Select-Object -First 1
if (-not $soxExe) {
    Write-Error "Fatal: sox.exe not found after extraction. Please retry."
    exit 1
}

$soxDir = $soxExe.DirectoryName
Write-Host "Found SoX in: $soxDir"

# Add to PATH (User)
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($userPath -notlike "*$soxDir*") {
    [Environment]::SetEnvironmentVariable("Path", "$userPath;$soxDir", "User")
    Write-Host "SUCCESS: SoX added to environment variables."
} else {
    Write-Host "SoX is already in PATH."
}

Write-Host "---------------------------------------------------"
Write-Host "COMPLETED SUCCESSFULLY"
Write-Host "IMPORTANT: Close this terminal and open a new one."
Write-Host "Then run: python gandharwa_core.py"
Write-Host "---------------------------------------------------"
