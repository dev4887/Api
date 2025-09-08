// DOM Elements
const resumeForm = document.getElementById('resumeForm');
const resumeFile = document.getElementById('resumeFile');
const fileLabel = document.querySelector('.file-input-label');
const analyzeBtn = document.querySelector('.analyze-btn');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');
const atsScore = document.getElementById('atsScore');
const scoreStatus = document.getElementById('scoreStatus');
const keywordsContent = document.getElementById('keywordsContent');
const feedbackContent = document.getElementById('feedbackContent');
const recommendationsContent = document.getElementById('recommendationsContent');
const previewContent = document.getElementById('previewContent');
const downloadBtn = document.getElementById('downloadBtn');
const successToast = document.getElementById('successToast');
const errorToast = document.getElementById('errorToast');
const errorMessage = document.getElementById('errorMessage');

// Global variables
let currentRecommendations = '';

// File input handling
resumeFile.addEventListener('change', handleFileSelect);
fileLabel.addEventListener('dragover', handleDragOver);
fileLabel.addEventListener('dragleave', handleDragLeave);
fileLabel.addEventListener('drop', handleFileDrop);

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        updateFileLabel(file.name);
        analyzeBtn.disabled = false;
    }
}

function handleDragOver(e) {
    e.preventDefault();
    fileLabel.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    fileLabel.classList.remove('dragover');
}

function handleFileDrop(e) {
    e.preventDefault();
    fileLabel.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        const file = files[0];
        
        // Validate file type
        const allowedTypes = ['application/pdf', 'application/msword', 
                            'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 
                            'text/plain'];
        
        if (allowedTypes.includes(file.type)) {
            resumeFile.files = files;
            updateFileLabel(file.name);
            analyzeBtn.disabled = false;
        } else {
            showError('Please upload a PDF, DOC, DOCX, or TXT file.');
        }
    }
}

function updateFileLabel(fileName) {
    const fileText = document.querySelector('.file-text');
    fileText.innerHTML = `<i class="fas fa-file-check"></i> ${fileName}`;
    fileLabel.style.borderColor = '#28a745';
    fileLabel.style.background = '#d4edda';
}

// Form submission
resumeForm.addEventListener('submit', handleFormSubmit);

async function handleFormSubmit(e) {
    e.preventDefault();
    
    const file = resumeFile.files[0];
    if (!file) {
        showError('Please select a file to upload.');
        return;
    }
    
    // Validate file size (5MB)
    if (file.size > 5 * 1024 * 1024) {
        showError('File size must be less than 5MB.');
        return;
    }
    
    // Show loading
    showLoading();
    
    // Prepare form data
    const formData = new FormData();
    formData.append('resume', file);
    
    try {
        const response = await fetch('/upload-resume', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayResults(result);
            showSuccess('Resume analyzed successfully!');
        } else {
            throw new Error(result.error || 'Analysis failed');
        }
        
    } catch (error) {
        console.error('Error:', error);
        showError(error.message || 'An error occurred while analyzing your resume.');
        hideLoading();
    }
}

// Display results
function displayResults(data) {
    hideLoading();
    
    // Update ATS Score
    updateATSScore(data.analysis.score);
    
    // Update Keywords
    updateKeywords(data.analysis.foundKeywords);
    
    // Update Feedback
    updateFeedback(data.analysis.feedback);
    
    // Update Recommendations
    updateRecommendations(data.recommendations);
    
    // Update Preview
    updatePreview(data.originalText);
    
    // Show results section
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

function updateATSScore(score) {
    // Animate score
    let currentScore = 0;
    const increment = score / 50; // 50 steps for animation
    
    const scoreAnimation = setInterval(() => {
        currentScore += increment;
        if (currentScore >= score) {
            currentScore = score;
            clearInterval(scoreAnimation);
        }
        
        atsScore.textContent = Math.round(currentScore);
        
        // Update score circle
        const angle = (currentScore / 100) * 360;
        document.querySelector('.score-circle').style.setProperty('--score-angle', `${angle}deg`);
    }, 20);
    
    // Update status
    const statusElement = scoreStatus.querySelector('.status-text');
    if (score >= 80) {
        statusElement.textContent = 'Excellent ATS Score!';
        statusElement.className = 'status-text status-excellent';
    } else if (score >= 60) {
        statusElement.textContent = 'Good ATS Score';
        statusElement.className = 'status-text status-good';
    } else if (score >= 40) {
        statusElement.textContent = 'Fair ATS Score';
        statusElement.className = 'status-text status-fair';
    } else {
        statusElement.textContent = 'Needs Improvement';
        statusElement.className = 'status-text status-poor';
    }
}

function updateKeywords(foundKeywords) {
    keywordsContent.innerHTML = '';
    
    Object.keys(foundKeywords).forEach(category => {
        const categoryDiv = document.createElement('div');
        categoryDiv.className = 'keyword-category';
        
        const categoryTitle = document.createElement('h4');
        categoryTitle.textContent = category.replace('_', ' ');
        categoryDiv.appendChild(categoryTitle);
        
        const tagsDiv = document.createElement('div');
        tagsDiv.className = 'keyword-tags';
        
        const keywords = foundKeywords[category];
        if (keywords.length > 0) {
            keywords.forEach(keyword => {
                const tag = document.createElement('span');
                tag.className = 'keyword-tag';
                tag.textContent = keyword;
                tagsDiv.appendChild(tag);
            });
        } else {
            const emptyTag = document.createElement('span');
            emptyTag.className = 'keyword-tag empty';
            emptyTag.textContent = 'No keywords found';
            tagsDiv.appendChild(emptyTag);
        }
        
        categoryDiv.appendChild(tagsDiv);
        keywordsContent.appendChild(categoryDiv);
    });
}

function updateFeedback(feedback) {
    feedbackContent.innerHTML = '';
    
    if (feedback.length === 0) {
        const noFeedback = document.createElement('div');
        noFeedback.className = 'feedback-item no-feedback';
        noFeedback.innerHTML = `
            <i class="fas fa-check-circle"></i>
            <span>Great! Your resume looks ATS-friendly. Consider the recommendations below for further optimization.</span>
        `;
        feedbackContent.appendChild(noFeedback);
    } else {
        const feedbackList = document.createElement('ul');
        feedbackList.className = 'feedback-list';
        
        feedback.forEach(item => {
            const listItem = document.createElement('li');
            listItem.className = 'feedback-item';
            listItem.innerHTML = `
                <i class="fas fa-exclamation-triangle"></i>
                <span>${item}</span>
            `;
            feedbackList.appendChild(listItem);
        });
        
        feedbackContent.appendChild(feedbackList);
    }
}

function updateRecommendations(recommendations) {
    currentRecommendations = recommendations;
    
    // Parse and format the recommendations
    const formattedRecommendations = recommendations
        .replace(/#{1,2}\s/g, '<h2>')
        .replace(/\n(?=<h2>)/g, '</h2>\n')
        .replace(/\n\n/g, '\n')
        .replace(/^\*\s/gm, '• ')
        .replace(/^\d+\.\s/gm, (match, offset, string) => {
            const number = match.match(/\d+/)[0];
            return `<strong>${number}.</strong> `;
        });
    
    recommendationsContent.innerHTML = `<pre>${formattedRecommendations}</pre>`;
}

function updatePreview(originalText) {
    previewContent.textContent = originalText;
}

// Utility functions
function showLoading() {
    loadingSection.style.display = 'block';
    resultsSection.style.display = 'none';
    loadingSection.scrollIntoView({ behavior: 'smooth' });
}

function hideLoading() {
    loadingSection.style.display = 'none';
}

function showSuccess(message) {
    successToast.querySelector('span').textContent = message;
    successToast.classList.add('show');
    setTimeout(() => {
        successToast.classList.remove('show');
    }, 3000);
}

function showError(message) {
    errorMessage.textContent = message;
    errorToast.classList.add('show');
    setTimeout(() => {
        errorToast.classList.remove('show');
    }, 5000);
}

// Download recommendations
downloadBtn.addEventListener('click', () => {
    if (currentRecommendations) {
        const blob = new Blob([currentRecommendations], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'ATS-Resume-Guide.txt';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        showSuccess('ATS guide downloaded successfully!');
    }
});

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('ATS Resume Converter initialized');
});