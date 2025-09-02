"""
Oracle Code Review AI Agent

A comprehensive AI-powered code review system specifically designed for Oracle databases,
including SQL, PL/SQL, and database schema analysis.

Features:
- SQL/PL/SQL syntax and best practices analysis
- Performance optimization suggestions
- Security vulnerability detection
- Code quality and maintainability assessment
- Automated fix suggestions
"""

import re
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SeverityLevel(Enum):
    """Severity levels for code review findings"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class CategoryType(Enum):
    """Categories of code review findings"""
    PERFORMANCE = "performance"
    SECURITY = "security"
    BEST_PRACTICES = "best_practices"
    MAINTAINABILITY = "maintainability"
    SYNTAX = "syntax"
    NAMING = "naming"
    DOCUMENTATION = "documentation"


@dataclass
class CodeIssue:
    """Represents a code review issue found in Oracle code"""
    line_number: int
    column: int
    severity: SeverityLevel
    category: CategoryType
    rule_id: str
    message: str
    description: str
    suggestion: str
    code_snippet: str
    auto_fixable: bool = False
    fix_code: Optional[str] = None


@dataclass
class ReviewResult:
    """Complete code review result"""
    timestamp: str
    file_name: str
    code_type: str  # SQL, PL/SQL, DDL, etc.
    issues: List[CodeIssue]
    summary: Dict[str, int]
    overall_score: float
    recommendations: List[str]


class OracleCodeAnalyzer:
    """Core Oracle code analysis engine"""
    
    def __init__(self):
        self.rules = self._load_rules()
        self.keywords = self._load_oracle_keywords()
        
    def _load_oracle_keywords(self) -> set:
        """Load Oracle SQL/PL/SQL reserved keywords"""
        return {
            'SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP',
            'ALTER', 'TABLE', 'INDEX', 'VIEW', 'PROCEDURE', 'FUNCTION', 'PACKAGE',
            'TRIGGER', 'SEQUENCE', 'SYNONYM', 'GRANT', 'REVOKE', 'COMMIT', 'ROLLBACK',
            'BEGIN', 'END', 'DECLARE', 'IF', 'THEN', 'ELSE', 'ELSIF', 'LOOP', 'FOR',
            'WHILE', 'CURSOR', 'EXCEPTION', 'WHEN', 'RAISE', 'RETURN', 'EXIT',
            'CONTINUE', 'GOTO', 'NULL', 'TRUE', 'FALSE', 'AND', 'OR', 'NOT', 'IN',
            'EXISTS', 'BETWEEN', 'LIKE', 'IS', 'DISTINCT', 'UNION', 'INTERSECT',
            'MINUS', 'ORDER', 'GROUP', 'HAVING', 'CONNECT', 'START', 'WITH'
        }
    
    def _load_rules(self) -> Dict[str, Dict]:
        """Load Oracle coding rules and best practices"""
        return {
            # Performance Rules
            'PERF001': {
                'pattern': r'SELECT\s+\*\s+FROM',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.PERFORMANCE,
                'message': 'Avoid SELECT * in production code',
                'description': 'Using SELECT * can impact performance and maintainability',
                'suggestion': 'Specify explicit column names instead of using SELECT *'
            },
            'PERF002': {
                'pattern': r'WHERE.*LIKE\s+\'%.*%\'',
                'severity': SeverityLevel.HIGH,
                'category': CategoryType.PERFORMANCE,
                'message': 'Leading wildcard in LIKE clause prevents index usage',
                'description': 'LIKE patterns starting with % cannot use indexes effectively',
                'suggestion': 'Consider full-text search or restructure the query'
            },
            'PERF003': {
                'pattern': r'WHERE.*UPPER\(.*\)\s*=|WHERE.*LOWER\(.*\)\s*=',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.PERFORMANCE,
                'message': 'Function on column in WHERE clause prevents index usage',
                'description': 'Applying functions to columns in WHERE clauses prevents index usage',
                'suggestion': 'Use function-based indexes or store data in the required case'
            },
            
            # Security Rules
            'SEC001': {
                'pattern': r'GRANT\s+ALL\s+PRIVILEGES',
                'severity': SeverityLevel.CRITICAL,
                'category': CategoryType.SECURITY,
                'message': 'Granting ALL PRIVILEGES is a security risk',
                'description': 'Excessive privileges violate the principle of least privilege',
                'suggestion': 'Grant only the specific privileges required'
            },
            'SEC002': {
                'pattern': r'CREATE\s+USER.*IDENTIFIED\s+BY\s+[\'"].*[\'"]',
                'severity': SeverityLevel.HIGH,
                'category': CategoryType.SECURITY,
                'message': 'Hardcoded password in CREATE USER statement',
                'description': 'Passwords should not be hardcoded in scripts',
                'suggestion': 'Use external authentication or prompt for passwords'
            },
            'SEC003': {
                'pattern': r'EXECUTE\s+IMMEDIATE\s+.*\|\||EXECUTE\s+IMMEDIATE\s+.*\+',
                'severity': SeverityLevel.CRITICAL,
                'category': CategoryType.SECURITY,
                'message': 'Potential SQL injection vulnerability',
                'description': 'Dynamic SQL construction without proper validation',
                'suggestion': 'Use bind variables or DBMS_ASSERT for validation'
            },
            
            # Best Practices Rules
            'BP001': {
                'pattern': r'COMMIT\s*;?\s*$',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Explicit COMMIT found',
                'description': 'Manual commits should be carefully considered',
                'suggestion': 'Ensure proper transaction boundaries and error handling'
            },
            'BP002': {
                'pattern': r'EXCEPTION\s+WHEN\s+OTHERS\s+THEN\s+NULL',
                'severity': SeverityLevel.HIGH,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Silent exception handling',
                'description': 'Catching all exceptions without logging is dangerous',
                'suggestion': 'Log exceptions or handle specific exception types'
            },
            'BP003': {
                'pattern': r'ROWNUM\s*<=?\s*\d+',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Consider using FETCH FIRST/OFFSET for pagination',
                'description': 'ROWNUM has limitations for complex pagination',
                'suggestion': 'Use OFFSET/FETCH FIRST for better pagination control'
            },
            
            # Naming Convention Rules
            'NAM001': {
                'pattern': r'CREATE\s+TABLE\s+[a-z][a-z0-9_]*[A-Z]',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.NAMING,
                'message': 'Mixed case in table name',
                'description': 'Table names should follow consistent naming conventions',
                'suggestion': 'Use consistent case (preferably uppercase or lowercase)'
            },
            'NAM002': {
                'pattern': r'CREATE\s+(?:PROCEDURE|FUNCTION)\s+[a-z]',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.NAMING,
                'message': 'Procedure/Function name should start with uppercase',
                'description': 'Follow Oracle naming conventions for procedures and functions',
                'suggestion': 'Start procedure and function names with uppercase letters'
            },
            
            # Syntax and Structure Rules
            'SYN001': {
                'pattern': r';\s*;\s*',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.SYNTAX,
                'message': 'Multiple consecutive semicolons',
                'description': 'Redundant semicolons can indicate formatting issues',
                'suggestion': 'Remove extra semicolons and review code formatting'
            },
            'SYN002': {
                'pattern': r'(?:CREATE|ALTER)\s+(?:PROCEDURE|FUNCTION)(?:(?!\bIS\b|\bAS\b).)*$',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.SYNTAX,
                'message': 'Missing IS/AS keyword in procedure/function declaration',
                'description': 'Procedures and functions must include IS or AS keyword',
                'suggestion': 'Add IS or AS keyword before the procedure/function body'
            }
        }
    
    def analyze_code(self, code: str, file_name: str = "unknown") -> ReviewResult:
        """Perform comprehensive Oracle code analysis"""
        logger.info(f"Starting analysis of {file_name}")
        
        issues = []
        lines = code.split('\n')
        
        # Determine code type
        code_type = self._determine_code_type(code)
        
        # Apply all rules
        for rule_id, rule in self.rules.items():
            issues.extend(self._apply_rule(code, lines, rule_id, rule))
        
        # Additional custom analysis
        issues.extend(self._analyze_performance_patterns(code, lines))
        issues.extend(self._analyze_security_patterns(code, lines))
        issues.extend(self._analyze_structure(code, lines))
        
        # Generate summary and score
        summary = self._generate_summary(issues)
        score = self._calculate_score(issues, len(lines))
        recommendations = self._generate_recommendations(issues, code_type)
        
        return ReviewResult(
            timestamp=datetime.now().isoformat(),
            file_name=file_name,
            code_type=code_type,
            issues=issues,
            summary=summary,
            overall_score=score,
            recommendations=recommendations
        )
    
    def _determine_code_type(self, code: str) -> str:
        """Determine the type of Oracle code being analyzed"""
        code_upper = code.upper()
        
        # Check for triggers first (more specific)
        if 'CREATE TRIGGER' in code_upper:
            return "TRIGGER"
        elif any(keyword in code_upper for keyword in ['CREATE PROCEDURE', 'CREATE FUNCTION', 'CREATE PACKAGE']):
            return "PL/SQL"
        elif any(keyword in code_upper for keyword in ['CREATE TABLE', 'CREATE INDEX', 'ALTER TABLE', 'DROP TABLE', 'CREATE VIEW']):
            return "DDL"
        elif any(keyword in code_upper for keyword in ['SELECT', 'INSERT', 'UPDATE', 'DELETE']):
            return "DML"
        else:
            return "UNKNOWN"
    
    def _apply_rule(self, code: str, lines: List[str], rule_id: str, rule: Dict) -> List[CodeIssue]:
        """Apply a specific rule to the code"""
        issues = []
        pattern = re.compile(rule['pattern'], re.IGNORECASE | re.MULTILINE)
        
        for line_num, line in enumerate(lines, 1):
            matches = pattern.finditer(line)
            for match in matches:
                issue = CodeIssue(
                    line_number=line_num,
                    column=match.start() + 1,
                    severity=rule['severity'],
                    category=rule['category'],
                    rule_id=rule_id,
                    message=rule['message'],
                    description=rule['description'],
                    suggestion=rule['suggestion'],
                    code_snippet=line.strip(),
                    auto_fixable=self._is_auto_fixable(rule_id)
                )
                
                if issue.auto_fixable:
                    issue.fix_code = self._generate_fix(rule_id, line, match)
                
                issues.append(issue)
        
        return issues
    
    def _analyze_performance_patterns(self, code: str, lines: List[str]) -> List[CodeIssue]:
        """Analyze code for performance-related issues"""
        issues = []
        
        # Check for missing indexes hints
        for line_num, line in enumerate(lines, 1):
            if re.search(r'SELECT.*FROM.*WHERE', line, re.IGNORECASE):
                if not re.search(r'/\*\+.*INDEX.*\*/', line, re.IGNORECASE):
                    # Check if it's a complex query that might benefit from hints
                    if len(line) > 100 or 'JOIN' in line.upper():
                        issues.append(CodeIssue(
                            line_number=line_num,
                            column=1,
                            severity=SeverityLevel.LOW,
                            category=CategoryType.PERFORMANCE,
                            rule_id="PERF_HINT001",
                            message="Consider adding optimizer hints for complex queries",
                            description="Complex queries may benefit from optimizer hints",
                            suggestion="Add appropriate /*+ INDEX(...) */ or other hints if needed",
                            code_snippet=line.strip()
                        ))
        
        # Check for potential Cartesian products
        for line_num, line in enumerate(lines, 1):
            if re.search(r'FROM\s+\w+\s*,\s*\w+', line, re.IGNORECASE):
                if not re.search(r'WHERE', ' '.join(lines[line_num-1:min(line_num+3, len(lines))]), re.IGNORECASE):
                    issues.append(CodeIssue(
                        line_number=line_num,
                        column=1,
                        severity=SeverityLevel.HIGH,
                        category=CategoryType.PERFORMANCE,
                        rule_id="PERF_CART001",
                        message="Potential Cartesian product detected",
                        description="Multiple tables in FROM clause without apparent JOIN condition",
                        suggestion="Add explicit JOIN conditions or WHERE clause",
                        code_snippet=line.strip()
                    ))
        
        return issues
    
    def _analyze_security_patterns(self, code: str, lines: List[str]) -> List[CodeIssue]:
        """Analyze code for security vulnerabilities"""
        issues = []
        
        # Check for dynamic SQL without bind variables
        for line_num, line in enumerate(lines, 1):
            if re.search(r'EXECUTE\s+IMMEDIATE\s+.*\|\|', line, re.IGNORECASE):
                if not re.search(r'USING\s+', line, re.IGNORECASE):
                    issues.append(CodeIssue(
                        line_number=line_num,
                        column=1,
                        severity=SeverityLevel.CRITICAL,
                        category=CategoryType.SECURITY,
                        rule_id="SEC_SQL001",
                        message="Dynamic SQL without bind variables",
                        description="Concatenating values into SQL strings creates injection risks",
                        suggestion="Use bind variables with USING clause",
                        code_snippet=line.strip()
                    ))
        
        # Check for password-related issues
        for line_num, line in enumerate(lines, 1):
            if re.search(r'password\s*=\s*[\'"][^\'"]*[\'"]', line, re.IGNORECASE):
                issues.append(CodeIssue(
                    line_number=line_num,
                    column=1,
                    severity=SeverityLevel.HIGH,
                    category=CategoryType.SECURITY,
                    rule_id="SEC_PWD001",
                    message="Hardcoded password detected",
                    description="Passwords should not be hardcoded in source code",
                    suggestion="Use external configuration or secure credential storage",
                    code_snippet="[PASSWORD REDACTED]"
                ))
        
        return issues
    
    def _analyze_structure(self, code: str, lines: List[str]) -> List[CodeIssue]:
        """Analyze code structure and organization"""
        issues = []
        
        # Check for missing error handling in PL/SQL blocks
        if 'BEGIN' in code.upper() and 'END' in code.upper():
            if 'EXCEPTION' not in code.upper():
                # Find the BEGIN line
                for line_num, line in enumerate(lines, 1):
                    if re.search(r'\bBEGIN\b', line, re.IGNORECASE):
                        issues.append(CodeIssue(
                            line_number=line_num,
                            column=1,
                            severity=SeverityLevel.MEDIUM,
                            category=CategoryType.BEST_PRACTICES,
                            rule_id="STRUCT001",
                            message="PL/SQL block missing exception handling",
                            description="PL/SQL blocks should include exception handling",
                            suggestion="Add EXCEPTION WHEN clause before END",
                            code_snippet=line.strip()
                        ))
                        break
        
        # Check for very long lines
        for line_num, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append(CodeIssue(
                    line_number=line_num,
                    column=121,
                    severity=SeverityLevel.LOW,
                    category=CategoryType.MAINTAINABILITY,
                    rule_id="STRUCT002",
                    message="Line too long",
                    description="Lines should be kept under 120 characters for readability",
                    suggestion="Break long lines into multiple lines",
                    code_snippet=line[:50] + "..." if len(line) > 50 else line
                ))
        
        return issues
    
    def _is_auto_fixable(self, rule_id: str) -> bool:
        """Determine if a rule violation can be automatically fixed"""
        auto_fixable_rules = {'SYN001', 'NAM001', 'STRUCT002'}
        return rule_id in auto_fixable_rules
    
    def _generate_fix(self, rule_id: str, line: str, match: re.Match) -> str:
        """Generate automatic fix for auto-fixable issues"""
        if rule_id == 'SYN001':  # Multiple semicolons
            return re.sub(r';\s*;', ';', line)
        elif rule_id == 'STRUCT002':  # Long lines
            # Simple line breaking (basic implementation)
            if len(line) > 120:
                return line[:100] + '\n' + '    ' + line[100:]
        
        return line
    
    def _generate_summary(self, issues: List[CodeIssue]) -> Dict[str, int]:
        """Generate summary statistics"""
        summary = {
            'total_issues': len(issues),
            'critical': 0,
            'high': 0,
            'medium': 0,
            'low': 0,
            'info': 0,
            'auto_fixable': 0
        }
        
        for issue in issues:
            summary[issue.severity.value] += 1
            if issue.auto_fixable:
                summary['auto_fixable'] += 1
        
        return summary
    
    def _calculate_score(self, issues: List[CodeIssue], total_lines: int) -> float:
        """Calculate overall code quality score (0-100)"""
        if total_lines == 0:
            return 100.0
        
        # Weight issues by severity
        weights = {
            SeverityLevel.CRITICAL: 10,
            SeverityLevel.HIGH: 5,
            SeverityLevel.MEDIUM: 2,
            SeverityLevel.LOW: 1,
            SeverityLevel.INFO: 0.5
        }
        
        total_weight = sum(weights[issue.severity] for issue in issues)
        
        # Calculate score based on issues per line of code
        issues_per_line = total_weight / total_lines
        score = max(0, 100 - (issues_per_line * 50))
        
        return round(score, 2)
    
    def _generate_recommendations(self, issues: List[CodeIssue], code_type: str) -> List[str]:
        """Generate high-level recommendations based on analysis"""
        recommendations = []
        
        # Count issues by category
        category_counts = {}
        for issue in issues:
            category_counts[issue.category] = category_counts.get(issue.category, 0) + 1
        
        # Generate recommendations based on most common issues
        if category_counts.get(CategoryType.PERFORMANCE, 0) > 2:
            recommendations.append("Focus on query optimization and index usage")
        
        if category_counts.get(CategoryType.SECURITY, 0) > 0:
            recommendations.append("Review security practices, especially around SQL injection and privilege management")
        
        if category_counts.get(CategoryType.BEST_PRACTICES, 0) > 3:
            recommendations.append("Improve error handling and transaction management")
        
        if code_type == "PL/SQL" and category_counts.get(CategoryType.MAINTAINABILITY, 0) > 2:
            recommendations.append("Consider refactoring for better code organization and readability")
        
        if not recommendations:
            recommendations.append("Code follows Oracle best practices well")
        
        return recommendations


class OracleCodeReviewAgent:
    """Main Oracle Code Review AI Agent"""
    
    def __init__(self):
        self.analyzer = OracleCodeAnalyzer()
        logger.info("Oracle Code Review Agent initialized")
    
    def review_code(self, code: str, file_name: str = "unknown") -> ReviewResult:
        """Main entry point for code review"""
        try:
            logger.info(f"Starting code review for {file_name}")
            
            # Validate input
            if not code or not code.strip():
                raise ValueError("Code cannot be empty")
            
            # Perform analysis
            result = self.analyzer.analyze_code(code, file_name)
            
            logger.info(f"Analysis complete. Found {len(result.issues)} issues")
            return result
            
        except Exception as e:
            logger.error(f"Error during code review: {str(e)}")
            raise
    
    def review_file(self, file_path: str) -> ReviewResult:
        """Review code from a file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            
            return self.review_code(code, file_path)
            
        except FileNotFoundError:
            raise FileNotFoundError(f"File not found: {file_path}")
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {str(e)}")
            raise
    
    def generate_report(self, result: ReviewResult, format_type: str = "detailed") -> str:
        """Generate formatted report from review result"""
        if format_type == "summary":
            return self._generate_summary_report(result)
        elif format_type == "json":
            return self._generate_json_report(result)
        else:
            return self._generate_detailed_report(result)
    
    def _generate_detailed_report(self, result: ReviewResult) -> str:
        """Generate detailed text report"""
        report = []
        report.append("=" * 80)
        report.append("ORACLE CODE REVIEW REPORT")
        report.append("=" * 80)
        report.append(f"File: {result.file_name}")
        report.append(f"Code Type: {result.code_type}")
        report.append(f"Timestamp: {result.timestamp}")
        report.append(f"Overall Score: {result.overall_score}/100")
        report.append("")
        
        # Summary
        report.append("SUMMARY")
        report.append("-" * 40)
        for severity, count in result.summary.items():
            if severity != 'total_issues' and count > 0:
                report.append(f"{severity.upper()}: {count}")
        report.append("")
        
        # Issues by category
        if result.issues:
            categories = {}
            for issue in result.issues:
                if issue.category not in categories:
                    categories[issue.category] = []
                categories[issue.category].append(issue)
            
            for category, issues in categories.items():
                report.append(f"{category.value.upper().replace('_', ' ')} ISSUES")
                report.append("-" * 40)
                
                for issue in sorted(issues, key=lambda x: (x.severity.value, x.line_number)):
                    report.append(f"Line {issue.line_number}: [{issue.severity.value.upper()}] {issue.message}")
                    report.append(f"  Description: {issue.description}")
                    report.append(f"  Suggestion: {issue.suggestion}")
                    report.append(f"  Code: {issue.code_snippet}")
                    if issue.auto_fixable and issue.fix_code:
                        report.append(f"  Auto-fix: {issue.fix_code.strip()}")
                    report.append("")
        
        # Recommendations
        if result.recommendations:
            report.append("RECOMMENDATIONS")
            report.append("-" * 40)
            for i, rec in enumerate(result.recommendations, 1):
                report.append(f"{i}. {rec}")
            report.append("")
        
        report.append("=" * 80)
        return "\n".join(report)
    
    def _generate_summary_report(self, result: ReviewResult) -> str:
        """Generate brief summary report"""
        return f"""
Oracle Code Review Summary for {result.file_name}
Score: {result.overall_score}/100
Issues: {result.summary['total_issues']} total 
- Critical: {result.summary['critical']}
- High: {result.summary['high']}
- Medium: {result.summary['medium']}
- Low: {result.summary['low']}
Auto-fixable: {result.summary['auto_fixable']}
"""
    
    def _generate_json_report(self, result: ReviewResult) -> str:
        """Generate JSON report"""
        # Convert dataclass to dict with enum handling
        def convert_to_dict(obj):
            if hasattr(obj, '__dict__'):
                result_dict = {}
                for key, value in obj.__dict__.items():
                    if isinstance(value, Enum):
                        result_dict[key] = value.value
                    elif isinstance(value, list):
                        result_dict[key] = [convert_to_dict(item) for item in value]
                    else:
                        result_dict[key] = value
                return result_dict
            return obj
        
        return json.dumps(convert_to_dict(result), indent=2)


# Example usage and testing
if __name__ == "__main__":
    agent = OracleCodeReviewAgent()
    
    # Test with sample Oracle code
    sample_code = """
    SELECT * FROM employees WHERE UPPER(last_name) = 'SMITH';
    
    CREATE PROCEDURE update_salary(emp_id NUMBER, new_salary NUMBER) AS
    BEGIN
        EXECUTE IMMEDIATE 'UPDATE employees SET salary = ' || new_salary || ' WHERE employee_id = ' || emp_id;
        COMMIT;
    END;
    
    GRANT ALL PRIVILEGES ON employees TO public;
    """
    
    result = agent.review_code(sample_code, "sample.sql")
    print(agent.generate_report(result, "detailed"))