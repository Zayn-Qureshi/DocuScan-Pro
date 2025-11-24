// ================================
// DocuScan Pro - Interactive JavaScript
// ================================

// === DOM Elements ===
const navbar = document.getElementById('navbar');
const mobileMenuToggle = document.getElementById('mobileMenuToggle');
const navLinks = document.getElementById('navLinks');
const uploadZone = document.getElementById('uploadZone');
const fileInput = document.getElementById('fileInput');
const processingMessage = document.getElementById('processingMessage');
const resultMessage = document.getElementById('resultMessage');

// === Navbar Scroll Effect ===
window.addEventListener('scroll', () => {
  if (window.scrollY > 50) {
    navbar.classList.add('scrolled');
  } else {
    navbar.classList.remove('scrolled');
  }
});

// === Mobile Menu Toggle ===
mobileMenuToggle.addEventListener('click', () => {
  navLinks.classList.toggle('active');

  // Animate toggle button
  if (navLinks.classList.contains('active')) {
    mobileMenuToggle.textContent = '✕';
  } else {
    mobileMenuToggle.textContent = '☰';
  }
});

// Close mobile menu when clicking a link
document.querySelectorAll('.nav-links a').forEach(link => {
  link.addEventListener('click', () => {
    navLinks.classList.remove('active');
    mobileMenuToggle.textContent = '☰';
  });
});

// === Smooth Scroll ===
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
  anchor.addEventListener('click', function (e) {
    e.preventDefault();
    const target = document.querySelector(this.getAttribute('href'));

    if (target) {
      const offsetTop = target.offsetTop - 80; // Account for navbar height
      window.scrollTo({
        top: offsetTop,
        behavior: 'smooth'
      });
    }
  });
});

// === Intersection Observer for Fade-in Animations ===
const observerOptions = {
  threshold: 0.1,
  rootMargin: '0px 0px -100px 0px'
};

const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      observer.unobserve(entry.target); // Only animate once
    }
  });
}, observerOptions);

// Observe all fade-in elements
document.querySelectorAll('.fade-in').forEach(element => {
  observer.observe(element);
});

// === Feature Selection & State ===
let currentFeature = 'clean'; // clean, merge, split, batch, convert
const tabBtns = document.querySelectorAll('.tab-btn');
const convertOptions = document.getElementById('convertOptions');
const uploadText = document.getElementById('uploadText');
const uploadSubtext = document.getElementById('uploadSubtext');

// Tab Switching Logic
tabBtns.forEach(btn => {
  btn.addEventListener('click', () => {
    // Update active state
    tabBtns.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');

    // Update current feature
    currentFeature = btn.dataset.tab;

    // Update UI based on feature
    updateUIForFeature(currentFeature);
  });
});

function updateUIForFeature(feature) {
  // Reset UI elements
  convertOptions.style.display = 'none';
  fileInput.value = '';
  resultMessage.style.display = 'none';

  // Update text and inputs based on feature
  switch (feature) {
    case 'clean':
      uploadText.textContent = 'Drop your document photo here';
      uploadSubtext.textContent = 'or click to browse • Supports JPG, PNG • Max 10MB';
      fileInput.accept = 'image/*';
      fileInput.multiple = false;
      break;

    case 'merge':
      uploadText.textContent = 'Drop multiple images to merge';
      uploadSubtext.textContent = 'Select 2+ images • Supports JPG, PNG • Max 10MB each';
      fileInput.accept = 'image/*';
      fileInput.multiple = true;
      break;

    case 'split':
      uploadText.textContent = 'Drop PDF to split';
      uploadSubtext.textContent = 'Extract pages as images • Supports PDF • Max 10MB';
      fileInput.accept = '.pdf';
      fileInput.multiple = false;
      break;

    case 'batch':
      uploadText.textContent = 'Drop multiple documents to process';
      uploadSubtext.textContent = 'Auto-clean multiple files • Supports JPG, PNG • Max 10MB each';
      fileInput.accept = 'image/*';
      fileInput.multiple = true;
      break;

    case 'convert':
      uploadText.textContent = 'Drop image to convert';
      uploadSubtext.textContent = 'Convert format • Supports JPG, PNG, WebP • Max 10MB';
      fileInput.accept = 'image/*';
      fileInput.multiple = false;
      convertOptions.style.display = 'flex';
      break;

    case 'docx':
      uploadText.textContent = 'Drop Word document to convert';
      uploadSubtext.textContent = 'Convert to PDF • Supports DOCX, DOC • Max 10MB';
      fileInput.accept = '.docx,.doc';
      fileInput.multiple = false;
      break;
  }
}

