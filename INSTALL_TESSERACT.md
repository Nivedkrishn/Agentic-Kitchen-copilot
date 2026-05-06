# Installing Tesseract OCR for Bill Processing

## 🎯 What You Need
Tesseract OCR engine is required for processing bill images and extracting text. The Python `pytesseract` package is installed, but the underlying Tesseract OCR engine needs to be installed separately.

## 🔧 Installation Options

### Option 1: Install with Chocolatey (Recommended for Windows)
```powershell
# Install Chocolatey (if not already installed)
Set-ExecutionPolicy Bypass -Scope Process -Force
iwr -exchocolatey.https://api.chocolatey.org/install.ps1
Invoke-Expression (Install-Package -Name chocolatey)

# Install Tesseract OCR
choco install tesseract
```

### Option 2: Manual Installation
1. Download Tesseract installer from: https://github.com/UB-Mannheim/tesseract/releases
2. Download the latest `tesseract-ocr-w64-setup-5.x.x.exe` file
3. Run the installer
4. Add Tesseract to your system PATH

### Option 3: Using Conda (if you have it)
```bash
conda install -c conda-forge tesseract
```

## 🧪 Verify Installation
After installation, verify it's working:

```powershell
# Test Tesseract installation
tesseract --version

# Should show something like:
tesseract 5.3.3
```

## 🔄 Update System PATH
Add Tesseract installation directory to your system PATH:
- Windows: `C:\Program Files\Tesseract-OCR` (or wherever you installed it)
- Add to System Environment Variables → PATH

## 🚀 After Installation
1. Restart your development environment
2. Restart the backend server: `python app.py`
3. Try uploading a bill image again

The bill processing should now work correctly and extract items from your uploaded images!

## 🐛 Troubleshooting
If you still get the error:
1. Make sure Tesseract is in your PATH: `echo %PATH%`
2. Check if tesseract.exe is in the installation directory
3. Try running `tesseract --version` in PowerShell
4. Restart your IDE/terminal after installation
