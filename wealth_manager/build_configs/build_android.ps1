# WealthFlow Android Build Automator
# This script generates a secure upload keystore and automates compiling your Python app into an AAB for the Play Store or an APK for testing.

$ErrorActionPreference = "Stop"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "      WealthFlow Android Build Engine     " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# 1. Check for keytool (Java JDK)
try {
    Get-Command keytool -ErrorAction Stop | Out-Null
} catch {
    Write-Warning "Java Development Kit (JDK) 'keytool' not found on PATH."
    Write-Host "To generate signing keys and compile Android bundles, please install Java JDK 17+ and add it to your System environment variables." -ForegroundColor Yellow
    Exit 1
}

# 2. Check for Flet CLI
try {
    Get-Command flet -ErrorAction Stop | Out-Null
} catch {
    Write-Warning "Flet CLI not found on PATH."
    Write-Host "Please ensure you have activated your Python environment and installed flet using: pip install flet" -ForegroundColor Yellow
    Exit 1
}

$keystoreFile = "upload-keystore.jks"
$keystorePath = Join-Path (Get-Location) $keystoreFile

# 3. Handle Keystore Generation
if (-not (Test-Path $keystorePath)) {
    Write-Host "`n[!] Release Keystore not found. Creating a new one..." -ForegroundColor Magenta
    
    $storepass = Read-Host -Prompt "Enter a strong password for your Keystore (min 6 characters)"
    if ($storepass.Length -lt 6) {
        Write-Error "Password must be at least 6 characters long."
        Exit 1
    }
    
    $keypass = Read-Host -Prompt "Enter a strong password for the key alias [Default: same as keystore]"
    if ($keypass -eq "") {
        $keypass = $storepass
    }
    
    $dname = "CN=WealthFlow User, OU=Finance, O=WealthFlow, L=Global, S=Global, C=US"
    
    Write-Host "`nGenerating secure keystore: $keystoreFile..." -ForegroundColor Cyan
    & keytool -genkey -v -keystore $keystoreFile -storetype JKS -keyalg RSA -keysize 2048 -validity 10000 -alias upload -storepass $storepass -keypass $keypass -dname $dname
    
    Write-Host "`n[+] Keystore successfully generated at: $keystorePath" -ForegroundColor Green
    Write-Host "IMPORTANT: Securely back up this keystore file and write down your passwords. Committing this file to public version control is highly discouraged!" -ForegroundColor Yellow
} else {
    Write-Host "`n[+] Existing Keystore detected: $keystoreFile" -ForegroundColor Green
    $storepass = Read-Host -Prompt "Enter your Keystore Password to authorize build"
    $keypass = Read-Host -Prompt "Enter Key Alias Password [Press Enter if same as keystore]"
    if ($keypass -eq "") {
        $keypass = $storepass
    }
}

# 4. Prompt for Build Type
Write-Host "`nChoose build target:" -ForegroundColor Cyan
Write-Host "1) Android App Bundle (AAB - Required for Google Play Store)"
Write-Host "2) Android Package (APK - Ideal for manual sideloading / local testing)"
$choice = Read-Host -Prompt "Select option (1 or 2)"

$buildCmd = ""
if ($choice -eq "1") {
    Write-Host "`nCompiling Android App Bundle (AAB) for Production release..." -ForegroundColor Magenta
    & flet build aab --android-signing-key-store $keystorePath --android-signing-key-alias upload --android-signing-key-store-password $storepass --android-signing-key-password $keypass
    Write-Host "`n[+] Build complete! Your AAB is located inside the build/android directory." -ForegroundColor Green
    Write-Host "You are ready to upload this file to the Google Play Developer Console!" -ForegroundColor Green
} elseif ($choice -eq "2") {
    Write-Host "`nCompiling testing APK..." -ForegroundColor Magenta
    & flet build apk --android-signing-key-store $keystorePath --android-signing-key-alias upload --android-signing-key-store-password $storepass --android-signing-key-password $keypass
    Write-Host "`n[+] Build complete! Your testing APK is located inside the build/android directory." -ForegroundColor Green
    Write-Host "You can transfer this APK directly to your Android device to install and test!" -ForegroundColor Green
} else {
    Write-Error "Invalid choice selection."
    Exit 1
}
