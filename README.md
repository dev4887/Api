# Oracle Code Review AI Agent 🔍

A comprehensive AI-powered code review system specifically designed for Oracle databases, including SQL, PL/SQL, and database schema analysis.

## Features ✨

### 🔒 Security Analysis
- **SQL Injection Detection**: Identifies potential SQL injection vulnerabilities in dynamic SQL
- **Privilege Management**: Detects excessive privilege grants and security anti-patterns
- **Password Security**: Flags hardcoded passwords and insecure authentication practices
- **Data Exposure**: Identifies potential information disclosure issues

### ⚡ Performance Optimization
- **Query Analysis**: Detects inefficient query patterns and suggests optimizations
- **Index Usage**: Identifies missing or ineffective index usage
- **Join Optimization**: Analyzes join patterns and suggests improvements
- **Bulk Operations**: Recommends bulk processing for better performance

### 📋 Best Practices
- **Oracle Standards**: Enforces Oracle coding standards and conventions
- **Error Handling**: Ensures proper exception handling in PL/SQL code
- **Transaction Management**: Reviews transaction boundaries and commit strategies
- **Code Structure**: Analyzes code organization and maintainability

### 🛠️ Auto-Fix Capabilities
- **Syntax Corrections**: Automatically fixes common syntax issues
- **Formatting**: Applies consistent code formatting and style
- **Simple Optimizations**: Provides ready-to-use code improvements

## Quick Start 🚀

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd oracle-code-review-agent
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start the server:
```bash
python api_server.py
```

4. Open your browser and navigate to `http://localhost:8000`

### Using the Web Interface

1. **Paste your Oracle code** into the text area
2. **Click "Review Code"** to get instant analysis
3. **Review the results** including issues, suggestions, and overall score
4. **Use "Format Code"** to automatically improve code formatting

### Using the API

#### Review Code (Synchronous)
```bash
curl -X POST "http://localhost:8000/api/review" \
     -H "Content-Type: application/json" \
     -d '{
       "code": "SELECT * FROM employees WHERE UPPER(name) = '\''JOHN'\''",
       "file_name": "query.sql"
     }'
```

#### Upload File for Review
```bash
curl -X POST "http://localhost:8000/api/upload" \
     -F "file=@your_oracle_file.sql"
```

#### Format Code
```bash
curl -X POST "http://localhost:8000/api/format" \
     -H "Content-Type: application/json" \
     -d '{
       "code": "select * from employees where name='\''john'\''"
     }'
```

## Code Examples 📝

### Example 1: Basic SQL Review

**Input:**
```sql
SELECT * FROM employees WHERE UPPER(last_name) = 'SMITH';
```

**Issues Found:**
- 🔴 **MEDIUM**: Avoid SELECT * in production code
- 🟡 **MEDIUM**: Function on column in WHERE clause prevents index usage

**Suggestions:**
- Specify explicit column names instead of using SELECT *
- Use function-based indexes or store data in the required case

### Example 2: PL/SQL Security Review

**Input:**
```sql
CREATE PROCEDURE update_salary(emp_id NUMBER, new_salary NUMBER) AS
BEGIN
    EXECUTE IMMEDIATE 'UPDATE employees SET salary = ' || new_salary || ' WHERE employee_id = ' || emp_id;
    COMMIT;
END;
```

**Issues Found:**
- 🔴 **CRITICAL**: Dynamic SQL without bind variables
- 🟡 **MEDIUM**: PL/SQL block missing exception handling

**Auto-Fix Available:**
```sql
CREATE PROCEDURE update_salary(emp_id NUMBER, new_salary NUMBER) AS
BEGIN
    EXECUTE IMMEDIATE 'UPDATE employees SET salary = :1 WHERE employee_id = :2' 
    USING new_salary, emp_id;
    COMMIT;
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        RAISE;
END;
```

## API Reference 📚

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web interface |
| GET | `/health` | Health check |
| POST | `/api/review` | Synchronous code review |
| POST | `/api/review/async` | Asynchronous code review |
| GET | `/api/review/status/{job_id}` | Get async review status |
| POST | `/api/upload` | Upload file for review |
| POST | `/api/format` | Format Oracle code |
| GET | `/api/rules` | Get all review rules |
| GET | `/api/analyze/complexity` | Analyze code complexity |