// === File Upload Functionality ===

// Click to upload
uploadZone.addEventListener('click', () => {
  fileInput.click();
});

// Drag and drop
uploadZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  uploadZone.classList.add('dragover');
});

uploadZone.addEventListener('dragleave', () => {
  uploadZone.classList.remove('dragover');
});

uploadZone.addEventListener('drop', (e) => {
  e.preventDefault();
  uploadZone.classList.remove('dragover');

  const files = e.dataTransfer.files;
  if (files.length > 0) {
    handleFiles(files);
  }
});

// File input change
fileInput.addEventListener('change', (e) => {
  if (e.target.files.length > 0) {
    handleFiles(e.target.files);
  }
});

// Handle file upload (Single file wrapper)
async function handleFileUpload(file) {
  handleFiles([file]);
}

// Main File Handler
async function handleFiles(files) {
  // Validation
  if (currentFeature === 'merge' && files.length < 2) {
    alert('Please select at least 2 images to merge.');
    return;
  }

  // Show processing UI
  processingMessage.style.display = 'block';
  resultMessage.style.display = 'none';
  uploadZone.style.opacity = '0.5';

  // Animate progress bar
  const progressFill = document.querySelector('.progress-fill');
  progressFill.style.width = '0%';
  setTimeout(() => progressFill.style.width = '90%', 100);

  try {
    const formData = new FormData();

    // Append files based on feature
    if (currentFeature === 'clean' || currentFeature === 'split' || currentFeature === 'convert' || currentFeature === 'docx') {
      formData.append('file', files[0]);
    } else {
      for (let i = 0; i < files.length; i++) {
        formData.append('files', files[i]);
      }
    }

    // Append extra options
    if (currentFeature === 'convert') {
      const format = document.getElementById('convertFormat').value;
      formData.append('format', format);
    }

    // Determine API endpoint
    let endpoint = '/api/process';
    if (currentFeature === 'docx') {
      endpoint = '/api/docx-to-pdf';
    } else if (currentFeature !== 'clean') {
      endpoint = `/api/${currentFeature}`;
    }

    // Send request
    const startTime = Date.now();
    const response = await fetch(`http://localhost:5000${endpoint}`, {
      method: 'POST',
      body: formData
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'Processing failed');
    }

    // Minimum delay for UX
    const elapsedTime = Date.now() - startTime;
    if (elapsedTime < 1000) {
      await new Promise(resolve => setTimeout(resolve, 1000 - elapsedTime));
    }

    progressFill.style.width = '100%';

    // Show results
    displayResults(data);

  } catch (error) {
    console.error('Error:', error);
    alert(`Error: ${error.message}`);
    processingMessage.style.display = 'none';
    uploadZone.style.opacity = '1';
  }
}

