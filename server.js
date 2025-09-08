const express = require('express');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const cors = require('cors');
const bodyParser = require('body-parser');
const pdfParse = require('pdf-parse');
const mammoth = require('mammoth');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));
app.use(express.static('public'));

// Configure multer for file uploads
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = 'uploads/';
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir, { recursive: true });
    }
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    cb(null, Date.now() + '-' + file.originalname);
  }
});

const upload = multer({
  storage: storage,
  fileFilter: (req, file, cb) => {
    const allowedTypes = /pdf|doc|docx|txt/;
    const extname = allowedTypes.test(path.extname(file.originalname).toLowerCase());
    const mimetype = allowedTypes.test(file.mimetype);
    
    if (mimetype && extname) {
      return cb(null, true);
    } else {
      cb(new Error('Only PDF, DOC, DOCX, and TXT files are allowed'));
    }
  },
  limits: { fileSize: 5 * 1024 * 1024 } // 5MB limit
});

// ATS Keywords and scoring criteria
const ATS_KEYWORDS = {
  technical: [
    'javascript', 'python', 'java', 'react', 'node.js', 'html', 'css', 'sql', 
    'git', 'docker', 'kubernetes', 'aws', 'azure', 'mongodb', 'postgresql',
    'typescript', 'angular', 'vue', 'express', 'django', 'flask', 'spring'
  ],
  soft_skills: [
    'leadership', 'communication', 'teamwork', 'problem solving', 'analytical',
    'project management', 'collaboration', 'adaptability', 'creativity', 'initiative'
  ],
  experience: [
    'experience', 'years', 'developed', 'implemented', 'managed', 'led', 'created',
    'designed', 'optimized', 'improved', 'achieved', 'delivered', 'coordinated'
  ],
  education: [
    'bachelor', 'master', 'degree', 'university', 'college', 'certification',
    'course', 'training', 'diploma', 'phd', 'mba'
  ]
};

// Function to extract text from different file types
async function extractTextFromFile(filePath, mimetype) {
  try {
    if (mimetype === 'application/pdf') {
      const dataBuffer = fs.readFileSync(filePath);
      const data = await pdfParse(dataBuffer);
      return data.text;
    } else if (mimetype.includes('word') || mimetype.includes('document')) {
      const result = await mammoth.extractRawText({ path: filePath });
      return result.value;
    } else if (mimetype === 'text/plain') {
      return fs.readFileSync(filePath, 'utf8');
    }
    throw new Error('Unsupported file type');
  } catch (error) {
    throw new Error(`Error extracting text: ${error.message}`);
  }
}

// Function to analyze ATS score
function analyzeATSScore(text) {
  const lowerText = text.toLowerCase();
  const words = lowerText.split(/\s+/);
  const totalWords = words.length;
  
  let score = 0;
  let feedback = [];
  let foundKeywords = {
    technical: [],
    soft_skills: [],
    experience: [],
    education: []
  };

  // Check for keywords in each category
  Object.keys(ATS_KEYWORDS).forEach(category => {
    ATS_KEYWORDS[category].forEach(keyword => {
      if (lowerText.includes(keyword.toLowerCase())) {
        foundKeywords[category].push(keyword);
        score += 2; // 2 points per keyword
      }
    });
  });

  // Additional scoring criteria
  const hasEmail = /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b/.test(text);
  const hasPhone = /(\+?\d{1,4}[-.\s]?)?\(?\d{1,3}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}/.test(text);
  const hasLinkedIn = /linkedin/i.test(text);
  const hasGitHub = /github/i.test(text);
  
  if (hasEmail) score += 5;
  if (hasPhone) score += 5;
  if (hasLinkedIn) score += 3;
  if (hasGitHub) score += 3;

  // Format analysis
  const hasBulletPoints = /[•·▪▫◦‣⁃]|\n\s*[-*+]|\n\s*\d+\./.test(text);
  const hasProperSections = /experience|education|skills|summary|objective/i.test(text);
  
  if (hasBulletPoints) score += 5;
  if (hasProperSections) score += 10;

  // Generate feedback
  if (!hasEmail) feedback.push("Add a professional email address");
  if (!hasPhone) feedback.push("Include a phone number");
  if (!hasLinkedIn) feedback.push("Add your LinkedIn profile URL");
  if (!hasGitHub && foundKeywords.technical.length > 0) feedback.push("Consider adding your GitHub profile for technical roles");
  if (!hasBulletPoints) feedback.push("Use bullet points to improve readability");
  if (!hasProperSections) feedback.push("Include clear sections like Experience, Education, and Skills");
  
  if (foundKeywords.technical.length < 3) feedback.push("Add more relevant technical skills");
  if (foundKeywords.soft_skills.length < 2) feedback.push("Include soft skills relevant to the position");
  if (foundKeywords.experience.length < 3) feedback.push("Use more action verbs to describe your experience");

  // Calculate final score (out of 100)
  const maxScore = 100;
  const finalScore = Math.min(score, maxScore);

  return {
    score: finalScore,
    feedback: feedback,
    foundKeywords: foundKeywords,
    analysis: {
      totalWords: totalWords,
      hasContact: hasEmail && hasPhone,
      hasProperFormat: hasBulletPoints && hasProperSections,
      keywordDensity: (Object.values(foundKeywords).flat().length / totalWords * 100).toFixed(2)
    }
  };
}

// Function to generate ATS-friendly resume suggestions
function generateATSRecommendations(originalText, analysis) {
  let recommendations = [];
  
  recommendations.push("# ATS-Friendly Resume Recommendations\n");
  
  // Contact information
  recommendations.push("## Contact Information");
  recommendations.push("- Place contact information at the top of your resume");
  recommendations.push("- Use a standard format: Name, Phone, Email, LinkedIn, Location");
  recommendations.push("- Avoid headers/footers as ATS systems may not read them\n");
  
  // Formatting
  recommendations.push("## Formatting Guidelines");
  recommendations.push("- Use standard fonts (Arial, Calibri, Times New Roman)");
  recommendations.push("- Keep font size between 10-12 points");
  recommendations.push("- Use bullet points for easy scanning");
  recommendations.push("- Avoid images, graphics, or complex formatting");
  recommendations.push("- Save as both PDF and Word document\n");
  
  // Keywords
  recommendations.push("## Keyword Optimization");
  recommendations.push("- Include relevant keywords from the job description");
  recommendations.push("- Use industry-specific terminology");
  recommendations.push("- Include both acronyms and full terms (e.g., 'AI' and 'Artificial Intelligence')");
  
  if (analysis.foundKeywords.technical.length > 0) {
    recommendations.push(`- Technical skills found: ${analysis.foundKeywords.technical.join(', ')}`);
  }
  
  recommendations.push("\n## Section Structure");
  recommendations.push("1. **Professional Summary** - 2-3 lines highlighting key qualifications");
  recommendations.push("2. **Core Competencies/Skills** - Bullet points of relevant skills");
  recommendations.push("3. **Professional Experience** - Use reverse chronological order");
  recommendations.push("4. **Education** - Include degree, institution, graduation year");
  recommendations.push("5. **Additional Sections** - Certifications, Projects, Awards\n");
  
  // Experience section
  recommendations.push("## Experience Section Tips");
  recommendations.push("- Start bullet points with action verbs");
  recommendations.push("- Include quantifiable achievements");
  recommendations.push("- Use present tense for current roles, past tense for previous roles");
  recommendations.push("- Include relevant keywords naturally\n");
  
  return recommendations.join('\n');
}

// Routes
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// Upload and analyze resume
app.post('/upload-resume', upload.single('resume'), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: 'No file uploaded' });
    }

    const filePath = req.file.path;
    const mimetype = req.file.mimetype;
    
    // Extract text from file
    const extractedText = await extractTextFromFile(filePath, mimetype);
    
    // Analyze ATS score
    const analysis = analyzeATSScore(extractedText);
    
    // Generate recommendations
    const recommendations = generateATSRecommendations(extractedText, analysis);
    
    // Clean up uploaded file
    fs.unlinkSync(filePath);
    
    res.json({
      success: true,
      originalText: extractedText.substring(0, 1000) + (extractedText.length > 1000 ? '...' : ''),
      analysis: analysis,
      recommendations: recommendations
    });
    
  } catch (error) {
    console.error('Error processing resume:', error);
    res.status(500).json({ error: error.message });
  }
});

// Start server
app.listen(PORT, () => {
  console.log(`ATS Resume Converter server running on http://localhost:${PORT}`);
});