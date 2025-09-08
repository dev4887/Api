# ATS Resume Converter & Analyzer

A modern Node.js web application that helps job seekers convert their resumes to ATS-friendly format and provides detailed ATS scoring and recommendations.

## Features

- **Resume Upload**: Support for PDF, DOC, DOCX, and TXT files
- **ATS Score Analysis**: Get a comprehensive score out of 100 based on ATS compatibility
- **Keyword Analysis**: Identify technical skills, soft skills, experience keywords, and education terms
- **Improvement Suggestions**: Receive personalized feedback to enhance your resume
- **ATS-Friendly Guide**: Detailed recommendations for creating ATS-compatible resumes
- **Modern UI**: Beautiful, responsive design with drag-and-drop functionality
- **Real-time Results**: Instant analysis with animated score display

## Technology Stack

- **Backend**: Node.js with Express.js
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **File Processing**: 
  - PDF parsing with `pdf-parse`
  - Word document processing with `mammoth`
- **File Upload**: Multer for handling multipart/form-data
- **Styling**: Modern CSS with gradients, animations, and responsive design

## Installation

1. Clone or download this repository
2. Navigate to the project directory
3. Install dependencies:
```bash
npm install
```

## Usage

1. Start the server:
```bash
npm start
```

2. For development with auto-reload:
```bash
npm run dev
```

3. Open your browser and navigate to:
```
http://localhost:3000
```

4. Upload your resume and get instant ATS analysis!

## How It Works

### ATS Scoring Algorithm

The application analyzes resumes based on multiple criteria:

- **Keywords (40 points)**: Technical skills, soft skills, experience terms, education keywords
- **Contact Information (16 points)**: Email, phone, LinkedIn, GitHub profiles
- **Formatting (15 points)**: Proper sections, bullet points, structure
- **Content Quality**: Keyword density and relevance

### Supported File Formats

- **PDF**: Extracted using pdf-parse library
- **DOC/DOCX**: Processed using mammoth library
- **TXT**: Plain text files

### ATS Recommendations

The system provides comprehensive guidelines including:

- Contact information best practices
- Formatting guidelines for ATS compatibility
- Keyword optimization strategies
- Section structure recommendations
- Experience description tips

## File Structure

```
ats-resume-converter/
├── server.js              # Main server file
├── package.json           # Dependencies and scripts
├── README.md             # This file
├── public/               # Frontend files
│   ├── index.html        # Main HTML page
│   ├── styles.css        # Styling and animations
│   └── script.js         # Client-side JavaScript
└── uploads/              # Temporary file storage (auto-created)
```

## API Endpoints

### POST /upload-resume
Upload and analyze a resume file.

**Request**: Multipart form data with 'resume' file field
**Response**: JSON with analysis results

```json
{
  "success": true,
  "originalText": "Resume content preview...",
  "analysis": {
    "score": 85,
    "feedback": ["suggestion1", "suggestion2"],
    "foundKeywords": {
      "technical": ["javascript", "react"],
      "soft_skills": ["leadership"],
      "experience": ["developed", "managed"],
      "education": ["bachelor", "university"]
    },
    "analysis": {
      "totalWords": 250,
      "hasContact": true,
      "hasProperFormat": true,
      "keywordDensity": "3.20"
    }
  },
  "recommendations": "Detailed ATS guide..."
}
```

## Customization

### Adding Keywords
Modify the `ATS_KEYWORDS` object in `server.js` to add industry-specific keywords:

```javascript
const ATS_KEYWORDS = {
  technical: ['your', 'keywords', 'here'],
  // ... other categories
};
```

### Adjusting Scoring
Update the scoring logic in the `analyzeATSScore` function to customize point allocation.

### UI Customization
Modify `styles.css` to change colors, fonts, and layout to match your brand.

## Browser Support

- Chrome (recommended)
- Firefox
- Safari
- Edge

## Security Features

- File type validation
- File size limits (5MB)
- Temporary file cleanup
- Input sanitization

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - feel free to use this project for personal or commercial purposes.

## Support

For issues or questions, please create an issue in the repository or contact the developer.

---

Built with ❤️ using Node.js and modern web technologies.