"""
Oracle Rules Engine

Extended rules and patterns for comprehensive Oracle code analysis.
This module contains detailed rules for various Oracle database development scenarios.
"""

import re
from typing import Dict, List, Pattern, Any
from oracle_code_review_agent import SeverityLevel, CategoryType


class OracleRulesEngine:
    """Extended rules engine for Oracle code analysis"""
    
    def __init__(self):
        self.advanced_rules = self._load_advanced_rules()
        self.performance_patterns = self._load_performance_patterns()
        self.security_patterns = self._load_security_patterns()
        self.plsql_patterns = self._load_plsql_patterns()
    
    def _load_advanced_rules(self) -> Dict[str, Dict]:
        """Load comprehensive Oracle coding rules"""
        return {
            # Advanced Performance Rules
            'PERF004': {
                'pattern': r'ORDER\s+BY\s+.*DBMS_RANDOM',
                'severity': SeverityLevel.HIGH,
                'category': CategoryType.PERFORMANCE,
                'message': 'Using DBMS_RANDOM in ORDER BY is inefficient',
                'description': 'DBMS_RANDOM.VALUE in ORDER BY causes full table scan',
                'suggestion': 'Use SAMPLE clause or alternative randomization methods'
            },
            'PERF005': {
                'pattern': r'WHERE.*TO_CHAR\(.*\)\s*=',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.PERFORMANCE,
                'message': 'TO_CHAR function in WHERE clause may prevent index usage',
                'description': 'Converting dates/numbers to strings in WHERE can impact performance',
                'suggestion': 'Compare using native data types when possible'
            },
            'PERF006': {
                'pattern': r'EXISTS\s*\(\s*SELECT\s+\*',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.PERFORMANCE,
                'message': 'Use SELECT 1 instead of SELECT * in EXISTS',
                'description': 'EXISTS only checks for row existence, not column values',
                'suggestion': 'Replace SELECT * with SELECT 1 in EXISTS clauses'
            },
            'PERF007': {
                'pattern': r'DISTINCT.*ORDER\s+BY',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.PERFORMANCE,
                'message': 'DISTINCT with ORDER BY may cause performance issues',
                'description': 'DISTINCT and ORDER BY together can be expensive operations',
                'suggestion': 'Consider if both DISTINCT and ORDER BY are necessary'
            },
            
            # Advanced Security Rules
            'SEC004': {
                'pattern': r'DBMS_OUTPUT\.PUT_LINE.*\|\|',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.SECURITY,
                'message': 'Potential information disclosure in DBMS_OUTPUT',
                'description': 'Concatenating sensitive data in debug output',
                'suggestion': 'Avoid outputting sensitive information in debug statements'
            },
            'SEC005': {
                'pattern': r'CREATE\s+USER.*DEFAULT\s+TABLESPACE\s+SYSTEM',
                'severity': SeverityLevel.HIGH,
                'category': CategoryType.SECURITY,
                'message': 'User created with SYSTEM tablespace',
                'description': 'Users should not use SYSTEM tablespace as default',
                'suggestion': 'Create dedicated tablespace for user objects'
            },
            'SEC006': {
                'pattern': r'DBMS_SQL\.PARSE.*\|\|',
                'severity': SeverityLevel.CRITICAL,
                'category': CategoryType.SECURITY,
                'message': 'Dynamic SQL in DBMS_SQL.PARSE without validation',
                'description': 'DBMS_SQL with string concatenation creates injection risks',
                'suggestion': 'Use bind variables or DBMS_ASSERT for input validation'
            },
            
            # PL/SQL Specific Rules
            'PLSQL001': {
                'pattern': r'CURSOR.*FOR\s+SELECT.*WHERE.*=\s*:',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Consider using cursor FOR loop with parameters',
                'description': 'Parameterized cursors are more flexible and reusable',
                'suggestion': 'Define cursor with parameters for better reusability'
            },
            'PLSQL002': {
                'pattern': r'PRAGMA\s+AUTONOMOUS_TRANSACTION',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Autonomous transaction detected',
                'description': 'Autonomous transactions should be used carefully',
                'suggestion': 'Ensure autonomous transaction is necessary and properly handled'
            },
            'PLSQL003': {
                'pattern': r'BULK\s+COLLECT.*LIMIT\s+\d+',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.PERFORMANCE,
                'message': 'Good use of BULK COLLECT with LIMIT',
                'description': 'This is a positive pattern for processing large datasets',
                'suggestion': 'Continue using BULK COLLECT with appropriate LIMIT values'
            },
            'PLSQL004': {
                'pattern': r'FOR\s+\w+\s+IN\s+\d+\.\.\d+\s+LOOP',
                'severity': SeverityLevel.INFO,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Numeric FOR loop detected',
                'description': 'Ensure loop bounds are appropriate for the use case',
                'suggestion': 'Consider if cursor-based iteration might be more appropriate'
            },
            
            # Data Type and Declaration Rules
            'DATA001': {
                'pattern': r'VARCHAR2\(\d{1,2}\)',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Very small VARCHAR2 size',
                'description': 'Small VARCHAR2 sizes may cause truncation issues',
                'suggestion': 'Consider if the size is adequate for future data growth'
            },
            'DATA002': {
                'pattern': r'NUMBER\(\d{1,2},\d+\)',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'NUMBER precision may be too small',
                'description': 'Consider if NUMBER precision is adequate',
                'suggestion': 'Review numeric precision requirements'
            },
            'DATA003': {
                'pattern': r'DATE.*DEFAULT\s+SYSDATE',
                'severity': SeverityLevel.INFO,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Good practice: Using SYSDATE default for DATE column',
                'description': 'Using SYSDATE as default is a good practice for audit columns',
                'suggestion': 'Consider adding NOT NULL constraint if appropriate'
            },
            
            # Index and Constraint Rules
            'IDX001': {
                'pattern': r'CREATE\s+INDEX.*ON.*\(.*,.*,.*,.*,',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.PERFORMANCE,
                'message': 'Index with many columns detected',
                'description': 'Indexes with many columns may have diminishing returns',
                'suggestion': 'Consider if all columns in the index are necessary'
            },
            'IDX002': {
                'pattern': r'CREATE\s+UNIQUE\s+INDEX.*ON.*\(',
                'severity': SeverityLevel.INFO,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Unique index created',
                'description': 'Unique indexes enforce data integrity',
                'suggestion': 'Ensure unique constraint is business requirement'
            },
            
            # Transaction and Locking Rules
            'TRANS001': {
                'pattern': r'LOCK\s+TABLE.*IN\s+EXCLUSIVE\s+MODE',
                'severity': SeverityLevel.HIGH,
                'category': CategoryType.PERFORMANCE,
                'message': 'Exclusive table lock detected',
                'description': 'Exclusive locks can cause blocking and performance issues',
                'suggestion': 'Consider row-level locking or alternative approaches'
            },
            'TRANS002': {
                'pattern': r'SET\s+TRANSACTION\s+ISOLATION\s+LEVEL\s+SERIALIZABLE',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.PERFORMANCE,
                'message': 'Serializable isolation level may cause contention',
                'description': 'Serializable isolation can lead to increased rollbacks',
                'suggestion': 'Ensure serializable isolation is required for the use case'
            },
            
            # Error Handling Rules
            'ERR001': {
                'pattern': r'RAISE_APPLICATION_ERROR\s*\(\s*-?\d+',
                'severity': SeverityLevel.INFO,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Custom error handling detected',
                'description': 'Good practice: Using RAISE_APPLICATION_ERROR for custom errors',
                'suggestion': 'Ensure error numbers are in valid range (-20000 to -20999)'
            },
            'ERR002': {
                'pattern': r'WHEN\s+OTHERS\s+THEN\s+RAISE',
                'severity': SeverityLevel.MEDIUM,
                'category': CategoryType.BEST_PRACTICES,
                'message': 'Generic exception re-raising',
                'description': 'Re-raising WHEN OTHERS may mask specific errors',
                'suggestion': 'Consider handling specific exceptions or adding logging'
            },
            
            # Documentation and Comments
            'DOC001': {
                'pattern': r'CREATE\s+(?:PROCEDURE|FUNCTION|PACKAGE)(?:(?!--).)*$',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.DOCUMENTATION,
                'message': 'Missing header comment for procedure/function',
                'description': 'Procedures and functions should have descriptive comments',
                'suggestion': 'Add header comment describing purpose, parameters, and return values'
            },
            'DOC002': {
                'pattern': r'PARAMETER.*IN\s+\w+(?:(?!--).)*$',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.DOCUMENTATION,
                'message': 'Parameter without comment',
                'description': 'Parameters should be documented for clarity',
                'suggestion': 'Add inline comments describing parameter purpose'
            }
        }
    
    def _load_performance_patterns(self) -> List[Dict]:
        """Load performance-specific analysis patterns"""
        return [
            {
                'name': 'Nested Loop Join Hint',
                'pattern': r'/\*\+.*USE_NL.*\*/',
                'check_function': self._check_nested_loop_appropriateness,
                'severity': SeverityLevel.MEDIUM
            },
            {
                'name': 'Full Table Scan',
                'pattern': r'WHERE.*!=|WHERE.*<>',
                'check_function': self._check_inequality_index_usage,
                'severity': SeverityLevel.MEDIUM
            },
            {
                'name': 'Subquery in SELECT',
                'pattern': r'SELECT.*\(.*SELECT.*\).*FROM',
                'check_function': self._check_scalar_subquery_performance,
                'severity': SeverityLevel.LOW
            }
        ]
    
    def _load_security_patterns(self) -> List[Dict]:
        """Load security-specific analysis patterns"""
        return [
            {
                'name': 'Dynamic Privilege Grant',
                'pattern': r'EXECUTE\s+IMMEDIATE.*GRANT',
                'check_function': self._check_dynamic_privilege_grant,
                'severity': SeverityLevel.HIGH
            },
            {
                'name': 'Unencrypted Connection',
                'pattern': r'CREATE\s+DATABASE\s+LINK.*HOST',
                'check_function': self._check_database_link_security,
                'severity': SeverityLevel.MEDIUM
            }
        ]
    
    def _load_plsql_patterns(self) -> List[Dict]:
        """Load PL/SQL specific patterns"""
        return [
            {
                'name': 'Exception Propagation',
                'pattern': r'EXCEPTION.*WHEN.*THEN.*RAISE',
                'check_function': self._check_exception_handling,
                'severity': SeverityLevel.INFO
            },
            {
                'name': 'Cursor Management',
                'pattern': r'OPEN.*CURSOR|FETCH.*INTO',
                'check_function': self._check_cursor_management,
                'severity': SeverityLevel.MEDIUM
            }
        ]
    
    # Check functions for advanced pattern analysis
    def _check_nested_loop_appropriateness(self, code: str, match: re.Match) -> bool:
        """Check if nested loop hint is appropriate for the query"""
        # Simple heuristic: check if tables are small or have good join conditions
        return 'SMALL' in code.upper() or 'PRIMARY KEY' in code.upper()
    
    def _check_inequality_index_usage(self, code: str, match: re.Match) -> bool:
        """Check if inequality operations might benefit from index hints"""
        return 'INDEX' not in code.upper()
    
    def _check_scalar_subquery_performance(self, code: str, match: re.Match) -> bool:
        """Check if scalar subquery might be better as JOIN"""
        return 'JOIN' not in code.upper()
    
    def _check_dynamic_privilege_grant(self, code: str, match: re.Match) -> bool:
        """Check for security issues in dynamic privilege grants"""
        return 'DBMS_ASSERT' not in code.upper()
    
    def _check_database_link_security(self, code: str, match: re.Match) -> bool:
        """Check database link security configuration"""
        return 'TCPS' not in code.upper()  # Check for secure connection
    
    def _check_exception_handling(self, code: str, match: re.Match) -> bool:
        """Check exception handling patterns"""
        return 'LOG' in code.upper() or 'DBMS_OUTPUT' in code.upper()
    
    def _check_cursor_management(self, code: str, match: re.Match) -> bool:
        """Check proper cursor management"""
        return 'CLOSE' in code.upper()
    
    def get_rule_by_code_type(self, code_type: str) -> Dict[str, Dict]:
        """Get rules specific to code type"""
        base_rules = self.advanced_rules.copy()
        
        if code_type == "PL/SQL":
            # Add PL/SQL specific rules
            base_rules.update({
                'PLSQL005': {
                    'pattern': r'FORALL.*SAVE\s+EXCEPTIONS',
                    'severity': SeverityLevel.INFO,
                    'category': CategoryType.BEST_PRACTICES,
                    'message': 'Good use of FORALL with SAVE EXCEPTIONS',
                    'description': 'SAVE EXCEPTIONS allows partial processing of bulk operations',
                    'suggestion': 'Ensure proper exception handling for failed operations'
                },
                'PLSQL006': {
                    'pattern': r'TYPE.*IS\s+TABLE\s+OF.*INDEX\s+BY\s+BINARY_INTEGER',
                    'severity': SeverityLevel.LOW,
                    'category': CategoryType.BEST_PRACTICES,
                    'message': 'Consider using PLS_INTEGER instead of BINARY_INTEGER',
                    'description': 'PLS_INTEGER is more efficient than BINARY_INTEGER',
                    'suggestion': 'Replace BINARY_INTEGER with PLS_INTEGER for better performance'
                }
            })
        
        elif code_type == "DDL":
            # Add DDL specific rules
            base_rules.update({
                'DDL001': {
                    'pattern': r'CREATE\s+TABLE.*WITHOUT\s+PRIMARY\s+KEY',
                    'severity': SeverityLevel.MEDIUM,
                    'category': CategoryType.BEST_PRACTICES,
                    'message': 'Table created without primary key',
                    'description': 'Tables should have primary keys for data integrity',
                    'suggestion': 'Add a primary key constraint to the table'
                },
                'DDL002': {
                    'pattern': r'ALTER\s+TABLE.*ADD\s+CONSTRAINT.*FOREIGN\s+KEY.*NOT\s+VALIDATED',
                    'severity': SeverityLevel.MEDIUM,
                    'category': CategoryType.BEST_PRACTICES,
                    'message': 'Foreign key constraint added without validation',
                    'description': 'Unvalidated constraints may contain invalid data',
                    'suggestion': 'Validate the constraint after creation if data quality is assured'
                }
            })
        
        return base_rules
    
    def analyze_query_complexity(self, code: str) -> Dict[str, Any]:
        """Analyze query complexity metrics"""
        metrics = {
            'join_count': len(re.findall(r'\bJOIN\b', code, re.IGNORECASE)),
            'subquery_count': len(re.findall(r'\(\s*SELECT', code, re.IGNORECASE)),
            'union_count': len(re.findall(r'\bUNION\b', code, re.IGNORECASE)),
            'aggregate_count': len(re.findall(r'\b(?:COUNT|SUM|AVG|MAX|MIN)\s*\(', code, re.IGNORECASE)),
            'window_function_count': len(re.findall(r'\bOVER\s*\(', code, re.IGNORECASE)),
            'case_count': len(re.findall(r'\bCASE\b', code, re.IGNORECASE)),
            'complexity_score': 0
        }
        
        # Calculate complexity score
        metrics['complexity_score'] = (
            metrics['join_count'] * 2 +
            metrics['subquery_count'] * 3 +
            metrics['union_count'] * 2 +
            metrics['aggregate_count'] * 1 +
            metrics['window_function_count'] * 2 +
            metrics['case_count'] * 1
        )
        
        return metrics
    
    def suggest_optimizations(self, code: str, complexity_metrics: Dict) -> List[str]:
        """Suggest optimizations based on code analysis"""
        suggestions = []
        
        if complexity_metrics['join_count'] > 5:
            suggestions.append("Consider breaking complex joins into smaller, indexed views")
        
        if complexity_metrics['subquery_count'] > 3:
            suggestions.append("Review subqueries for potential conversion to JOINs")
        
        if complexity_metrics['complexity_score'] > 15:
            suggestions.append("High complexity detected - consider refactoring into smaller procedures")
        
        # Check for specific optimization opportunities
        if re.search(r'WHERE.*OR.*OR', code, re.IGNORECASE):
            suggestions.append("Multiple OR conditions may benefit from UNION ALL approach")
        
        if re.search(r'GROUP\s+BY.*HAVING.*COUNT', code, re.IGNORECASE):
            suggestions.append("Consider if filtering can be moved to WHERE clause for better performance")
        
        return suggestions


