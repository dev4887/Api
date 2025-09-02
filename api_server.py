"""
FastAPI Server for Oracle Code Review Agent

RESTful API endpoints for submitting Oracle code for review and retrieving results.
Provides both synchronous and asynchronous code review capabilities.
"""

from fastapi import FastAPI, HTTPException, File, UploadFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import asyncio
import uuid
import json
from datetime import datetime
import logging

from oracle_code_review_agent import OracleCodeReviewAgent, ReviewResult, CodeIssue
from oracle_rules_engine import OracleRulesEngine, OracleCodeFormatter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Oracle Code Review AI Agent",
    description="AI-powered code review system for Oracle databases",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
review_agent = OracleCodeReviewAgent()
rules_engine = OracleRulesEngine()
code_formatter = OracleCodeFormatter()

# In-memory storage for async reviews (use database in production)
review_jobs = {}


# Pydantic models for API
class CodeReviewRequest(BaseModel):
    """Request model for code review"""
    code: str = Field(..., description="Oracle SQL/PL/SQL code to review")
    file_name: Optional[str] = Field("unknown", description="Name of the file being reviewed")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Review options")


class CodeReviewResponse(BaseModel):
    """Response model for code review results"""
    job_id: str
    status: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class FormatRequest(BaseModel):
    """Request model for code formatting"""
    code: str = Field(..., description="Oracle code to format")
    style_options: Optional[Dict[str, Any]] = Field(default_factory=dict)


class HealthCheck(BaseModel):
    """Health check response model"""
    status: str
    timestamp: str
    version: str


