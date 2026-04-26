import sqlite3
import pandas as pd

connection = sqlite3.connect("company.db")
cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        job_id INTEGER PRIMARY KEY NOT NULL UNIQUE,
        title TEXT NOT NULL
    );
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        employee_id INTEGER PRIMARY KEY NOT NULL UNIQUE,
        last_name TEXT NOT NULL,
        first_name TEXT NOT NULL,
        phone TEXT,
        job_id INTEGER NOT NULL,
        FOREIGN KEY (job_id) REFERENCES jobs(job_id)
    );
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS clients (
        client_id INTEGER PRIMARY KEY NOT NULL UNIQUE,
        organization TEXT NOT NULL,
        phone TEXT
    );
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY NOT NULL UNIQUE,
        client_id INTEGER NOT NULL,
        employee_id INTEGER NOT NULL,
        amount REAL NOT NULL,
        due_date TEXT,
        is_completed INTEGER DEFAULT 0,
        FOREIGN KEY (client_id)   REFERENCES clients(client_id),
        FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
    );
""")

connection.commit()


jobs_data = [
    (1, "Manager"),
    (2, "Developer"),
    (3, "Analyst"),
    (4, "Designer"),
    (5, "Director"),
]
cursor.executemany(
    "INSERT OR IGNORE INTO jobs (job_id, title) VALUES (?, ?)",
    jobs_data
)
connection.commit()


employees_df = pd.read_csv("employees.csv")
clients_df = pd.read_csv("clients.csv")
orders_df  = pd.read_csv("orders.csv")

employees_df.to_sql("employees", connection, if_exists="replace", index=False)
clients_df.to_sql("clients", connection, if_exists="replace", index=False)
orders_df.to_sql("orders", connection, if_exists="replace", index=False)

connection.commit()



print("SIMPLE QUERIES")

cursor.execute("""
    SELECT COUNT(*) 
    FROM employees;
""")
print("\n1. Total employees:", cursor.fetchone()[0])


cursor.execute("""
    SELECT MAX(amount) 
    FROM orders;
""")
print("2. Max order amount:", cursor.fetchone()[0])


cursor.execute("""
    SELECT SUM(amount) 
    FROM orders;
""")
print("3. Total orders amount:", cursor.fetchone()[0])


cursor.execute("""
    SELECT AVG(amount) 
    FROM orders;
""")
print("4. Average order amount:", cursor.fetchone()[0])


cursor.execute("""
    SELECT COUNT(*) 
    FROM orders 
    WHERE is_completed = 1;
""")
print("5. Completed orders:", cursor.fetchone()[0])



print("\nAGGREGATION QUERIES")

cursor.execute("""
    SELECT e.last_name, e.first_name, COUNT(o.order_id) AS order_count, SUM(o.amount) AS total_amount
    FROM employees e
    JOIN orders o ON e.employee_id = o.employee_id
    GROUP BY e.employee_id
    ORDER BY total_amount DESC;
""")
print("\n1. Orders per employee:")
for row in cursor.fetchall():
    print(f"  {row[0]} {row[1]}: orders={row[2]}, total={row[3]}")


cursor.execute("""
    SELECT c.organization, COUNT(o.order_id) AS order_count, SUM(o.amount) AS total_amount
    FROM clients c
    JOIN orders o ON c.client_id = o.client_id
    GROUP BY c.client_id
    ORDER BY total_amount DESC;
""")
print("\n2. Orders per client:")
for row in cursor.fetchall():
    print(f"  {row[0]}: orders={row[1]}, total={row[2]}")


cursor.execute("""
    SELECT j.title, COUNT(e.employee_id) AS employee_count
    FROM jobs j
    JOIN employees e ON j.job_id = e.job_id
    GROUP BY j.job_id
    ORDER BY employee_count DESC;
""")
print("\n3. Employees per job:")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")



print("\nJOIN QUERIES WITH CONDITIONS")

cursor.execute("""
    SELECT e.last_name, e.first_name
    FROM employees e
    JOIN jobs j ON e.job_id = j.job_id
    WHERE j.title = 'Developer';
""")
print("\n1. Employees with job 'Developer':")
for row in cursor.fetchall():
    print(f"  {row[0]} {row[1]}")


cursor.execute("""
    SELECT o.order_id, c.organization, e.last_name, e.first_name, o.amount, o.due_date
    FROM orders o
    JOIN clients c ON o.client_id = c.client_id
    JOIN employees e ON o.employee_id = e.employee_id
    WHERE o.is_completed = 0
    ORDER BY o.due_date;
""")
print("\n2. Incomplete orders:")
for row in cursor.fetchall():
    print(f"  {row[0]} | {row[1]} | {row[2]} {row[3]} | {row[4]} | due {row[5]}")


cursor.execute("""
    SELECT o.order_id, c.organization, e.last_name, e.first_name, j.title, o.amount,
           CASE o.is_completed
               WHEN 1 THEN 'Done'
               ELSE 'In progress'
           END AS status
    FROM orders o
    JOIN clients c ON o.client_id = c.client_id
    JOIN employees e ON o.employee_id = e.employee_id
    JOIN jobs j ON e.job_id = j.job_id
    WHERE o.amount > 20000
    ORDER BY o.amount DESC;
""")
print("\n3. Orders over 20000:")
for row in cursor.fetchall():
    print(f"  {row[0]} | {row[1]} | {row[2]} {row[3]} ({row[4]}) | {row[5]} | {row[6]}")



connection.close()
