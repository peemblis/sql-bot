import sqlite3
import pandas as pd
from typing import List, Dict, Any
import os
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError

class DatabaseService:
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./sql_bot.db")
        self.engine = create_engine(self.database_url)
        self._initialize_sample_data()

    def _initialize_sample_data(self):
        """Initialize the database with sample data if it doesn't exist."""
        try:
            with self.engine.connect() as connection:
                # Check if tables exist
                inspector = inspect(self.engine)
                existing_tables = inspector.get_table_names()

                if not existing_tables:
                    # Create sample tables
                    connection.execute(text("""
                        CREATE TABLE employees (
                            id INTEGER PRIMARY KEY,
                            name TEXT NOT NULL,
                            department TEXT NOT NULL,
                            salary INTEGER NOT NULL,
                            hire_date DATE NOT NULL
                        )
                    """))

                    connection.execute(text("""
                        CREATE TABLE departments (
                            id INTEGER PRIMARY KEY,
                            name TEXT NOT NULL,
                            budget INTEGER NOT NULL,
                            manager_id INTEGER,
                            FOREIGN KEY (manager_id) REFERENCES employees (id)
                        )
                    """))

                    connection.execute(text("""
                        CREATE TABLE projects (
                            id INTEGER PRIMARY KEY,
                            name TEXT NOT NULL,
                            department_id INTEGER NOT NULL,
                            start_date DATE NOT NULL,
                            end_date DATE,
                            budget INTEGER NOT NULL,
                            FOREIGN KEY (department_id) REFERENCES departments (id)
                        )
                    """))

                    # Insert sample data
                    connection.execute(text("""
                        INSERT INTO employees (name, department, salary, hire_date) VALUES
                        ('John Doe', 'Engineering', 75000, '2022-01-15'),
                        ('Jane Smith', 'Marketing', 65000, '2021-03-20'),
                        ('Bob Johnson', 'Engineering', 80000, '2020-07-10'),
                        ('Alice Brown', 'Sales', 70000, '2023-02-01'),
                        ('Charlie Wilson', 'HR', 60000, '2021-11-05'),
                        ('Diana Davis', 'Engineering', 85000, '2019-09-12'),
                        ('Eve Miller', 'Marketing', 62000, '2022-06-18'),
                        ('Frank Garcia', 'Sales', 72000, '2020-12-03')
                    """))

                    connection.execute(text("""
                        INSERT INTO departments (name, budget, manager_id) VALUES
                        ('Engineering', 500000, 3),
                        ('Marketing', 200000, 2),
                        ('Sales', 300000, 4),
                        ('HR', 150000, 5)
                    """))

                    connection.execute(text("""
                        INSERT INTO projects (name, department_id, start_date, end_date, budget) VALUES
                        ('Website Redesign', 1, '2023-01-01', '2023-06-30', 100000),
                        ('Mobile App', 1, '2023-03-01', '2023-12-31', 200000),
                        ('Marketing Campaign Q1', 2, '2023-01-01', '2023-03-31', 50000),
                        ('Sales Training Program', 3, '2023-02-01', '2023-05-31', 25000),
                        ('HR System Upgrade', 4, '2023-04-01', '2023-08-31', 75000)
                    """))

                    connection.commit()
                    print("Sample database initialized successfully")

        except SQLAlchemyError as e:
            print(f"Database initialization error: {e}")

    async def execute_query(self, sql_query: str) -> Dict[str, Any]:
        """Execute a SQL query and return results."""
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text(sql_query))

                if result.returns_rows:
                    # For SELECT queries
                    rows = result.fetchall()
                    columns = list(result.keys())

                    # Convert to list of dictionaries
                    data = []
                    for row in rows:
                        data.append(dict(zip(columns, row)))

                    return {
                        "results": data,
                        "columns": columns,
                        "row_count": len(data)
                    }
                else:
                    # For INSERT, UPDATE, DELETE queries
                    connection.commit()
                    return {
                        "results": [],
                        "columns": [],
                        "row_count": result.rowcount
                    }

        except SQLAlchemyError as e:
            raise Exception(f"SQL execution error: {str(e)}")

    async def get_schema(self) -> str:
        """Get database schema information."""
        try:
            inspector = inspect(self.engine)
            schema_info = []

            for table_name in inspector.get_table_names():
                schema_info.append(f"Table: {table_name}")
                columns = inspector.get_columns(table_name)

                for column in columns:
                    column_info = f"  - {column['name']}: {column['type']}"
                    if column.get('nullable', True) == False:
                        column_info += " NOT NULL"
                    if column.get('primary_key', False):
                        column_info += " PRIMARY KEY"
                    schema_info.append(column_info)

                # Get foreign keys
                foreign_keys = inspector.get_foreign_keys(table_name)
                for fk in foreign_keys:
                    schema_info.append(f"  - Foreign Key: {fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_columns']}")

                schema_info.append("")  # Empty line between tables

            return "\n".join(schema_info)

        except SQLAlchemyError as e:
            raise Exception(f"Schema retrieval error: {str(e)}")