### Response Format

```json
{
  "timestamp": "2024-01-15T10:30:00",
  "file_name": "example.sql",
  "code_type": "SQL",
  "overall_score": 75.5,
  "summary": {
    "total_issues": 3,
    "critical": 1,
    "high": 0,
    "medium": 2,
    "low": 0,
    "auto_fixable": 1
  },
  "issues": [
    {
      "line_number": 1,
      "severity": "critical",
      "category": "security",
      "rule_id": "SEC003",
      "message": "Potential SQL injection vulnerability",
      "description": "Dynamic SQL construction without proper validation",
      "suggestion": "Use bind variables or DBMS_ASSERT for validation",
      "auto_fixable": true,
      "fix_code": "EXECUTE IMMEDIATE 'UPDATE table SET col = :1' USING value;"
    }
  ],
  "recommendations": [
    "Review security practices, especially around SQL injection",
    "Focus on query optimization and index usage"
  ]
}
```

## Rule Categories 📋

### Performance Rules (PERF)
- SELECT * usage detection
- Index usage optimization
- Query complexity analysis
- Bulk operation recommendations

### Security Rules (SEC)
- SQL injection prevention
- Privilege management
- Authentication security
- Data exposure protection

### Best Practices (BP)
- Transaction management
- Error handling patterns
- Code organization
- Oracle conventions

### Naming Conventions (NAM)
- Table naming standards
- Procedure/function naming
- Variable naming consistency

### Syntax Rules (SYN)
- Code structure validation
- Required keyword checking
- Formatting consistency

## Advanced Features 🎯

### Complexity Analysis
The agent provides detailed complexity metrics:
- Join count and complexity
- Subquery nesting levels
- Aggregate function usage
- Window function analysis

### Custom Rules
Extend the agent with custom rules:

```python
from oracle_code_review_agent import OracleCodeReviewAgent

agent = OracleCodeReviewAgent()

# Add custom rule
custom_rule = {
    'pattern': r'YOUR_PATTERN',
    'severity': SeverityLevel.MEDIUM,
    'category': CategoryType.BEST_PRACTICES,
    'message': 'Your custom message',
    'description': 'Detailed description',
    'suggestion': 'How to fix it'
}

agent.analyzer.rules['CUSTOM001'] = custom_rule
```

### Batch Processing
Process multiple files:

```python
import os
from oracle_code_review_agent import OracleCodeReviewAgent

agent = OracleCodeReviewAgent()

for root, dirs, files in os.walk('sql_files'):
    for file in files:
        if file.endswith('.sql'):
            file_path = os.path.join(root, file)
            result = agent.review_file(file_path)
            print(f"Reviewed {file}: Score {result.overall_score}")
```

## Configuration ⚙️

### Environment Variables
- `LOG_LEVEL`: Set logging level (DEBUG, INFO, WARNING, ERROR)
- `MAX_FILE_SIZE`: Maximum file size for uploads (default: 10MB)
- `RULES_CONFIG`: Path to custom rules configuration file

### Custom Configuration
Create a `config.json` file to customize behavior:

```json
{
  "rules": {
    "enabled_categories": ["security", "performance", "best_practices"],
    "severity_threshold": "medium",
    "auto_fix_enabled": true
  },
  "performance": {
    "max_complexity_score": 20,
    "max_join_count": 5
  },
  "formatting": {
    "keyword_case": "upper",
    "indent_size": 4,
    "max_line_length": 120
  }
}
```

## Contributing 🤝

1. Fork the repository
2. Create a feature branch
3. Add your improvements
4. Include tests for new rules
5. Submit a pull request

### Adding New Rules

1. Define the rule pattern in `oracle_rules_engine.py`
2. Add appropriate severity and category
3. Include clear description and suggestion
4. Add test cases

## License 📄

This project is licensed under the MIT License - see the LICENSE file for details.

## Support 💬

For questions, issues, or feature requests:
- Open an issue on GitHub
- Check the API documentation at `/docs`
- Review the rule definitions at `/api/rules`

---

**Made with ❤️ for Oracle developers who care about code quality**