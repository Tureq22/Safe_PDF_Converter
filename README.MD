# 📂 Super Conversor PDF (Multitool)

[🇺🇸 English Version](#-english-version)

---

## 🇺🇸 English Version

A secure, multi-purpose PDF conversion and editing tool built with Python and Streamlit. This application runs entirely in a Docker container and processes files **in-memory**, ensuring that user data is secure and automatically discarded after processing.

### ✨ Features
* **Format Conversion:** Word to PDF, Excel to PDF, PDF to Word, and JPG to PDF.
* **PDF Manipulation:** Merge, Split, Compress, Rotate, and Reorder/Extract specific pages.
* **Auto-ZIP:** Automatically bundles multiple processed files into a single `.zip` archive for easy download.
* **Zero Licensing Costs:** Uses LibreOffice (headless) and Python libraries for document conversion without requiring a Microsoft Office license.
* **Secure by Design:** Files are handled in RAM (`BytesIO`) and temporary directories that are instantly unlinked after generation.

### 🛠️ Technologies
* **Frontend/Backend:** Python 3.9, Streamlit
* **Core Libraries:** `pdf2docx`, `pypdf`, `img2pdf`, `Pillow`
* **System Dependencies:** Docker, LibreOffice, Java (JRE)

### 🚀 How to Run (Docker)
The recommended way to run this application is via Docker to ensure all system dependencies (like LibreOffice) are isolated and working correctly.

1. **Clone the repository:**
   
   git clone https://github.com/Tureq22/Safe_PDF_Converter.git
   cd your-repo-name

2. **Build the Docker Image:**
    docker build -t conversor-pdf

3. **Run the Container:**
    docker run -d -p 8501:8501 --name conversor-pdf

4. **Access the APP:**
    Open your browser and go to http://localhost:8501