# API Endpoints

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Oracle Code Review AI Agent</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container { 
                max-width: 1200px; 
                margin: 0 auto; 
                background: white; 
                border-radius: 10px; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                overflow: hidden;
            }
            .header { 
                background: #2c3e50; 
                color: white; 
                padding: 30px; 
                text-align: center; 
            }
            .header h1 { 
                margin: 0; 
                font-size: 2.5em; 
                font-weight: 300; 
            }
            .header p { 
                margin: 10px 0 0 0; 
                opacity: 0.8; 
                font-size: 1.1em; 
            }
            .content { 
                padding: 40px; 
            }
            .section { 
                margin-bottom: 30px; 
                padding: 20px; 
                border: 1px solid #eee; 
                border-radius: 8px; 
                background: #f9f9f9; 
            }
            .section h2 { 
                margin-top: 0; 
                color: #2c3e50; 
                border-bottom: 2px solid #3498db; 
                padding-bottom: 10px; 
            }
            textarea { 
                width: 100%; 
                height: 200px; 
                padding: 15px; 
                border: 1px solid #ddd; 
                border-radius: 5px; 
                font-family: 'Courier New', monospace; 
                font-size: 14px; 
                resize: vertical; 
            }
            button { 
                background: #3498db; 
                color: white; 
                border: none; 
                padding: 12px 25px; 
                border-radius: 5px; 
                cursor: pointer; 
                font-size: 16px; 
                margin: 5px; 
                transition: background 0.3s; 
            }
            button:hover { 
                background: #2980b9; 
            }
            .results { 
                margin-top: 20px; 
                padding: 20px; 
                background: white; 
                border-radius: 5px; 
                border: 1px solid #ddd; 
            }
            .issue { 
                margin: 10px 0; 
                padding: 15px; 
                border-left: 4px solid #e74c3c; 
                background: #fdf2f2; 
                border-radius: 0 5px 5px 0; 
            }
            .issue.medium { border-left-color: #f39c12; background: #fdf6e3; }
            .issue.low { border-left-color: #f1c40f; background: #fffbf0; }
            .issue.info { border-left-color: #3498db; background: #f0f8ff; }
            .feature { 
                display: inline-block; 
                margin: 10px; 
                padding: 15px; 
                background: white; 
                border-radius: 8px; 
                box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
                text-align: center; 
                min-width: 200px; 
            }
            .feature h3 { 
                color: #2c3e50; 
                margin-top: 0; 
            }
            .api-links { 
                text-align: center; 
                margin: 20px 0; 
            }
            .api-links a { 
                display: inline-block; 
                margin: 10px; 
                padding: 10px 20px; 
                background: #34495e; 
                color: white; 
                text-decoration: none; 
                border-radius: 5px; 
                transition: background 0.3s; 
            }
            .api-links a:hover { 
                background: #2c3e50; 
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔍 Oracle Code Review AI Agent</h1>
                <p>Intelligent analysis for Oracle SQL, PL/SQL, and database code</p>
            </div>
            
            <div class="content">
                <div class="section">
                    <h2>📝 Code Review</h2>
                    <textarea id="codeInput" placeholder="Paste your Oracle SQL or PL/SQL code here...">
-- Sample Oracle code for review
SELECT * FROM employees 
WHERE UPPER(last_name) = 'SMITH'
  AND department_id IN (SELECT department_id FROM departments WHERE location_id = 1700);

CREATE OR REPLACE PROCEDURE update_salary(p_emp_id NUMBER, p_new_salary NUMBER) AS
BEGIN
    EXECUTE IMMEDIATE 'UPDATE employees SET salary = ' || p_new_salary || ' WHERE employee_id = ' || p_emp_id;
    COMMIT;
EXCEPTION
    WHEN OTHERS THEN
        NULL;
END;</textarea>
                    <br>
                    <input type="text" id="fileName" placeholder="File name (optional)" style="width: 300px; padding: 10px; margin: 10px 0;">
                    <br>
                    <button onclick="reviewCode()">🔍 Review Code</button>
                    <button onclick="formatCode()">✨ Format Code</button>
                    <button onclick="clearResults()">🗑️ Clear</button>
                    
                    <div id="results" class="results" style="display: none;"></div>
                </div>
                
                <div class="section">
                    <h2>🚀 Features</h2>
                    <div style="text-align: center;">
                        <div class="feature">
                            <h3>🔒 Security Analysis</h3>
                            <p>Detects SQL injection vulnerabilities, privilege escalation, and security anti-patterns</p>
                        </div>
                        <div class="feature">
                            <h3>⚡ Performance Optimization</h3>
                            <p>Identifies performance bottlenecks, inefficient queries, and indexing opportunities</p>
                        </div>
                        <div class="feature">
                            <h3>📋 Best Practices</h3>
                            <p>Enforces Oracle coding standards, naming conventions, and maintainability guidelines</p>
                        </div>
                        <div class="feature">
                            <h3>🛠️ Auto-Fix Suggestions</h3>
                            <p>Provides automatic fixes for common issues and detailed improvement suggestions</p>
                        </div>
                    </div>
                </div>
                
                <div class="api-links">
                    <a href="/docs" target="_blank">📚 API Documentation</a>
                    <a href="/health">💚 Health Check</a>
                    <a href="/rules">📜 Review Rules</a>
                </div>
            </div>
        </div>

        <script>
            async function reviewCode() {
                const code = document.getElementById('codeInput').value;
                const fileName = document.getElementById('fileName').value || 'unknown';
                const resultsDiv = document.getElementById('results');
                
                if (!code.trim()) {
                    alert('Please enter some Oracle code to review');
                    return;
                }
                
                resultsDiv.style.display = 'block';
                resultsDiv.innerHTML = '<p>🔄 Analyzing code...</p>';
                
                try {
                    const response = await fetch('/api/review', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ code: code, file_name: fileName })
                    });
                    
                    const result = await response.json();
                    displayResults(result);
                } catch (error) {
                    resultsDiv.innerHTML = `<p style="color: red;">❌ Error: ${error.message}</p>`;
                }
            }
            
            async function formatCode() {
                const code = document.getElementById('codeInput').value;
                
                if (!code.trim()) {
                    alert('Please enter some code to format');
                    return;
                }
                
                try {
                    const response = await fetch('/api/format', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ code: code })
                    });
                    
                    const result = await response.json();
                    document.getElementById('codeInput').value = result.formatted_code;
                } catch (error) {
                    alert(`Error formatting code: ${error.message}`);
                }
            }
            
            function displayResults(result) {
                const resultsDiv = document.getElementById('results');
                
                let html = `
                    <h3>📊 Review Results</h3>
                    <div style="background: #ecf0f1; padding: 15px; border-radius: 5px; margin: 10px 0;">
                        <strong>Overall Score:</strong> ${result.overall_score}/100<br>
                        <strong>Code Type:</strong> ${result.code_type}<br>
                        <strong>Total Issues:</strong> ${result.summary.total_issues}
                        (Critical: ${result.summary.critical}, High: ${result.summary.high}, 
                         Medium: ${result.summary.medium}, Low: ${result.summary.low})
                    </div>
                `;
                
                if (result.issues && result.issues.length > 0) {
                    html += '<h4>🐛 Issues Found:</h4>';
                    result.issues.forEach(issue => {
                        html += `
                            <div class="issue ${issue.severity}">
                                <strong>Line ${issue.line_number}:</strong> ${issue.message}<br>
                                <em>${issue.description}</em><br>
                                <strong>Suggestion:</strong> ${issue.suggestion}<br>
                                <code>${issue.code_snippet}</code>
                                ${issue.auto_fixable ? '<br><span style="color: green;">✅ Auto-fixable</span>' : ''}
                            </div>
                        `;
                    });
                }
                
                if (result.recommendations && result.recommendations.length > 0) {
                    html += '<h4>💡 Recommendations:</h4><ul>';
                    result.recommendations.forEach(rec => {
                        html += `<li>${rec}</li>`;
                    });
                    html += '</ul>';
                }
                
                resultsDiv.innerHTML = html;
            }
            
            function clearResults() {
                document.getElementById('results').style.display = 'none';
                document.getElementById('codeInput').value = '';
                document.getElementById('fileName').value = '';
            }
        </script>
    </body>
    </html>
    """


@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    return HealthCheck(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@app.post("/api/review", response_model=Dict[str, Any])
async def review_code(request: CodeReviewRequest):
    """Synchronous code review endpoint"""
    try:
        logger.info(f"Received code review request for {request.file_name}")
        
        # Perform code review
        result = review_agent.review_code(request.code, request.file_name)
        
        # Convert result to dictionary for JSON response
        result_dict = {
            'timestamp': result.timestamp,
            'file_name': result.file_name,
            'code_type': result.code_type,
            'issues': [
                {
                    'line_number': issue.line_number,
                    'column': issue.column,
                    'severity': issue.severity.value,
                    'category': issue.category.value,
                    'rule_id': issue.rule_id,
                    'message': issue.message,
                    'description': issue.description,
                    'suggestion': issue.suggestion,
                    'code_snippet': issue.code_snippet,
                    'auto_fixable': issue.auto_fixable,
                    'fix_code': issue.fix_code
                }
                for issue in result.issues
            ],
            'summary': result.summary,
            'overall_score': result.overall_score,
            'recommendations': result.recommendations
        }
        
        logger.info(f"Code review completed. Score: {result.overall_score}")
        return result_dict
        
    except Exception as e:
        logger.error(f"Error in code review: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Code review failed: {str(e)}")


@app.post("/api/review/async")
async def review_code_async(request: CodeReviewRequest, background_tasks: BackgroundTasks):
    """Asynchronous code review endpoint"""
    job_id = str(uuid.uuid4())
    
    # Store job in memory (use database in production)
    review_jobs[job_id] = {
        'status': 'pending',
        'created_at': datetime.now().isoformat(),
        'request': request
    }
    
    # Add background task
    background_tasks.add_task(perform_async_review, job_id, request)
    
    return CodeReviewResponse(
        job_id=job_id,
        status="pending",
        result=None
    )


@app.get("/api/review/status/{job_id}")
async def get_review_status(job_id: str):
    """Get status of asynchronous review job"""
    if job_id not in review_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = review_jobs[job_id]
    return CodeReviewResponse(
        job_id=job_id,
        status=job['status'],
        result=job.get('result'),
        error=job.get('error')
    )


@app.post("/api/format")
async def format_code(request: FormatRequest):
    """Format Oracle code according to best practices"""
    try:
        formatted_code = code_formatter.auto_format(request.code)
        formatting_issues = code_formatter.check_formatting(request.code)
        
        return {
            'formatted_code': formatted_code,
            'formatting_issues': formatting_issues,
            'improvements_made': len(formatting_issues)
        }
        
    except Exception as e:
        logger.error(f"Error formatting code: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Code formatting failed: {str(e)}")


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and review Oracle code file"""
    try:
        # Validate file type
        if not file.filename.lower().endswith(('.sql', '.pls', '.plb', '.pck', '.pkb')):
            raise HTTPException(status_code=400, detail="Only Oracle SQL/PL-SQL files are supported")
        
        # Read file content
        content = await file.read()
        code = content.decode('utf-8')
        
        # Perform review
        result = review_agent.review_code(code, file.filename)
        
        # Convert to dict (same as review_code endpoint)
        result_dict = {
            'timestamp': result.timestamp,
            'file_name': result.file_name,
            'code_type': result.code_type,
            'issues': [
                {
                    'line_number': issue.line_number,
                    'column': issue.column,
                    'severity': issue.severity.value,
                    'category': issue.category.value,
                    'rule_id': issue.rule_id,
                    'message': issue.message,
                    'description': issue.description,
                    'suggestion': issue.suggestion,
                    'code_snippet': issue.code_snippet,
                    'auto_fixable': issue.auto_fixable,
                    'fix_code': issue.fix_code
                }
                for issue in result.issues
            ],
            'summary': result.summary,
            'overall_score': result.overall_score,
            'recommendations': result.recommendations
        }
        
        return result_dict
        
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")


