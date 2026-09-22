
# SQL Query Assistant

> Project Overview

SQL Query Assistant is a backend-focused application that allows users to ask business questions in natural language instead of writing SQL queries manually.

The system converts a user's natural-language question into SQL, validates the generated SQL query using security rules, executes the approved query against a database, and returns the result.

> Example

User asks:

> Which customers are from the South region?

The system processes the question and generates an SQL query such as:

```sql
SELECT name, region
FROM customers
WHERE region = 'South'
LIMIT 1000;

The backend validates the query before allowing it to execute.
* Project Goal

The main goals of this project are:

Convert natural-language questions into SQL queries.
Provide a secure backend for SQL execution.
Prevent dangerous SQL operations.
Validate generated SQL before database execution.
Provide API-based access to the query assistant.
Test backend components using automated tests.
*System Architecture
User Question
      ↓
FastAPI Backend
      ↓
Authentication
      ↓
Prompt Builder
      ↓
Claude / LLM
      ↓
Generated SQL
      ↓
SQL Validator
      ↓
Security & Query Guardrails
      ↓
SQLite Database
      ↓
Query Result
      ↓
API Response
** Team Roles **

> This project was designed as a four-member team project.

1. AI/ML Developer
Prompt engineering
LLM integration
Natural-language-to-SQL generation
Few-shot examples
2. Backend Developer — My Role
FastAPI backend
API development
Authentication
SQL validation
Security guardrails
Database execution
Backend pipeline integration
Automated testing
3. Frontend Developer
User interface
User input
Query/result display
Data visualization
4. DevOps / Data & QA Developer
Database setup
Test data
Infrastructure
CI/CD support
Testing and quality checks
*** My Role — Backend Developer ***

As the Backend Developer, I worked on the API, security, SQL validation, database execution, and backend pipeline.

> Backend Responsibilities
> Developed REST APIs using FastAPI.
> Implemented API authentication using API keys.
> Built the backend pipeline connecting the prompt builder, LLM client, SQL validator, and database.
> Implemented SQL security validation using SQLGlot.
> Restricted database operations to safe SELECT queries.
> Added query limits to prevent uncontrolled result sizes.
> Implemented read-only database execution.
> Added error handling and audit logging.
> Created automated backend tests using Pytest.
** Technologies Used **
> Python
> FastAPI
> SQLite
> SQLGlot
> Anthropic Claude API
> Pydantic
> Pytest
> Uvicorn
> Git
> GitHub
> VS Code
*** Project Structure ***
SQL-Query-Assistant/
│
├── main.py
├── auth.py
├── pipeline.py
├── prompt_builder.py
├── llm_client.py
├── sql_validator.py
├── db_executor.py
│
├── schema.json
├── examples.json
├── create_database.py
├── test_sql_validator.py
├── requirements.txt
├── README.md
└── .gitignore
📄 Backend Components
main.py

Main FastAPI application.

Provides endpoints such as:

GET /health
POST /ask

The /ask endpoint receives a natural-language question and sends it through the backend pipeline.

auth.py

Handles API-key authentication and user roles.

Example demo users:

demo-key-123
admin-key-456

Authentication prevents unauthorised users from accessing the API.

pipeline.py

Connects the major backend components:

Prompt Builder
      ↓
LLM Client
      ↓
SQL Validator
      ↓
Database Executor

It also handles errors and returns structured responses.

prompt_builder.py

Builds prompts for the LLM using:

> Database schema
> SQL dialect
> Few-shot examples
> User question
> Optional conversation context

This helps the LLM generate SQL based on the available database structure.

llm_client.py

Handles communication with the Anthropic Claude API.

Responsibilities include:

> Sending prompts to the LLM
> Receiving generated SQL
> Handling retries
> Processing unsupported questions
> Cleaning generated SQL responses

The API key is stored as an environment variable and is not committed to GitHub.

sql_validator.py

Validates generated SQL before execution.

Security checks include:

> SELECT-only validation
> Multi-statement blocking
> SQL comment blocking
> Forbidden keyword detection
> Forbidden function detection
> Unknown table detection
> Query limit enforcement

A maximum query limit of:

1000 rows

is applied.

db_executor.py

Responsible for executing validated SQL against the SQLite database.

It provides:

> Database connection
> Query execution
> Column information
> Query results
> Row count
> Execution time
> schema.json

Contains the database schema used by the prompt builder.

Main tables:

customers
orders
order_items
products
examples.json

Contains example natural-language questions and corresponding SQL queries.

These examples help guide the LLM when generating SQL.

create_database.py

Creates the demo SQLite database and inserts sample data for:

Customers
Products
Orders
Order items
test_sql_validator.py

Contains automated tests for SQL validation and security rules.

The backend SQL validator was tested successfully with:

12 passed
** Security Features **

The project includes several backend security mechanisms.

SELECT-only queries

Only read operations are allowed.

Dangerous operations such as:

DROP
DELETE
UPDATE
INSERT
ALTER

are blocked.

Multi-statement protection

Multiple SQL statements are rejected.

SQL comments

SQL comments are restricted to reduce query manipulation risks.

Unknown tables

Queries attempting to access tables outside the allowed schema are rejected.

Query limits

Queries are limited to a maximum of 1000 rows.

API Authentication

Requests require an API key.

Read-only Database Access

The database execution layer is designed for read-only query execution.

** Installation **

Clone the repository:

git clone https://github.com/Triveni7032/SQL-Query-Assistant.git

Move into the project directory:

cd SQL-Query-Assistant

Install the required Python packages:

pip install -r requirements.txt
** Create the Database **

Run:

python create_database.py

You should see:

Database created successfully
** Run Tests **

Run:

pytest test_sql_validator.py

Expected result:

12 passed
** Run the Backend **

Start the FastAPI application:

uvicorn main:app --reload

The API will run at:

http://127.0.0.1:8000

Swagger API documentation is available at:

http://127.0.0.1:8000/docs
** API Authentication **

The /ask endpoint requires an API key.

Example:

x-api-key: demo-key-123

For production usage, API keys should be stored securely using environment variables or a secrets manager.

** API Example **
Request
POST /ask

Example request body:

{
  "question": "Show me all customers",
  "conversation_context": null
}
Example response
{
  "user": "demo_user",
  "role": "analyst",
  "status": "success",
  "question": "Show me all customers"
}
** Application Flow **
1. User enters a business question
             ↓
2. FastAPI receives the request
             ↓
3. API key is authenticated
             ↓
4. Prompt Builder creates the LLM prompt
             ↓
5. Claude generates SQL
             ↓
6. SQL Validator checks the query
             ↓
7. Security rules are applied
             ↓
8. Approved SQL is executed
             ↓
9. Database returns the result
             ↓
10. Backend returns the response
** Testing **

The project uses Pytest for backend testing.

Testing covers SQL validation scenarios such as:

> Valid SELECT queries
> Invalid SQL
> Non-SELECT queries
> Dangerous SQL keywords
> Multiple statements
> Comments
> Unknown tables
> Query limits

Current validator test result:

12 passed
** Environment Variables **

The Anthropic API key should be stored as an environment variable.

Example:

ANTHROPIC_API_KEY=your_api_key_here

Never commit the actual API key to GitHub.

** Current Project Scope **

This repository focuses primarily on the Backend Developer contribution of the four-member project.

The backend includes:

> REST API
> Authentication
> Prompt integration
> LLM client
> SQL validation
> Security guardrails
> Database execution
> Automated testing

The complete team project also includes frontend, AI/ML, and DevOps responsibilities.

 * Future Enhancements *

Possible future improvements include:

> Role-based access control
> PostgreSQL support
> Production authentication
> React frontend
> Advanced data visualization
> Docker deployment
> CI/CD pipeline
> Performance testing
> More comprehensive evaluation datasets
> Production-grade logging and monitoring
* Learning Outcomes *

Through this project, I gained practical experience in:

Backend API development
> FastAPI
> Python application architecture
> SQL validation
> API authentication
> Database integration
> LLM integration
> Security guardrails
> Automated testing
> Git and GitHub workflow
> Team-based software development
* Developer *

Triveni Anakapalli

Role: Backend Developer

Skills: Python | SQL | FastAPI | SQLite | SQLGlot | Pytest | Git | GitHub


**One important thing:** README lo `12 passed` and the architecture are accurate based on what we tested. The actual Claude `/ask` end-to-end call still requires your Anthropic API key; don't put that key anywhere in this README or GitHub.
