#!/usr/bin/env python3
"""
Usage Examples for Oracle Code Review AI Agent

This file demonstrates various ways to use the Oracle code review agent
for different types of Oracle database code analysis.
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from oracle_code_review_agent import OracleCodeReviewAgent
from oracle_rules_engine import OracleRulesEngine, OracleCodeFormatter


def example_1_basic_sql_review():
    """Example 1: Basic SQL query review"""
    print("\n🔍 Example 1: Basic SQL Query Review")
    print("-" * 50)
    
    agent = OracleCodeReviewAgent()
    
    sql_code = """
    SELECT * FROM employees 
    WHERE UPPER(last_name) = 'SMITH'
      AND department_id = 10;
    """
    
    result = agent.review_code(sql_code, "basic_query.sql")
    print(agent.generate_report(result, "detailed"))


def example_2_plsql_procedure_review():
    """Example 2: PL/SQL procedure security and best practices review"""
    print("\n🔒 Example 2: PL/SQL Procedure Review")
    print("-" * 50)
    
    agent = OracleCodeReviewAgent()
    
    plsql_code = """
    CREATE OR REPLACE PROCEDURE manage_employee_data(
        p_action VARCHAR2,
        p_employee_id NUMBER,
        p_data VARCHAR2
    ) AS
        sql_stmt VARCHAR2(4000);
    BEGIN
        -- Dangerous dynamic SQL
        sql_stmt := 'UPDATE employees SET notes = ''' || p_data || 
                   ''' WHERE employee_id = ' || p_employee_id;
        EXECUTE IMMEDIATE sql_stmt;
        
        IF p_action = 'DELETE' THEN
            sql_stmt := 'DELETE FROM employees WHERE employee_id = ' || p_employee_id;
            EXECUTE IMMEDIATE sql_stmt;
        END IF;
        
        COMMIT;
    EXCEPTION
        WHEN OTHERS THEN
            NULL; -- Silent failure
    END;
    """
    
    result = agent.review_code(plsql_code, "employee_procedure.sql")
    print(agent.generate_report(result, "detailed"))


def example_3_ddl_review():
    """Example 3: DDL (Data Definition Language) review"""
    print("\n🏗️ Example 3: DDL Schema Review")
    print("-" * 50)
    
    agent = OracleCodeReviewAgent()
    
    ddl_code = """
    -- Create user with security issues
    CREATE USER app_user IDENTIFIED BY "simplepass123"
    DEFAULT TABLESPACE system
    QUOTA UNLIMITED ON system;
    
    -- Grant excessive privileges
    GRANT ALL PRIVILEGES ON hr.employees TO app_user;
    GRANT DBA TO app_user;
    
    -- Table without primary key
    CREATE TABLE user_sessions (
        session_id VARCHAR2(32),
        user_id NUMBER,
        login_time DATE DEFAULT SYSDATE,
        ip_address VARCHAR2(15),
        user_agent VARCHAR2(500)
    );
    
    -- Index on too many columns
    CREATE INDEX idx_complex ON user_sessions (
        session_id, user_id, login_time, ip_address, user_agent
    );
    """
    
    result = agent.review_code(ddl_code, "schema_definition.sql")
    print(agent.generate_report(result, "detailed"))


def example_4_code_formatting():
    """Example 4: Code formatting and style improvement"""
    print("\n✨ Example 4: Code Formatting")
    print("-" * 50)
    
    formatter = OracleCodeFormatter()
    
    unformatted_code = """
    select emp_id,first_name,last_name,salary from employees where dept_id=10 and salary>50000 order by last_name,first_name;
    
    create or replace procedure test_proc(p_id number,p_name varchar2)as
    begin
    if p_id>0 then
    insert into test_table(id,name)values(p_id,p_name);
    else
    raise_application_error(-20001,'Invalid ID');
    end if;
    exception
    when others then
    rollback;
    raise;
    end;
    """
    
    print("📝 Original code:")
    print(unformatted_code)
    
    formatted_code = formatter.auto_format(unformatted_code)
    print("\n✅ Formatted code:")
    print(formatted_code)
    
    formatting_issues = formatter.check_formatting(unformatted_code)
    print(f"\n📊 Found {len(formatting_issues)} formatting issues")


def example_5_complexity_analysis():
    """Example 5: Query complexity analysis"""
    print("\n📊 Example 5: Query Complexity Analysis")
    print("-" * 50)
    
    rules_engine = OracleRulesEngine()
    
    complex_query = """
    SELECT 
        e.employee_id,
        e.first_name || ' ' || e.last_name AS full_name,
        d.department_name,
        j.job_title,
        l.city,
        l.country_id,
        (SELECT COUNT(*) FROM job_history jh WHERE jh.employee_id = e.employee_id) AS job_changes,
        CASE 
            WHEN e.salary > (SELECT AVG(salary) FROM employees WHERE department_id = e.department_id) THEN 'Above Average'
            WHEN e.salary < (SELECT AVG(salary) FROM employees WHERE department_id = e.department_id) THEN 'Below Average'
            ELSE 'Average'
        END AS salary_category,
        ROW_NUMBER() OVER (PARTITION BY e.department_id ORDER BY e.salary DESC) AS dept_salary_rank
    FROM employees e
    JOIN departments d ON e.department_id = d.department_id
    JOIN jobs j ON e.job_id = j.job_id
    JOIN locations l ON d.location_id = l.location_id
    LEFT JOIN job_history jh ON e.employee_id = jh.employee_id
    WHERE e.hire_date >= ADD_MONTHS(SYSDATE, -60)
      AND e.salary > (SELECT MIN(salary) FROM employees WHERE department_id = e.department_id)
    GROUP BY e.employee_id, e.first_name, e.last_name, d.department_name, 
             j.job_title, l.city, l.country_id, e.salary, e.department_id
    HAVING COUNT(jh.start_date) >= 1
    ORDER BY e.department_id, e.salary DESC;
    """
    
    metrics = rules_engine.analyze_query_complexity(complex_query)
    suggestions = rules_engine.suggest_optimizations(complex_query, metrics)
    
    print("🔢 Complexity Metrics:")
    for metric, value in metrics.items():
        print(f"  {metric}: {value}")
    
    print(f"\n💡 Optimization Suggestions:")
    for i, suggestion in enumerate(suggestions, 1):
        print(f"  {i}. {suggestion}")


def example_6_batch_file_review():
    """Example 6: Batch file review simulation"""
    print("\n📁 Example 6: Batch File Review")
    print("-" * 50)
    
    agent = OracleCodeReviewAgent()
    
    # Simulate multiple SQL files
    sql_files = {
        "employee_queries.sql": """
            SELECT employee_id, first_name, last_name 
            FROM employees 
            WHERE department_id = :dept_id
              AND hire_date >= :start_date;
        """,
        "security_issue.sql": """
            EXECUTE IMMEDIATE 'GRANT SELECT ON ' || table_name || ' TO ' || username;
        """,
        "performance_issue.sql": """
            SELECT * FROM large_table 
            WHERE UPPER(status) LIKE '%ACTIVE%'
            ORDER BY DBMS_RANDOM.VALUE;
        """
    }
    
    total_score = 0
    file_count = 0
    
    for file_name, code in sql_files.items():
        print(f"\n📄 Reviewing {file_name}:")
        result = agent.review_code(code, file_name)
        print(f"  Score: {result.overall_score}/100")
        print(f"  Issues: {result.summary['total_issues']}")
        print(f"  Critical: {result.summary['critical']}, High: {result.summary['high']}")
        
        total_score += result.overall_score
        file_count += 1
    
    average_score = total_score / file_count if file_count > 0 else 0
    print(f"\n📈 Average Score Across All Files: {average_score:.2f}/100")


def example_7_api_integration():
    """Example 7: API integration example"""
    print("\n🌐 Example 7: API Integration")
    print("-" * 50)
    
    print("🚀 Server should be running at http://localhost:8000")
    print("\n📝 Example API calls:")
    
    # Example curl commands
    api_examples = [
        {
            "name": "Review Code via API",
            "method": "POST",
            "endpoint": "/api/review",
            "curl": '''curl -X POST "http://localhost:8000/api/review" \\
     -H "Content-Type: application/json" \\
     -d '{
       "code": "SELECT * FROM employees WHERE UPPER(name) = \\'JOHN\\'",
       "file_name": "query.sql"
     }' '''
        },
        {
            "name": "Format Code via API",
            "method": "POST", 
            "endpoint": "/api/format",
            "curl": '''curl -X POST "http://localhost:8000/api/format" \\
     -H "Content-Type: application/json" \\
     -d '{
       "code": "select * from employees where name=\\'john\\'"
     }' '''
        },
        {
            "name": "Get All Rules",
            "method": "GET",
            "endpoint": "/api/rules", 
            "curl": "curl http://localhost:8000/api/rules"
        },
        {
            "name": "Health Check",
            "method": "GET",
            "endpoint": "/health",
            "curl": "curl http://localhost:8000/health"
        }
    ]
    
    for example in api_examples:
        print(f"\n🔧 {example['name']}:")
        print(f"   Method: {example['method']} {example['endpoint']}")
        print(f"   Command: {example['curl']}")


