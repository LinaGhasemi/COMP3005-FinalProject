# COMP 3005 - Final Project: Health and Fitness Club Management System

## Project Overview

The Health and Fitness Club Management System is a Python application connected to a PostgreSQL database. The system supports three user roles: Member, Trainer, and Administrator. It allows users to manage member information, fitness goals, health metrics, training schedules, equipment maintenance, and fitness classes through a terminal-based interface.

## Database Setup

1. Open pgAdmin 4 and connect to your PostgreSQL server.
2. Create a database named `Health and Fitness Club Management System`.
3. Open the Query Tool for the new database.
4. Open and execute the `sql/DDL.sql` file.
5. Open and execute the `sql/DML.sql` file.

The DDL script creates the database tables, primary keys, foreign keys, constraints, view, trigger, and index. The DML script populates the database with initial sample records.

## Application Setup

1. Open the project folder in VS Code and open a PowerShell terminal.
2. Create a Python virtual environment:

   ```powershell
   py -m venv .venv
   ```

3. Install the required dependencies:

   ```powershell
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Set your PostgreSQL password:

   ```powershell
   $env:DB_PASSWORD = Read-Host "Enter PostgreSQL password"
   ```

   The application uses the following default connection settings:

   - Host: `localhost`
   - Port: `5432`
   - Database: `Health and Fitness Club Management System`
   - Username: `postgres`

   If necessary, the `DB_HOST`, `DB_PORT`, `DB_NAME`, and `DB_USER` environment variables can be used to change the connection settings.

5. Run the Python application:

   ```powershell
   .venv\Scripts\python.exe app\main.py
   ```

6. Follow the terminal menu to select a user role and perform the available operations.

## Functional Operations

The application implements eight functional operations across three user roles.

### Member Operations

- **User Registration:** Registers new members by collecting their personal information and ensuring that each member has a unique email address.
- **Profile Management:** Allows members to view and update their personal information, as well as view, create, and update their fitness goals.
- **Health History:** Allows members to record new health metrics and view their previous measurements while preserving historical records.
- **Dashboard:** Displays the member's latest health metrics, active fitness goals, class attendance count, and upcoming personal training sessions.

### Trainer Operations

- **Member Lookup:** Allows trainers to search for authorized members by name and view their latest health metrics and active fitness goals through a read-only interface.
- **Schedule View:** Allows trainers to view their assigned fitness classes and upcoming personal training sessions.

### Administrator Operations

- **Equipment Maintenance:** Allows administrators to view equipment, report equipment issues, assign repairs, update maintenance records, and manage equipment statuses.
- **Class Management:** Allows administrators to create, reschedule, and cancel fitness classes while enforcing room capacity limits and preventing trainer and room scheduling conflicts.

## Sample User IDs

### Members

| Member ID | Name |
|---|---|
| 1 | Ellen Pompeo |
| 2 | Sandra Oh |
| 3 | Chandra Wilson |
| 4 | Patrick Dempsey |
| 5 | Justin Chambers |

### Trainers

| Trainer ID | Name |
|---|---|
| 1 | Eric Dane |
| 2 | Katherine Heigl |
| 3 | Jesse Williams |
| 4 | Jessica Capshaw |
| 5 | Chyler Leigh |

The Administrator role can be accessed directly from the main menu.

## Project Structure

- `app/main.py` — Main application and role selection menu.
- `app/database.py` — PostgreSQL database connection.
- `app/member.py` — Member operations.
- `app/trainer.py` — Trainer operations.
- `app/admin.py` — Administrator operations.
- `sql/DDL.sql` — Database schema and constraints.
- `sql/DML.sql` — Initial sample data.
- `docs/ERD.pdf` — Entity-relationship diagram, relational mapping, and normalization.
- `requirements.txt` — Required Python dependencies.
- `.gitignore` — Files and directories excluded from version control.

## Demonstration Video

Video link: https://youtu.be/sdPnGqqgKuw