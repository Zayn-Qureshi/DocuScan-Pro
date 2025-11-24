# DocuScan Pro - Web Application

A stunning, modern web application for the Image2Document document cleaning system.

## 🎨 Features

- **Premium Design**: Vibrant gradients, glassmorphism effects, and smooth animations
- **Fully Responsive**: Mobile-first design that works beautifully on all devices
- **Interactive UI**: Drag-and-drop file upload, smooth scrolling, and micro-interactions
- **SEO Optimized**: Semantic HTML5, proper meta tags, and accessibility features
- **Modern Stack**: Pure HTML, CSS, and JavaScript - no framework bloat

## 🚀 Getting Started

1. **Open the webapp**:
   ```bash
   # Simply open index.html in your browser
   # Or use a local server for best experience:
   python -m http.server 8000
   # Then visit: http://localhost:8000
   ```

2. **That's it!** The webapp is a standalone frontend ready to use.

## 📁 Structure

```
webapp/
├── index.html          # Main HTML file with all sections
├── style.css           # Complete design system with premium aesthetics
├── script.js           # Interactive JavaScript functionality
└── assets/
    ├── logo.png        # DocuScan Pro logo
    └── hero.png        # Hero section illustration
```

## 🎯 Sections

1. **Hero**: Eye-catching introduction with CTA buttons
2. **Features**: 6 feature cards showcasing key capabilities
3. **How It Works**: 8-step process timeline
4. **Demo**: Interactive file upload zone
5. **Comparison**: Before/After showcase
6. **About**: Technology stack information
7. **Footer**: Company links and information

## 🔧 Integration with Backend

This is a frontend demo. To integrate with the Python document cleaner:

1. Set up a simple backend API (Flask/FastAPI)
2. Modify `script.js` `handleFileUpload()` function to send files to your API
3. Process files using `document_cleaner.py`
4. Return the cleaned image and PDF to the frontend

Example integration:
```javascript
async function handleFileUpload(file) {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await fetch('/api/process', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  // Display results
}
```

## 🎨 Customization

All design tokens are defined as CSS custom properties in `style.css`:
- Colors: `--color-primary`, `--color-secondary`, etc.
- Spacing: `--spacing-sm`, `--spacing-md`, etc.
- Typography: `--font-size-h1`, `--font-size-body`, etc.

Simply modify these values to customize the entire design!

## 📱 Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## 📄 License

MIT License - Feel free to use and modify!

---

**Made with ❤️ for DocuScan Pro**