function displayResults(data) {
  processingMessage.style.display = 'none';
  uploadZone.style.opacity = '1';
  resultMessage.style.display = 'block';

  let html = `<p style="font-size: 1.25rem; color: var(--color-secondary); margin-bottom: 1.5rem;">✅ ${data.message}</p>`;

  // Generate download buttons based on response structure
  html += '<div style="display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap;">';

  if (data.file) {
    // Single file result (merge, convert)
    const file = data.file;
    const icon = file.filename.endsWith('.pdf') ? '📄' : '🖼️';

    html += `
      <a href="http://localhost:5000${file.url}" 
         download="${file.filename}"
         class="btn btn-primary" 
         style="display: flex; align-items: center; gap: 0.5rem;">
         ${icon} Download Result <span style="font-size: 0.8em; opacity: 0.8;">(${file.size_formatted})</span>
      </a>`;
  } else if (data.files && !Array.isArray(data.files)) {
    // Clean result (image + pdf)
    Object.keys(data.files).forEach(key => {
      const file = data.files[key];
      const icon = file.filename.endsWith('.pdf') ? '📄' : '🖼️';
      const label = key.charAt(0).toUpperCase() + key.slice(1);

      html += `
        <a href="http://localhost:5000${file.url}" 
           download="${file.filename}"
           class="btn btn-primary" 
           style="display: flex; align-items: center; gap: 0.5rem;">
           ${icon} Download ${label} <span style="font-size: 0.8em; opacity: 0.8;">(${file.size_formatted})</span>
        </a>`;
    });
  } else if (data.files && Array.isArray(data.files)) {
    // Array result (split)
    html += `<p style="width: 100%; margin-bottom: 1rem;">Extracted ${data.files.length} pages:</p>`;
    data.files.forEach(file => {
      html += `
        <a href="http://localhost:5000${file.url}" 
           download="${file.filename}"
           class="btn btn-secondary" 
           style="font-size: 0.9rem;">
           Page ${file.page} (${file.size_formatted})
        </a>`;
    });
  } else if (data.results) {
    // Batch result
    const successCount = data.results.filter(r => r.status === 'success').length;
    html += `<p style="width: 100%; margin-bottom: 1rem;">Successfully processed ${successCount} files:</p>`;

    data.results.forEach(res => {
      if (res.status === 'success') {
        html += `
          <div style="width: 100%; margin-bottom: 0.5rem; padding: 0.5rem; background: rgba(255,255,255,0.05); border-radius: 0.5rem; display: flex; justify-content: space-between; align-items: center;">
            <span>${res.filename}</span>
            <div style="display: flex; gap: 0.5rem;">
              <a href="http://localhost:5000${res.files.image.url}" download class="btn btn-secondary" style="padding: 0.25rem 0.5rem; font-size: 0.8rem;">Image</a>
              <a href="http://localhost:5000${res.files.pdf.url}" download class="btn btn-secondary" style="padding: 0.25rem 0.5rem; font-size: 0.8rem;">PDF</a>
            </div>
          </div>`;
      }
    });
  }

  html += '</div>';

  // Add "Process Another" button
  html += `
    <button onclick="location.reload()" class="btn btn-secondary" style="margin-top: 2rem;">
      🔄 Process Another Document
    </button>
  `;

  resultMessage.innerHTML = html;

  // Scroll to results
  resultMessage.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// === Feature Cards Hover Effect ===
document.querySelectorAll('.feature-card').forEach(card => {
  card.addEventListener('mouseenter', function () {
    this.style.transform = 'translateY(-10px) scale(1.02)';
  });

  card.addEventListener('mouseleave', function () {
    this.style.transform = 'translateY(-10px)';
  });
});

// === Button Ripple Effect ===
document.querySelectorAll('.btn').forEach(button => {
  button.addEventListener('click', function (e) {
    const ripple = document.createElement('span');
    const rect = this.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const x = e.clientX - rect.left - size / 2;
    const y = e.clientY - rect.top - size / 2;

    ripple.style.width = ripple.style.height = size + 'px';
    ripple.style.left = x + 'px';
    ripple.style.top = y + 'px';
    ripple.classList.add('ripple');

    this.appendChild(ripple);

    setTimeout(() => {
      ripple.remove();
    }, 600);
  });
});

// === Keyboard Navigation ===
document.addEventListener('keydown', (e) => {
  // ESC to close mobile menu
  if (e.key === 'Escape' && navLinks.classList.contains('active')) {
    navLinks.classList.remove('active');
    mobileMenuToggle.textContent = '☰';
  }
});

// === Performance: Lazy Load Images ===
if ('loading' in HTMLImageElement.prototype) {
  const images = document.querySelectorAll('img[loading="lazy"]');
  images.forEach(img => {
    img.src = img.dataset.src;
  });
} else {
  // Fallback for browsers that don't support lazy loading
  const script = document.createElement('script');
  script.src = 'https://cdnjs.cloudflare.com/ajax/libs/lazysizes/5.3.2/lazysizes.min.js';
  document.body.appendChild(script);
}

// === Initialize ===
console.log('🚀 DocuScan Pro initialized');
console.log('📄 Ready to transform your documents!');

// Add initial animations
window.addEventListener('load', () => {
  document.body.style.opacity = '1';
});