class OracleCodeFormatter:
    """Oracle code formatting and style checker"""
    
    def __init__(self):
        self.formatting_rules = self._load_formatting_rules()
    
    def _load_formatting_rules(self) -> Dict[str, Dict]:
        """Load code formatting rules"""
        return {
            'FMT001': {
                'pattern': r'(?:SELECT|FROM|WHERE|ORDER|GROUP)\s+',
                'severity': SeverityLevel.LOW,
                'category': CategoryType.MAINTAINABILITY,
                'message': 'SQL keywords should be uppercase',
                'description': 'Consistent keyword casing improves readability',
                'suggestion': 'Use uppercase for SQL keywords'
            },
            'FMT002': {
                'pattern': r',\w',  # Comma without space
                'severity': SeverityLevel.LOW,
                'category': CategoryType.MAINTAINABILITY,
                'message': 'Missing space after comma',
                'description': 'Spaces after commas improve readability',
                'suggestion': 'Add space after comma in column lists'
            },
            'FMT003': {
                'pattern': r'^\s*(?:AND|OR)\s+',
                'severity': SeverityLevel.INFO,
                'category': CategoryType.MAINTAINABILITY,
                'message': 'Good practice: AND/OR at beginning of line',
                'description': 'Leading AND/OR improves readability in complex conditions',
                'suggestion': 'Continue this formatting practice'
            }
        }
    
    def check_formatting(self, code: str) -> List[Dict]:
        """Check code formatting against style guidelines"""
        formatting_issues = []
        lines = code.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for rule_id, rule in self.formatting_rules.items():
                if re.search(rule['pattern'], line, re.IGNORECASE):
                    formatting_issues.append({
                        'line': line_num,
                        'rule': rule_id,
                        'message': rule['message'],
                        'suggestion': rule['suggestion'],
                        'code': line.strip()
                    })
        
        return formatting_issues
    
    def auto_format(self, code: str) -> str:
        """Automatically format Oracle code"""
        formatted_code = code
        
        # Basic formatting improvements
        # Uppercase SQL keywords
        keywords = ['SELECT', 'FROM', 'WHERE', 'ORDER BY', 'GROUP BY', 'HAVING', 
                   'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP']
        
        for keyword in keywords:
            pattern = r'\b' + keyword.replace(' ', r'\s+') + r'\b'
            formatted_code = re.sub(pattern, keyword, formatted_code, flags=re.IGNORECASE)
        
        # Add spaces after commas
        formatted_code = re.sub(r',(\w)', r', \1', formatted_code)
        
        # Proper indentation for PL/SQL blocks
        formatted_code = self._format_plsql_blocks(formatted_code)
        
        return formatted_code
    
    def _format_plsql_blocks(self, code: str) -> str:
        """Format PL/SQL block structure"""
        lines = code.split('\n')
        formatted_lines = []
        indent_level = 0
        
        for line in lines:
            stripped = line.strip()
            
            # Decrease indent for END, EXCEPTION, etc.
            if re.match(r'(?:END|EXCEPTION|ELSIF|ELSE)\b', stripped, re.IGNORECASE):
                indent_level = max(0, indent_level - 1)
            
            # Add indented line
            formatted_lines.append('    ' * indent_level + stripped)
            
            # Increase indent for BEGIN, IF, LOOP, etc.
            if re.match(r'(?:BEGIN|IF|LOOP|FOR|WHILE|DECLARE)\b', stripped, re.IGNORECASE):
                indent_level += 1
            elif re.match(r'(?:THEN|ELSE|EXCEPTION)\b', stripped, re.IGNORECASE):
                indent_level += 1
        
        return '\n'.join(formatted_lines)


# Export classes for use in main agent
__all__ = ['OracleRulesEngine', 'OracleCodeFormatter']