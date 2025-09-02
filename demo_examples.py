"""
Demo Examples for Oracle Code Review Agent

This file contains various Oracle code examples to demonstrate the capabilities
of the code review agent, including both good and problematic code patterns.
"""

from oracle_code_review_agent import OracleCodeReviewAgent


def run_demos():
    """Run demonstration of Oracle code review capabilities"""
    agent = OracleCodeReviewAgent()
    
    print("🔍 Oracle Code Review AI Agent - Demo Examples")
    print("=" * 60)
    
    # Demo 1: Security Issues
    print("\n📍 DEMO 1: Security Vulnerability Detection")
    print("-" * 40)
    
    vulnerable_code = """
    -- Vulnerable PL/SQL procedure with multiple security issues
    CREATE OR REPLACE PROCEDURE transfer_funds(
        from_account VARCHAR2,
        to_account VARCHAR2,
        amount NUMBER
    ) AS
        sql_stmt VARCHAR2(4000);
    BEGIN
        -- SQL Injection vulnerability
        sql_stmt := 'UPDATE accounts SET balance = balance - ' || amount || 
                   ' WHERE account_id = ' || from_account;
        EXECUTE IMMEDIATE sql_stmt;
        
        sql_stmt := 'UPDATE accounts SET balance = balance + ' || amount || 
                   ' WHERE account_id = ' || to_account;
        EXECUTE IMMEDIATE sql_stmt;
        
        COMMIT;
        
        -- Hardcoded password issue
        EXECUTE IMMEDIATE 'GRANT ALL PRIVILEGES ON accounts TO test_user IDENTIFIED BY "password123"';
        
    EXCEPTION
        WHEN OTHERS THEN
            NULL; -- Silent exception handling
    END;
    """
    
    result = agent.review_code(vulnerable_code, "vulnerable_procedure.sql")
    print(agent.generate_report(result, "summary"))
    
    # Demo 2: Performance Issues
    print("\n📍 DEMO 2: Performance Issue Detection")
    print("-" * 40)
    
    performance_code = """
    -- Query with multiple performance issues
    SELECT * FROM employees e, departments d, locations l
    WHERE UPPER(e.last_name) LIKE '%SMITH%'
      AND TO_CHAR(e.hire_date, 'YYYY') = '2023'
      AND ROWNUM <= 10
    ORDER BY DBMS_RANDOM.VALUE;
    
    -- Inefficient cursor processing
    DECLARE
        CURSOR emp_cursor IS
            SELECT * FROM employees WHERE department_id = 10;
    BEGIN
        FOR emp_rec IN emp_cursor LOOP
            UPDATE employees SET last_access = SYSDATE 
            WHERE employee_id = emp_rec.employee_id;
        END LOOP;
        COMMIT;
    END;
    """
    
    result = agent.review_code(performance_code, "performance_issues.sql")
    print(agent.generate_report(result, "summary"))
    
    # Demo 3: Best Practices Violations
    print("\n📍 DEMO 3: Best Practices Analysis")
    print("-" * 40)
    
    best_practices_code = """
    -- Table without primary key
    CREATE TABLE user_sessions (
        session_id VARCHAR2(50),
        user_id NUMBER,
        login_time DATE,
        ip_address VARCHAR2(15)
    );
    
    -- Procedure without proper error handling
    CREATE OR REPLACE PROCEDURE process_orders AS
    BEGIN
        FOR order_rec IN (SELECT * FROM orders WHERE status = 'PENDING') LOOP
            -- Process order without exception handling
            UPDATE inventory SET quantity = quantity - order_rec.quantity
            WHERE product_id = order_rec.product_id;
        END LOOP;
        COMMIT;
    END;
    
    -- Missing documentation
    CREATE OR REPLACE FUNCTION calculate_discount(
        customer_type VARCHAR2,
        order_amount NUMBER
    ) RETURN NUMBER AS
    BEGIN
        IF customer_type = 'VIP' THEN
            RETURN order_amount * 0.1;
        ELSE
            RETURN 0;
        END IF;
    END;
    """
    
    result = agent.review_code(best_practices_code, "best_practices.sql")
    print(agent.generate_report(result, "summary"))
    
    # Demo 4: Good Code Example
    print("\n📍 DEMO 4: Well-Written Oracle Code")
    print("-" * 40)
    
    good_code = """
    -- Well-structured PL/SQL procedure with proper practices
    CREATE OR REPLACE PROCEDURE update_employee_salary(
        p_employee_id IN employees.employee_id%TYPE,
        p_new_salary IN employees.salary%TYPE,
        p_updated_by IN VARCHAR2 DEFAULT USER
    ) AS
        -- Local variables
        l_current_salary employees.salary%TYPE;
        l_max_salary jobs.max_salary%TYPE;
        
        -- Custom exceptions
        e_salary_too_high EXCEPTION;
        PRAGMA EXCEPTION_INIT(e_salary_too_high, -20001);
        
    BEGIN
        -- Input validation
        IF p_employee_id IS NULL OR p_new_salary IS NULL THEN
            RAISE_APPLICATION_ERROR(-20002, 'Employee ID and salary cannot be null');
        END IF;
        
        -- Get current salary and job limits
        SELECT e.salary, j.max_salary
        INTO l_current_salary, l_max_salary
        FROM employees e
        JOIN jobs j ON e.job_id = j.job_id
        WHERE e.employee_id = p_employee_id;
        
        -- Business rule validation
        IF p_new_salary > l_max_salary THEN
            RAISE e_salary_too_high;
        END IF;
        
        -- Update with bind variables
        UPDATE employees 
        SET salary = p_new_salary,
            last_updated_by = p_updated_by,
            last_updated_date = SYSDATE
        WHERE employee_id = p_employee_id;
        
        -- Log the change
        INSERT INTO salary_audit_log (
            employee_id, 
            old_salary, 
            new_salary, 
            updated_by, 
            updated_date
        ) VALUES (
            p_employee_id, 
            l_current_salary, 
            p_new_salary, 
            p_updated_by, 
            SYSDATE
        );
        
        COMMIT;
        
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            RAISE_APPLICATION_ERROR(-20003, 'Employee not found: ' || p_employee_id);
        WHEN e_salary_too_high THEN
            RAISE_APPLICATION_ERROR(-20001, 'Salary exceeds job maximum: ' || l_max_salary);
        WHEN OTHERS THEN
            ROLLBACK;
            RAISE_APPLICATION_ERROR(-20999, 'Unexpected error in update_employee_salary: ' || SQLERRM);
    END update_employee_salary;
    """
    
    result = agent.review_code(good_code, "good_example.sql")
    print(agent.generate_report(result, "summary"))
    
    # Demo 5: Complex Query Analysis
    print("\n📍 DEMO 5: Complex Query Analysis")
    print("-" * 40)
    
    complex_query = """
    -- Complex analytical query
    WITH monthly_sales AS (
        SELECT 
            EXTRACT(YEAR FROM order_date) AS year,
            EXTRACT(MONTH FROM order_date) AS month,
            product_id,
            SUM(quantity * unit_price) AS total_sales,
            COUNT(*) AS order_count
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE order_date >= ADD_MONTHS(SYSDATE, -24)
        GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date), product_id
    ),
    ranked_products AS (
        SELECT 
            year,
            month,
            product_id,
            total_sales,
            order_count,
            ROW_NUMBER() OVER (PARTITION BY year, month ORDER BY total_sales DESC) AS sales_rank,
            LAG(total_sales, 1) OVER (PARTITION BY product_id ORDER BY year, month) AS prev_month_sales
        FROM monthly_sales
    )
    SELECT 
        rp.year,
        rp.month,
        p.product_name,
        rp.total_sales,
        rp.order_count,
        rp.sales_rank,
        CASE 
            WHEN rp.prev_month_sales IS NOT NULL THEN
                ROUND(((rp.total_sales - rp.prev_month_sales) / rp.prev_month_sales) * 100, 2)
            ELSE NULL
        END AS growth_percentage
    FROM ranked_products rp
    JOIN products p ON rp.product_id = p.product_id
    WHERE rp.sales_rank <= 10
    ORDER BY rp.year DESC, rp.month DESC, rp.sales_rank;
    """
    
    result = agent.review_code(complex_query, "complex_analytics.sql")
    print(agent.generate_report(result, "summary"))
    
    print("\n✅ Demo completed! Check the detailed reports above.")
    print("🌐 Start the web server with: python api_server.py")
    print("📖 Visit http://localhost:8000 for the interactive interface")


if __name__ == "__main__":
    run_demos()