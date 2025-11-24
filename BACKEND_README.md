# DocuScan Pro - Backend API Documentation

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Backend Server
```bash
python app.py
```

The server will start at `http://localhost:5000`

### 3. Open the Webapp
Open your browser and navigate to:
```
http://localhost:5000
```

The Flask server serves both the API and the static webapp files!

---

## 📡 API Endpoints

### Health Check
```
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "DocuScan Pro API",
  "version": "1.0.0"
}
```

### Process Document
```
POST /api/process
```

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (image file)

**Accepted Formats:** JPG, JPEG, PNG  
**Max File Size:** 10MB

**Success Response:**
```json
{
  "success": true,
  "message": "Document processed successfully",
  "files": {
    "image": {
      "url": "/api/download/abc123_cleaned.jpg",
      "filename": "abc123_cleaned.jpg",
      "size": 245760,
      "size_formatted": "240.0 KB"
    },
    "pdf": {
      "url": "/api/download/abc123_cleaned.pdf",
      "filename": "abc123_cleaned.pdf",
      "size": 189440,
      "size_formatted": "185.0 KB"
    }
  },
  "processed_at": "2025-11-23T19:00:00.000Z"
}
```

**Error Response:**
```json
{
  "error": "Error message description"
}
```

### Download File
```
GET /api/download/<filename>
```

**Parameters:**
- `filename`: Name of the processed file

**Response:** File download (image or PDF)

### Server Statistics
```
GET /api/stats
```

**Response:**
```json
{
  "output_files": 10,
  "upload_files": 2,
  "total_size_mb": 5.3
}
```

---

## 🏗️ Architecture

```
┌─────────────────┐
│  Frontend       │
│  (webapp/)      │
│  HTML/CSS/JS    │
└────────┬────────┘
         │
         │ HTTP/Fetch API
         ▼
┌─────────────────┐
│  Flask Server   │
│  (app.py)       │
│  - CORS enabled │
│  - File upload  │
│  - Processing   │
└────────┬────────┘
         │
         │ Integration
         ▼
┌─────────────────┐
│ Document        │
│ Cleaner         │
│ (document_      │
│  cleaner.py)    │
└─────────────────┘
```

---

## 📁 Directory Structure

```
Image2Document/
├── app.py                  # Flask backend API
├── document_cleaner.py     # Core processing logic
├── requirements.txt        # Python dependencies
├── uploads/               # Temporary upload storage (auto-created)
├── output/                # Processed files (auto-created)
└── webapp/                # Frontend files
    ├── index.html
    ├── style.css
    ├── script.js
    └── assets/
        ├── logo.png
        └── hero.png
```

---

## 🔧 Configuration

### Environment Variables (Optional)
Create a `.env` file for custom configuration:

```env
FLASK_PORT=5000
UPLOAD_FOLDER=uploads
OUTPUT_FOLDER=output
MAX_FILE_SIZE_MB=10
```

### CORS Settings
By default, CORS is enabled for all origins. To restrict:

```python
# In app.py
CORS(app, resources={r"/api/*": {"origins": "http://localhost:3000"}})
```

---

## 🛠️ Development

### Debug Mode
Debug mode is enabled by default for development:
```python
app.run(debug=True)
```

Disable for production:
```python
app.run(debug=False)
```

### File Cleanup
The server automatically cleans up files older than 1 hour to prevent disk fill-up. Adjust in `cleanup_old_files()` function.

---

## 🧪 Testing the API

### Using curl
```bash
# Health check
curl http://localhost:5000/api/health

# Process document
curl -X POST -F "file=@test.jpg" http://localhost:5000/api/process

# Download file
curl -O http://localhost:5000/api/download/abc123_cleaned.pdf
```

### Using Python
```python
import requests

# Process document
with open('test.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/api/process',
        files={'file': f}
    )
    
result = response.json()
print(result)

# Download PDF
pdf_url = f"http://localhost:5000{result['files']['pdf']['url']}"
pdf_response = requests.get(pdf_url)

with open('output.pdf', 'wb') as f:
    f.write(pdf_response.content)
```

---

## 🚀 Deployment

### Production Considerations

1. **Use a Production WSGI Server:**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Set up HTTPS** with a reverse proxy (nginx/Apache)

3. **Disable Debug Mode:**
   ```python
   app.run(debug=False)
   ```

4. **Configure File Upload Limits** in your web server

5. **Set up File Storage:**
   - Use cloud storage (S3, GCS) for production
   - Implement proper file cleanup policies

6. **Add Authentication** if needed

---

## ⚠️ Error Handling

The API returns appropriate HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid file, missing file, etc.)
- `404` - Not Found
- `500` - Internal Server Error

All error responses include a descriptive message:
```json
{
  "error": "Descriptive error message"
}
```

---

## 📊 Performance

- **Processing Time:** ~2-5 seconds per document (depends on image size)
- **Concurrent Requests:** Limited by Flask development server (use Gunicorn for production)
- **Memory Usage:** Scales with image size (~2-3x image size during processing)

---

## 🔒 Security Notes

1. **File Validation:** Only JPG and PNG files accepted
2. **File Size Limit:** 10MB maximum
3. **Filename Sanitization:** Using `secure_filename()` from Werkzeug
4. **Automatic Cleanup:** Files older than 1 hour are removed
5. **No File Execution:** Only image processing, no script execution

---

## 📝 License

MIT License - Feel free to use and modify!

---

## 🆘 Troubleshooting

### Server won't start
- Check if port 5000 is already in use
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### File upload fails
- Check file size (max 10MB)
- Ensure file format is JPG or PNG
- Verify server is running

### Processing fails
- Check server console for error messages
- Ensure document has clear edges for detection
- Try a different image

### CORS errors
- Ensure Flask-CORS is installed
- Check browser console for specific CORS errors
- Verify API URL in frontend matches server URL

---

**Ready to transform documents! 🎉**
