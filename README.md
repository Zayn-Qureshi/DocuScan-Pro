# 📄 DocuScan Pro

**Transform your document photos into professional PDFs with AI-powered scanning and enhancement technology.**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

DocuScan Pro is a powerful web application that automatically detects, crops, perspective-corrects, and enhances document photos. It features a complete suite of document processing tools including PDF merging, splitting, batch processing, format conversion, and DOCX to PDF conversion.

![DocuScan Pro Banner](webapp/assets/hero.png)

## ✨ Features

### 🎯 Core Document Processing
- **Smart Edge Detection** - Automatically finds and crops document boundaries using advanced contour detection
- **Perspective Correction** - Fixes skewed and tilted documents with 4-point transformation
- **Shadow Removal** - Eliminates shadows and uneven lighting
- **CLAHE Enhancement** - Adaptive contrast enhancement for crystal-clear text
- **Adaptive Thresholding** - Crisp black & white conversion for varying lighting conditions
- **High-Quality PDFs** - Lossless conversion with 300 DPI quality

### 🛠️ Additional Tools
- **� Merge to PDF** - Combine multiple images into a single PDF
- **✂️ Split PDF** - Extract individual pages from PDFs as images
- **� Batch Process** - Auto-clean multiple documents at once
- **🔄 Convert Format** - Convert between JPG, PNG, and WebP
- **📝 DOCX to PDF** - Convert Word documents to PDF (server-compatible, no MS Office required)

## � Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Zayn-Qureshi/DocuScan-Pro.git
cd DocuScan-Pro
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
python app.py
```

4. **Open in browser**
```
http://localhost:5000
```

## 📦 Dependencies

- **opencv-python** - Computer vision and image processing
- **numpy** - Numerical operations
- **Pillow** - Image manipulation
- **Flask** - Web framework
- **PyPDF2** - PDF operations
- **pdf2image** - PDF to image conversion
- **mammoth** - DOCX to HTML conversion
- **xhtml2pdf** - HTML to PDF rendering

See [requirements.txt](requirements.txt) for complete list.

## 🎨 Technology Stack

### Backend
- **Python 3.8+** - Core language
- **Flask** - RESTful API server
- **OpenCV** - Computer vision algorithms
- **NumPy** - Fast numerical computations

### Frontend
- **HTML5/CSS3** - Modern, responsive UI
- **JavaScript (ES6+)** - Interactive features
- **Phosphor Icons** - Beautiful icon set
- **Google Fonts (Inter)** - Premium typography

## 📖 Usage

### Document Cleaning
1. Click **"Clean Document"** tab
2. Upload a photo of your document
3. Download the enhanced PDF and image

### Merge PDFs
1. Click **"Merge to PDF"** tab
2. Select multiple images
3. Download the combined PDF

### Split PDF
1. Click **"Split PDF"** tab
2. Upload a PDF file
3. Download individual pages as images

### DOCX to PDF
1. Click **"DOCX to PDF"** tab
2. Upload a Word document (.docx or .doc)
3. Download the converted PDF

## 🌐 Deployment

### Deploy to Vercel

1. **Install Vercel CLI**
```bash
npm i -g vercel
```

2. **Deploy**
```bash
vercel
```

The application is fully compatible with serverless deployment platforms like Vercel, Heroku, or Railway.

### Environment Variables
No environment variables required for basic operation.

## 🏗️ Project Structure

```
DocuScan-Pro/
├── app.py                 # Flask backend API
├── document_cleaner.py    # Core image processing logic
├── requirements.txt       # Python dependencies
├── webapp/
│   ├── index.html        # Main HTML page
│   ├── script.js         # Frontend JavaScript
│   ├── style.css         # Styling
│   └── assets/           # Images and icons
├── uploads/              # Temporary upload storage
└── output/               # Processed files
```

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/process` | POST | Clean and enhance a document |
| `/api/merge` | POST | Merge multiple images to PDF |
| `/api/split` | POST | Split PDF into images |
| `/api/batch` | POST | Batch process multiple documents |
| `/api/convert` | POST | Convert image formats |
| `/api/docx-to-pdf` | POST | Convert DOCX to PDF |
| `/api/download/<filename>` | GET | Download processed files |

## 🎯 How It Works

### 8-Step Processing Pipeline

1. **Upload** - User uploads document photo
2. **Edge Detection** - Canny edge detection finds boundaries
3. **Perspective Correction** - 4-point transformation straightens document
4. **Shadow Removal** - Background lighting normalization
5. **Contrast Enhancement** - CLAHE improves text clarity
6. **Adaptive Thresholding** - Creates crisp black & white
7. **Noise Removal** - Morphological operations clean image
8. **PDF Generation** - Lossless conversion to PDF

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍� Author

**Zayn Qureshi**
- GitHub: [@Zayn-Qureshi](https://github.com/Zayn-Qureshi)

## 🙏 Acknowledgments

- OpenCV community for excellent computer vision tools
- Flask team for the lightweight web framework
- All contributors and users of DocuScan Pro

## 📧 Support

For support, email or open an issue on GitHub.

---

**Made with ❤️ for the document digitization community**
