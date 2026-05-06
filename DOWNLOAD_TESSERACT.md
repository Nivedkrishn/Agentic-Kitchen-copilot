# Direct Tesseract OCR Download

## 🎯 Quick Fix for Tesseract Installation

Since Chocolatey and PowerShell downloads are failing, here's the direct solution:

### 🔗 Download Tesseract Directly

**Windows 64-bit Installer:**
```
Download Link: https://github.com/UB-Mannheim/tesseract/releases/download/5.3.3/tesseract-ocr-w64-setup-5.3.3.20231001.exe
```

**Windows 32-bit Installer:**
```
Download Link: https://github.com/UB-Mannheim/tesseract/releases/download/5.3.3/tesseract-ocr-w32-setup-5.3.3.20231001.exe
```

### 📋 Installation Steps

1. **Download the installer** using the link above
2. **Run the installer** as Administrator
3. **Choose installation directory** (default is usually fine)
4. **Complete installation**

### 🧪 Verify Installation

After installation, open Command Prompt and run:
```cmd
tesseract --version
```

Should show: `tesseract 5.3.3` or similar

### 🔄 Add to PATH (if needed)

If Tesseract is not automatically added to PATH:
1. Find installation directory (usually: `C:\Program Files\Tesseract-OCR`)
2. Add to System Environment Variables → PATH
3. Restart your development environment

### 🚀 Test Bill Processing

Once installed, restart your backend server and try uploading a bill image. The error should be resolved!

---

**Alternative**: If this doesn't work, you can also try installing Tesseract through conda:
```bash
conda install -c conda-forge tesseract
```