def example_8_custom_rules():
    """Example 8: Adding custom rules"""
    print("\n⚙️ Example 8: Custom Rules Extension")
    print("-" * 50)
    
    agent = OracleCodeReviewAgent()
    
    # Add a custom rule
    custom_rule = {
        'pattern': r'DBMS_OUTPUT\.PUT_LINE',
        'severity': 'medium',
        'category': 'best_practices',
        'message': 'DBMS_OUTPUT usage detected',
        'description': 'DBMS_OUTPUT should not be used in production code',
        'suggestion': 'Use proper logging mechanism instead of DBMS_OUTPUT'
    }
    
    print("📋 Adding custom rule for DBMS_OUTPUT usage...")
    
    # Note: In a real implementation, you would extend the rules system
    test_code = """
    BEGIN
        DBMS_OUTPUT.PUT_LINE('Debug message: ' || variable_value);
        -- Some processing
        DBMS_OUTPUT.PUT_LINE('Processing complete');
    END;
    """
    
    result = agent.review_code(test_code, "debug_code.sql")
    print(f"✅ Analysis complete. Found {len(result.issues)} issues")
    
    print("\n💡 To add custom rules, extend the OracleCodeAnalyzer.rules dictionary")


def main():
    """Run all usage examples"""
    print("🎯 Oracle Code Review AI Agent - Usage Examples")
    print("=" * 70)
    
    try:
        example_1_basic_sql_review()
        example_2_plsql_procedure_review()
        example_3_ddl_review()
        example_4_code_formatting()
        example_5_complexity_analysis()
        example_6_batch_file_review()
        example_7_api_integration()
        example_8_custom_rules()
        
        print("\n" + "=" * 70)
        print("✅ All examples completed successfully!")
        print("\n🚀 Next Steps:")
        print("1. Start the web server: python3 run_server.py")
        print("2. Visit http://localhost:8000 for the web interface")
        print("3. Use the API endpoints for programmatic access")
        print("4. Extend the rules engine for custom requirements")
        
    except Exception as e:
        print(f"❌ Error running examples: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()