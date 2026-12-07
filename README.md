
# PHARMAPOS – Pharmacy Management and Point of Sale System

## 1. Project Overview

PHARMAPOS is a Pharmacy Management and Point of Sale System developed to support pharmacy operations through a desktop application. The system provides functionality for managing patients, medicines, inventory, suppliers, prescriptions, sales, payments and staff access.

The application is developed using Python and PyQt6, with PostgreSQL serving as the database management system.

This project brings together Object-Oriented Programming principles and Database Systems concepts in one integrated software solution.

## 2. Project Objectives

The main objectives are to:

- Develop a desktop-based pharmacy management application.
- Apply Object-Oriented Programming principles in software development.
- Manage patient and medicine records.
- Monitor medicine inventory and expiry dates.
- Process pharmacy sales and payments.
- Manage prescriptions and suppliers.
- Implement a relational PostgreSQL database.
- Apply database constraints, relationships, views, functions, triggers and stored procedures.

## 3. Main Features

- Patient management.
- Medicine management.
- Inventory and batch management.
- Supplier management.
- Prescription management.
- Point of Sale (POS).
- Sales and payment management.
- User authentication and role-based access.
- Stock monitoring and automatic stock deduction.
- Sales reporting and database queries.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| PyQt6 | Desktop graphical user interface |
| PostgreSQL | Relational database management |
| psycopg2-binary | Python–PostgreSQL connectivity |
| Matplotlib | Data visualisation |
| Pandas | Data handling |
| Git | Version control |
| GitHub | Source code hosting and collaboration |

## 5. Project Structure

```text
Pharmacy_POS_System/
│
├── README.md
├── requirements.txt
├── main.py
├── test_oop.py
│
├── app/
│   ├── models/
│   ├── services/
│   └── ui/
│
├── database/
│   └── schema.sql
│
└── docs/
```

Additional documentation, database queries, diagrams, screenshots and testing evidence will be organised in their respective folders.

## 6. Installation and Setup

### Prerequisites

- Python 3.14 or a compatible Python version.
- PostgreSQL.
- pgAdmin.
- Git.

### Step 1: Clone the repository

```bash
git clone https://github.com/patehumaru-harsh/Pharmacy_POS_System.git
```

### Step 2: Enter the project directory

```bash
cd Pharmacy_POS_System
```

### Step 3: Create a virtual environment

```bash
py -m venv .venv
```

### Step 4: Activate the virtual environment

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
py -m pip install -r requirements.txt
```

## 7. Database Setup

PHARMAPOS uses PostgreSQL as its database management system.

1. Open pgAdmin.
2. Create a database named `pharmacy_pos_db`.
3. Open the Query Tool for the new database.
4. Open the project's `database/schema.sql` file.
5. Execute the SQL script.
6. Configure the application's database connection settings.

The database schema includes tables, relationships, constraints, indexes, views, functions, triggers and a stored procedure.

The schema also contains demonstration data for initial testing.

## 8. Running the Application

After installing the dependencies and configuring the PostgreSQL connection, run:

```bash
py main.py
```

The PHARMAPOS desktop application should launch.

## 9. Object-Oriented Programming Implementation

The project applies Object-Oriented Programming concepts through classes and objects.

The implementation includes:

- Encapsulation through controlled access to class attributes.
- Inheritance through related classes.
- Polymorphism through different implementations of shared methods.
- Abstraction through abstract classes and methods.
- Object interaction through application models and services.

The implementation can be found in the `app/models/` directory.

## 10. Database Systems Implementation

The PostgreSQL database contains 11 main tables:

1. patients
2. app_users
3. suppliers
4. medicines
5. medicine_batches
6. prescriptions
7. prescription_items
8. sales
9. sale_items
10. payments
11. stock_movements

Additional database features include:

- Primary and foreign keys.
- Integrity constraints.
- Database indexes.
- Views for medicine stock and daily sales.
- Functions for patient sales history, medicine stock and sale totals.
- Triggers for timestamp updates, stock validation and automatic stock deduction.
- A stored procedure for cancelling sales and restoring stock.

## 11. Testing

Testing includes:

- Object creation and class behaviour.
- Inheritance and polymorphism.
- Patient and medicine record operations.
- Database table and relationship verification.
- SQL queries and joins.
- Aggregate functions.
- Views and stored functions.
- Transaction testing.
- Application and database integration.

Further testing evidence and screenshots will be maintained in the project's documentation folders.

## 12. Example Usage

A typical application workflow includes:

1. Launch PHARMAPOS.
2. Sign in using an authorised account.
3. Register or retrieve patient information.
4. Manage medicine and inventory records.
5. Process a customer sale.
6. Record payment information.
7. Review sales and inventory information.


## 13. Project Contributors and Responsibilities

| No. | Name | GitHub Username | Role | Responsibilities |
|---|---|---|---|---|
| 1 | [Alhaji Umaru Pateh Bah] | [patehumaru-harsh] | Project Lead & Backend Developer | Coordinates the project, manages task allocation, develops Python classes, implements business logic and oversees application functionality. |
| 2 | [Amadu Jalloh] | [amadujalloh3] | Database Developer | Designs and manages the PostgreSQL database, implements tables, relationships, constraints, SQL queries, views, functions and triggers. |
| 3 | [Gabriella Yealema Kallay] | [gabriellakally16-glitch] | Frontend / UI Developer | Designs and develops the PyQt6 graphical interface, application navigation, forms, dashboards and user interactions. |
| 4 | [Adama Turay] | [adamaturay503-rgb] | Quality Assurance & Documentation Officer | Tests application functionality, verifies database operations, identifies errors, captures testing evidence and prepares project documentation. |

### Team Collaboration

All four members contribute to the planning, development, testing and completion of PHARMAPOS. Each member is responsible for their assigned area while collaborating with the rest of the team to ensure successful project delivery.

## 14. Academic Project

**Project:** PHARMAPOS – Pharmacy Management and Point of Sale System

**Modules:**
- Object-Oriented Programming 1
- Database Systems

**Institution:** Limkokwing University of Creative Technology, Sierra Leone Campus

**Faculty:** Information and Communication Technology

**Project Type:** Group Project

---

PHARMAPOS integrates Object-Oriented Programming and Database Systems into a single pharmacy management application.

