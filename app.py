#!/usr/bin/env python3
"""
DocuScan Pro - Flask Backend API
=================================

REST API for document processing, integrating the frontend with document_cleaner.py

Author: DocuScan Pro Team
License: MIT
"""

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import uuid
from pathlib import Path
from document_cleaner import DocumentCleaner
import traceback
from datetime import datetime
from PyPDF2 import PdfMerger, PdfReader
from pdf2image import convert_from_path
from PIL import Image
import io

# Initialize Flask app
app = Flask(__name__, static_folder='webapp')
CORS(app)  # Enable CORS for frontend access

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'webp', 'docx', 'doc'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Initialize document cleaner
cleaner = DocumentCleaner(output_dir=OUTPUT_FOLDER, save_intermediates=False)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def cleanup_old_files():
    """Clean up files older than 1 hour to prevent disk fill-up"""
    try:
        current_time = datetime.now().timestamp()
        one_hour = 3600
        
        for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
            for file_path in Path(folder).rglob('*'):
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > one_hour:
                        file_path.unlink()
    except Exception as e:
        print(f"Cleanup error: {e}")


@app.route('/')
def index():
    """Serve the main webapp"""
    return send_from_directory('webapp', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Serve static files from webapp directory"""
    return send_from_directory('webapp', path)


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'DocuScan Pro API',
        'version': '1.0.0'
    })


@app.route('/api/process', methods=['POST'])
def process_document():
    """
    Process uploaded document image
    
    Accepts: multipart/form-data with 'file' field
    Returns: JSON with paths to processed image and PDF
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Check if filename is empty
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({
                'error': f'Invalid file type. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Generate unique filename
        unique_id = str(uuid.uuid4())[:8]
        original_extension = file.filename.rsplit('.', 1)[1].lower()
        input_filename = f"{unique_id}_input.{original_extension}"
        input_path = os.path.join(UPLOAD_FOLDER, input_filename)
        
        # Save uploaded file
        file.save(input_path)
        
        # Check file size
        file_size = os.path.getsize(input_path)
        if file_size > MAX_FILE_SIZE:
            os.remove(input_path)
            return jsonify({
                'error': f'File too large. Maximum size is {MAX_FILE_SIZE / (1024*1024):.0f}MB'
            }), 400
        
        # Process the document
        print(f"Processing document: {input_filename}")
        output_name = f"{unique_id}_cleaned"
        
        try:
            image_path, pdf_path = cleaner.process_document(input_path, output_name)
        except Exception as processing_error:
            print(f"Processing error: {processing_error}")
            traceback.print_exc()
            # Clean up input file
            if os.path.exists(input_path):
                os.remove(input_path)
            return jsonify({
                'error': f'Document processing failed: {str(processing_error)}'
            }), 500
        
        # Clean up input file after successful processing
        if os.path.exists(input_path):
            os.remove(input_path)
        
        # Get file sizes
        image_size = os.path.getsize(image_path) if os.path.exists(image_path) else 0
        pdf_size = os.path.getsize(pdf_path) if os.path.exists(pdf_path) else 0
        
        # Return success response with download URLs
        response = {
            'success': True,
            'message': 'Document processed successfully',
            'files': {
                'image': {
                    'url': f'/api/download/{os.path.basename(image_path)}',
                    'filename': os.path.basename(image_path),
                    'size': image_size,
                    'size_formatted': f'{image_size / 1024:.1f} KB'
                },
                'pdf': {
                    'url': f'/api/download/{os.path.basename(pdf_path)}',
                    'filename': os.path.basename(pdf_path),
                    'size': pdf_size,
                    'size_formatted': f'{pdf_size / 1024:.1f} KB'
                }
            },
            'processed_at': datetime.now().isoformat()
        }
        
        print(f"✓ Processing complete: {output_name}")
        return jsonify(response)
    
    except Exception as e:
        print(f"Error in process_document: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    """
    Download processed file (image or PDF)
    
    Args:
        filename: Name of the file to download
    
    Returns: File for download
    """
    try:
        # Secure the filename to prevent directory traversal
        filename = secure_filename(filename)
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        
        # Check if file exists
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        # Determine mimetype
        if filename.endswith('.pdf'):
            mimetype = 'application/pdf'
        elif filename.endswith(('.jpg', '.jpeg')):
            mimetype = 'image/jpeg'
        elif filename.endswith('.png'):
            mimetype = 'image/png'
        else:
            mimetype = 'application/octet-stream'
        
        # Send file
        return send_file(
            file_path,
            mimetype=mimetype,
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        print(f"Error in download_file: {e}")
        return jsonify({'error': f'Download failed: {str(e)}'}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get server statistics"""
    try:
        output_path = Path(OUTPUT_FOLDER)
        upload_path = Path(UPLOAD_FOLDER)
        
        output_files = list(output_path.glob('*'))
        upload_files = list(upload_path.glob('*'))
        
        stats = {
            'output_files': len(output_files),
            'upload_files': len(upload_files),
            'total_size_mb': sum(f.stat().st_size for f in output_files if f.is_file()) / (1024 * 1024)
        }
        
        return jsonify(stats)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/merge', methods=['POST'])
def merge_images_to_pdf():
    """
    Merge multiple images into a single PDF
    
    Accepts: multipart/form-data with multiple 'files' fields
    Returns: JSON with path to merged PDF
    """
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        
        if len(files) < 2:
            return jsonify({'error': 'At least 2 images required for merging'}), 400
        
        # Validate and save files
        temp_paths = []
        for file in files:
            if not allowed_file(file.filename) or file.filename.endswith('.pdf'):
                return jsonify({'error': f'Invalid file: {file.filename}. Only image files allowed'}), 400
            
            unique_id = str(uuid.uuid4())[:8]
            ext = file.filename.rsplit('.', 1)[1].lower()
            temp_path = os.path.join(UPLOAD_FOLDER, f"{unique_id}_temp.{ext}")
            file.save(temp_path)
            temp_paths.append(temp_path)
        
        # Convert images to PDF using img2pdf
        unique_id = str(uuid.uuid4())[:8]
        output_pdf = os.path.join(OUTPUT_FOLDER, f"{unique_id}_merged.pdf")
        
        import img2pdf
        with open(output_pdf, "wb") as f:
            f.write(img2pdf.convert(temp_paths))
        
        # Cleanup temp files
        for path in temp_paths:
            if os.path.exists(path):
                os.remove(path)
        
        pdf_size = os.path.getsize(output_pdf)
        
        return jsonify({
            'success': True,
            'message': f'Successfully merged {len(files)} images into PDF',
            'file': {
                'url': f'/api/download/{os.path.basename(output_pdf)}',
                'filename': os.path.basename(output_pdf),
                'size': pdf_size,
                'size_formatted': f'{pdf_size / 1024:.1f} KB',
                'pages': len(files)
            },
            'processed_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error in merge_images_to_pdf: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Merge failed: {str(e)}'}), 500


@app.route('/api/split', methods=['POST'])
def split_pdf_to_images():
    """
    Split PDF into individual page images
    
    Accepts: multipart/form-data with PDF 'file'
    Returns: JSON with paths to extracted images
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if not file.filename.endswith('.pdf'):
            return jsonify({'error': 'Only PDF files allowed for splitting'}), 400
        
        # Save PDF temporarily
        unique_id = str(uuid.uuid4())[:8]
        pdf_path = os.path.join(UPLOAD_FOLDER, f"{unique_id}_split.pdf")
        file.save(pdf_path)
        
        # Convert PDF pages to images
        images = convert_from_path(pdf_path, dpi=200)
        
        # Save each page as image
        output_files = []
        for i, img in enumerate(images):
            img_filename = f"{unique_id}_page_{i+1}.jpg"
            img_path = os.path.join(OUTPUT_FOLDER, img_filename)
            img.save(img_path, 'JPEG', quality=95)
            
            img_size = os.path.getsize(img_path)
            output_files.append({
                'url': f'/api/download/{img_filename}',
                'filename': img_filename,
                'page': i + 1,
                'size': img_size,
                'size_formatted': f'{img_size / 1024:.1f} KB'
            })
        
        # Cleanup temp PDF
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        
        return jsonify({
            'success': True,
            'message': f'Successfully split PDF into {len(images)} pages',
            'files': output_files,
            'total_pages': len(images),
            'processed_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error in split_pdf_to_images: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Split failed: {str(e)}'}), 500


@app.route('/api/batch', methods=['POST'])
def batch_process():
    """
    Batch process multiple documents
    
    Accepts: multipart/form-data with multiple 'files' fields
    Returns: JSON with paths to all processed files
    """
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        
        if len(files) == 0:
            return jsonify({'error': 'No files to process'}), 400
        
        results = []
        
        for idx, file in enumerate(files):
            try:
                if not allowed_file(file.filename) or file.filename.endswith('.pdf'):
                    results.append({
                        'filename': file.filename,
                        'status': 'skipped',
                        'error': 'Invalid file type'
                    })
                    continue
                
                # Save file
                unique_id = str(uuid.uuid4())[:8]
                ext = file.filename.rsplit('.', 1)[1].lower()
                input_path = os.path.join(UPLOAD_FOLDER, f"{unique_id}_input.{ext}")
                file.save(input_path)
                
                # Process
                output_name = f"{unique_id}_cleaned"
                image_path, pdf_path = cleaner.process_document(input_path, output_name)
                
                # Cleanup input
                if os.path.exists(input_path):
                    os.remove(input_path)
                
                img_size = os.path.getsize(image_path)
                pdf_size = os.path.getsize(pdf_path)
                
                results.append({
                    'filename': file.filename,
                    'status': 'success',
                    'files': {
                        'image': {
                            'url': f'/api/download/{os.path.basename(image_path)}',
                            'filename': os.path.basename(image_path),
                            'size_formatted': f'{img_size / 1024:.1f} KB'
                        },
                        'pdf': {
                            'url': f'/api/download/{os.path.basename(pdf_path)}',
                            'filename': os.path.basename(pdf_path),
                            'size_formatted': f'{pdf_size / 1024:.1f} KB'
                        }
                    }
                })
                
            except Exception as file_error:
                results.append({
                    'filename': file.filename,
                    'status': 'failed',
                    'error': str(file_error)
                })
        
        success_count = sum(1 for r in results if r['status'] == 'success')
        
        return jsonify({
            'success': True,
            'message': f'Processed {success_count} of {len(files)} files',
            'results': results,
            'total_files': len(files),
            'successful': success_count,
            'processed_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error in batch_process: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Batch processing failed: {str(e)}'}), 500


@app.route('/api/docx-to-pdf', methods=['POST'])
def docx_to_pdf():
    """
    Convert DOCX file to PDF
    
    Accepts: multipart/form-data with DOCX/DOC 'file'
    Returns: JSON with path to converted PDF
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if not file.filename.lower().endswith(('.docx', '.doc')):
            return jsonify({'error': 'Only DOCX and DOC files allowed'}), 400
        
        # Save uploaded file
        unique_id = str(uuid.uuid4())[:8]
        original_name = os.path.splitext(file.filename)[0]
        ext = file.filename.rsplit('.', 1)[1].lower()
        input_path = os.path.join(UPLOAD_FOLDER, f"{unique_id}_input.{ext}")
        file.save(input_path)
        
        # Convert to PDF using Server-Compatible Pipeline (No MS Word required)
        # 1. Convert DOCX to HTML using mammoth
        import mammoth
        from xhtml2pdf import pisa
        
        # Use original name in output
        safe_name = "".join([c for c in original_name if c.isalpha() or c.isdigit() or c==' ' or c=='_']).rstrip()
        output_filename = f"{safe_name}_converted_{unique_id}.pdf"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        # Step 1: DOCX -> HTML
        with open(input_path, "rb") as docx_file:
            result = mammoth.convert_to_html(docx_file)
            html_content = result.value
            messages = result.messages # Warnings
            
        # Add basic styling to HTML for better PDF rendering
        styled_html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Helvetica, sans-serif; font-size: 12pt; line-height: 1.5; }}
                p {{ margin-bottom: 10px; }}
                h1 {{ font-size: 24pt; font-weight: bold; margin-bottom: 20px; }}
                h2 {{ font-size: 18pt; font-weight: bold; margin-bottom: 15px; }}
                h3 {{ font-size: 14pt; font-weight: bold; margin-bottom: 10px; }}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """
            
        # Step 2: HTML -> PDF
        with open(output_path, "wb") as pdf_file:
            pisa_status = pisa.CreatePDF(styled_html, dest=pdf_file)
            
        if pisa_status.err:
            raise Exception("PDF generation failed")
            
        # Cleanup input
        if os.path.exists(input_path):
            os.remove(input_path)
        
        file_size = os.path.getsize(output_path)
        
        return jsonify({
            'success': True,
            'message': 'Successfully converted DOCX to PDF',
            'file': {
                'url': f'/api/download/{output_filename}',
                'filename': output_filename,
                'size': file_size,
                'size_formatted': f'{file_size / 1024:.1f} KB'
            },
            'processed_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error in docx_to_pdf: {e}")
        traceback.print_exc()
        return jsonify({'error': f'DOCX conversion failed: {str(e)}'}), 500


@app.route('/api/convert', methods=['POST'])
def convert_format():
    """
    Convert image between formats
    
    Accepts: multipart/form-data with 'file' and 'format' (jpg, png, webp)
    Returns: JSON with path to converted image
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        target_format = request.form.get('format', 'jpg').lower()
        
        if target_format not in ['jpg', 'png', 'webp']:
            return jsonify({'error': 'Invalid format. Use: jpg, png, or webp'}), 400
        
        # Save uploaded file
        unique_id = str(uuid.uuid4())[:8]
        ext = file.filename.rsplit('.', 1)[1].lower()
        input_path = os.path.join(UPLOAD_FOLDER, f"{unique_id}_input.{ext}")
        file.save(input_path)
        
        # Open and convert
        img = Image.open(input_path)
        
        # Convert to RGB if needed for JPG
        if target_format == 'jpg' and img.mode in ('RGBA', 'LA', 'P'):
            rgb_img = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
            img = rgb_img
        
        # Save in new format
        output_filename = f"{unique_id}_converted.{target_format}"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        if target_format == 'jpg':
            img.save(output_path, 'JPEG', quality=95)
        elif target_format == 'png':
            img.save(output_path, 'PNG', optimize=True)
        elif target_format == 'webp':
            img.save(output_path, 'WEBP', quality=95)
        
        # Cleanup input
        if os.path.exists(input_path):
            os.remove(input_path)
        
        file_size = os.path.getsize(output_path)
        
        return jsonify({
            'success': True,
            'message': f'Successfully converted to {target_format.upper()}',
            'file': {
                'url': f'/api/download/{output_filename}',
                'filename': output_filename,
                'format': target_format,
                'size': file_size,
                'size_formatted': f'{file_size / 1024:.1f} KB'
            },
            'processed_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error in convert_format: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Conversion failed: {str(e)}'}), 500


# Error handlers
@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("=" * 70)
    print("DocuScan Pro - Backend API Server")
    print("=" * 70)
    print("Starting server...")
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"Output folder: {OUTPUT_FOLDER}")
    print(f"Allowed extensions: {', '.join(ALLOWED_EXTENSIONS)}")
    print(f"Max file size: {MAX_FILE_SIZE / (1024*1024):.0f}MB")
    print("-" * 70)
    print("API Endpoints:")
    print("  GET  /                      - Serve webapp")
    print("  GET  /api/health            - Health check")
    print("  POST /api/process           - Process single document")
    print("  POST /api/merge             - Merge images to PDF")
    print("  POST /api/split             - Split PDF to images")
    print("  POST /api/batch             - Batch process documents")
    print("  POST /api/convert           - Convert image formats")
    print("  POST /api/docx-to-pdf       - Convert DOCX to PDF")
    print("  GET  /api/download/<file>   - Download file")
    print("  GET  /api/stats             - Server statistics")
    print("-" * 70)
    print("Server running at: http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("=" * 70)
    
    # Clean up old files on startup
    cleanup_old_files()
    
    # Run the app
    app.run(host='0.0.0.0', port=5000, debug=True)