@app.get("/api/rules")
async def get_rules():
    """Get all available review rules"""
    try:
        base_rules = review_agent.analyzer.rules
        advanced_rules = rules_engine.get_rule_by_code_type("ALL")
        
        all_rules = {**base_rules, **advanced_rules}
        
        # Convert to API-friendly format
        rules_list = []
        for rule_id, rule in all_rules.items():
            rules_list.append({
                'rule_id': rule_id,
                'severity': rule['severity'].value,
                'category': rule['category'].value,
                'message': rule['message'],
                'description': rule['description'],
                'suggestion': rule['suggestion']
            })
        
        return {
            'total_rules': len(rules_list),
            'rules': rules_list
        }
        
    except Exception as e:
        logger.error(f"Error getting rules: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get rules: {str(e)}")


@app.get("/api/analyze/complexity")
async def analyze_complexity(code: str):
    """Analyze code complexity metrics"""
    try:
        metrics = rules_engine.analyze_query_complexity(code)
        suggestions = rules_engine.suggest_optimizations(code, metrics)
        
        return {
            'complexity_metrics': metrics,
            'optimization_suggestions': suggestions
        }
        
    except Exception as e:
        logger.error(f"Error analyzing complexity: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Complexity analysis failed: {str(e)}")


async def perform_async_review(job_id: str, request: CodeReviewRequest):
    """Background task for asynchronous code review"""
    try:
        logger.info(f"Starting async review for job {job_id}")
        
        # Simulate processing time for complex code
        await asyncio.sleep(1)
        
        # Perform review
        result = review_agent.review_code(request.code, request.file_name)
        
        # Update job status
        review_jobs[job_id]['status'] = 'completed'
        review_jobs[job_id]['result'] = {
            'timestamp': result.timestamp,
            'file_name': result.file_name,
            'code_type': result.code_type,
            'issues': [
                {
                    'line_number': issue.line_number,
                    'column': issue.column,
                    'severity': issue.severity.value,
                    'category': issue.category.value,
                    'rule_id': issue.rule_id,
                    'message': issue.message,
                    'description': issue.description,
                    'suggestion': issue.suggestion,
                    'code_snippet': issue.code_snippet,
                    'auto_fixable': issue.auto_fixable,
                    'fix_code': issue.fix_code
                }
                for issue in result.issues
            ],
            'summary': result.summary,
            'overall_score': result.overall_score,
            'recommendations': result.recommendations
        }
        
        logger.info(f"Async review completed for job {job_id}")
        
    except Exception as e:
        logger.error(f"Error in async review {job_id}: {str(e)}")
        review_jobs[job_id]['status'] = 'failed'
        review_jobs[job_id]['error'] = str(e)


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "Endpoint not found", "detail": "The requested endpoint does not exist"}
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": "An unexpected error occurred"}
    )


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting Oracle Code Review API Server")
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )