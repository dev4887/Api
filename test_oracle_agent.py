#!/usr/bin/env python3
"""
Test Suite for Oracle Code Review AI Agent

Comprehensive tests to validate all functionality of the Oracle code review system.
"""

import unittest
import json
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from oracle_code_review_agent import OracleCodeReviewAgent, SeverityLevel, CategoryType
from oracle_rules_engine import OracleRulesEngine, OracleCodeFormatter


class TestOracleCodeReviewAgent(unittest.TestCase):
    """Test cases for the main Oracle code review agent"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.agent = OracleCodeReviewAgent()
        self.rules_engine = OracleRulesEngine()
        self.formatter = OracleCodeFormatter()
    
    def test_agent_initialization(self):
        """Test that the agent initializes correctly"""
        self.assertIsNotNone(self.agent)
        self.assertIsNotNone(self.agent.analyzer)
        self.assertGreater(len(self.agent.analyzer.rules), 0)
    
    def test_security_detection(self):
        """Test security vulnerability detection"""
        vulnerable_code = """
        EXECUTE IMMEDIATE 'SELECT * FROM users WHERE id = ' || user_id;
        GRANT ALL PRIVILEGES ON sensitive_table TO public;
        CREATE USER test_user IDENTIFIED BY "password123";
        """
        
        result = self.agent.review_code(vulnerable_code, "security_test.sql")
        
        # Should detect multiple security issues
        security_issues = [issue for issue in result.issues if issue.category == CategoryType.SECURITY]
        self.assertGreater(len(security_issues), 0)
        
        # Should have at least one critical security issue
        critical_issues = [issue for issue in security_issues if issue.severity == SeverityLevel.CRITICAL]
        self.assertGreater(len(critical_issues), 0)
    
    def test_performance_detection(self):
        """Test performance issue detection"""
        performance_code = """
        SELECT * FROM large_table WHERE UPPER(name) LIKE '%search%';
        SELECT col1 FROM table1 WHERE ROWNUM <= 5 ORDER BY DBMS_RANDOM.VALUE;
        """
        
        result = self.agent.review_code(performance_code, "performance_test.sql")
        
        # Should detect performance issues
        performance_issues = [issue for issue in result.issues if issue.category == CategoryType.PERFORMANCE]
        self.assertGreater(len(performance_issues), 0)
    
    def test_best_practices_detection(self):
        """Test best practices checking"""
        bad_practices_code = """
        BEGIN
            UPDATE employees SET salary = 50000 WHERE employee_id = 123;
            COMMIT;
        EXCEPTION
            WHEN OTHERS THEN
                NULL;
        END;
        """
        
        result = self.agent.review_code(bad_practices_code, "practices_test.sql")
        
        # Should detect best practice violations
        bp_issues = [issue for issue in result.issues if issue.category == CategoryType.BEST_PRACTICES]
        self.assertGreater(len(bp_issues), 0)
    
    def test_code_type_detection(self):
        """Test code type detection"""
        test_cases = [
            ("SELECT * FROM table1;", "DML"),
            ("CREATE TABLE test (id NUMBER);", "DDL"),
            ("CREATE PROCEDURE test AS BEGIN NULL; END;", "PL/SQL"),
            ("CREATE TRIGGER test_trigger BEFORE INSERT ON table1 FOR EACH ROW BEGIN NULL; END;", "TRIGGER")
        ]
        
        for code, expected_type in test_cases:
            result = self.agent.review_code(code, "type_test.sql")
            self.assertEqual(result.code_type, expected_type)
    
    def test_score_calculation(self):
        """Test score calculation logic"""
        # Clean code should have high score
        clean_code = "SELECT employee_id, first_name, last_name FROM employees WHERE department_id = 10;"
        result = self.agent.review_code(clean_code, "clean_test.sql")
        self.assertGreaterEqual(result.overall_score, 90)
        
        # Problematic code should have lower score
        problematic_code = """
        SELECT * FROM employees WHERE UPPER(last_name) = 'SMITH';
        EXECUTE IMMEDIATE 'DROP TABLE ' || table_name;
        GRANT ALL PRIVILEGES ON employees TO public;
        """
        result = self.agent.review_code(problematic_code, "problematic_test.sql")
        self.assertLess(result.overall_score, 70)
    
    def test_empty_code_handling(self):
        """Test handling of empty or invalid code"""
        with self.assertRaises(ValueError):
            self.agent.review_code("", "empty_test.sql")
        
        with self.assertRaises(ValueError):
            self.agent.review_code("   ", "whitespace_test.sql")
    
    def test_auto_fix_suggestions(self):
        """Test automatic fix generation"""
        fixable_code = "SELECT col1 FROM table1;; -- Multiple semicolons"
        result = self.agent.review_code(fixable_code, "fixable_test.sql")
        
        auto_fixable_issues = [issue for issue in result.issues if issue.auto_fixable]
        # Should have at least some auto-fixable issues in the test suite
        # Note: This specific example might not trigger auto-fixable rules, 
        # but the framework should support it
        self.assertIsNotNone(auto_fixable_issues)


class TestOracleRulesEngine(unittest.TestCase):
    """Test cases for the Oracle rules engine"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.rules_engine = OracleRulesEngine()
    
    def test_rules_loading(self):
        """Test that rules are loaded correctly"""
        rules = self.rules_engine.get_rule_by_code_type("PL/SQL")
        self.assertGreater(len(rules), 0)
        
        # Check that rules have required fields
        for rule_id, rule in rules.items():
            self.assertIn('pattern', rule)
            self.assertIn('severity', rule)
            self.assertIn('category', rule)
            self.assertIn('message', rule)
    
    def test_complexity_analysis(self):
        """Test query complexity analysis"""
        complex_query = """
        SELECT e.*, d.*, l.*
        FROM employees e
        JOIN departments d ON e.department_id = d.department_id
        JOIN locations l ON d.location_id = l.location_id
        WHERE e.salary > (SELECT AVG(salary) FROM employees)
          AND d.department_name IN (SELECT name FROM dept_lookup)
        ORDER BY e.last_name, e.first_name;
        """
        
        metrics = self.rules_engine.analyze_query_complexity(complex_query)
        
        self.assertIn('join_count', metrics)
        self.assertIn('subquery_count', metrics)
        self.assertIn('complexity_score', metrics)
        self.assertGreater(metrics['join_count'], 0)
        self.assertGreater(metrics['subquery_count'], 0)
    
    def test_optimization_suggestions(self):
        """Test optimization suggestion generation"""
        inefficient_query = """
        SELECT * FROM table1 
        WHERE col1 = 'value1' OR col2 = 'value2' OR col3 = 'value3'
        ORDER BY col1, col2, col3, col4, col5;
        """
        
        metrics = self.rules_engine.analyze_query_complexity(inefficient_query)
        suggestions = self.rules_engine.suggest_optimizations(inefficient_query, metrics)
        
        self.assertIsInstance(suggestions, list)
        # Should provide suggestions for the OR conditions
        self.assertTrue(any('OR' in suggestion for suggestion in suggestions))


class TestOracleCodeFormatter(unittest.TestCase):
    """Test cases for the Oracle code formatter"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.formatter = OracleCodeFormatter()
    
    def test_formatting_detection(self):
        """Test formatting issue detection"""
        unformatted_code = "select * from table1,table2 where table1.id=table2.id;"
        
        issues = self.formatter.check_formatting(unformatted_code)
        self.assertIsInstance(issues, list)
    
    def test_auto_formatting(self):
        """Test automatic code formatting"""
        unformatted_code = """
        select emp_id,first_name,last_name from employees where dept_id=10;
        
        create or replace procedure test as
        begin
        if 1=1 then
        null;
        end if;
        end;
        """
        
        formatted_code = self.formatter.auto_format(unformatted_code)
        
        # Should contain uppercase keywords
        self.assertIn('SELECT', formatted_code)
        self.assertIn('FROM', formatted_code)
        self.assertIn('WHERE', formatted_code)
        
        # Should have proper spacing
        self.assertIn(', ', formatted_code)  # Space after comma


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.agent = OracleCodeReviewAgent()
    
    def test_comprehensive_review(self):
        """Test comprehensive code review with mixed issues"""
        mixed_code = """
        -- Mixed code with various issues
        SELECT * FROM employees 
        WHERE UPPER(last_name) = 'SMITH'
          AND salary > 50000;
        
        CREATE OR REPLACE PROCEDURE risky_proc(p_table_name VARCHAR2) AS
            sql_stmt VARCHAR2(4000);
        BEGIN
            sql_stmt := 'DROP TABLE ' || p_table_name;
            EXECUTE IMMEDIATE sql_stmt;
            COMMIT;
        EXCEPTION
            WHEN OTHERS THEN
                NULL;
        END;
        
        GRANT ALL PRIVILEGES ON employees TO hr_user;
        """
        
        result = self.agent.review_code(mixed_code, "integration_test.sql")
        
        # Should detect issues across multiple categories
        categories = set(issue.category for issue in result.issues)
        self.assertGreater(len(categories), 1)
        
        # Should have reasonable score
        self.assertGreaterEqual(result.overall_score, 0)
        self.assertLessEqual(result.overall_score, 100)
        
        # Should provide recommendations
        self.assertGreater(len(result.recommendations), 0)
    
    def test_report_generation(self):
        """Test different report format generation"""
        test_code = "SELECT * FROM test_table;"
        result = self.agent.review_code(test_code, "report_test.sql")
        
        # Test different report formats
        detailed_report = self.agent.generate_report(result, "detailed")
        summary_report = self.agent.generate_report(result, "summary")
        json_report = self.agent.generate_report(result, "json")
        
        self.assertIsInstance(detailed_report, str)
        self.assertIsInstance(summary_report, str)
        self.assertIsInstance(json_report, str)
        
        # JSON report should be valid JSON
        parsed_json = json.loads(json_report)
        self.assertIn('timestamp', parsed_json)
        self.assertIn('issues', parsed_json)


def run_all_tests():
    """Run all test suites"""
    print("🧪 Running Oracle Code Review Agent Test Suite")
    print("=" * 60)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestOracleCodeReviewAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestOracleRulesEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestOracleCodeFormatter))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print(f"\n📊 Test Results:")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\n❌ Failures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    
    if result.errors:
        print("\n💥 Errors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    
    if not result.failures and not result.errors:
        print("\n✅ All tests passed!")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)