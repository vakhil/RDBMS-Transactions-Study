# ACID Properties Demonstration

This project demonstrates the importance of **ACID properties** in database transactions by comparing two implementations of a fund transfer system:

1. **With Transactions** (`transfer_funds.py`) - Maintains ACID properties
2. **Without Transactions** (`transfer_funds_no_transaction.py`) - Shows what happens when ACID properties are violated

## 📋 Table of Contents

- [Overview](#overview)
- [Database Schema](#database-schema)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Usage](#usage)
- [ACID Properties Explained](#acid-properties-explained)
- [Comparison](#comparison)
- [Project Structure](#project-structure)

## 🎯 Overview

This project implements a simple banking system where funds can be transferred between user accounts. The transfer operation consists of two steps:

1. **Step A**: Deduct amount from sender's account
2. **Step B**: Add amount to recipient's account

The project demonstrates how using database transactions ensures **Atomicity, Consistency, Isolation, and Durability (ACID)** properties, while the non-transaction version shows the consequences of violating these properties.

## 🗄️ Database Schema

The project uses PostgreSQL with the following schema:

```sql
CREATE DATABASE bankdb;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE accounts (
    user_id INT NOT NULL,
    balance NUMERIC NOT NULL DEFAULT 0,
    -- Constraint 1: user_id must exist in users table
    CONSTRAINT fk_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    -- Constraint 2: balance must never be negative
    CONSTRAINT balance_non_negative CHECK (balance >= 0)
);
```

## 📦 Prerequisites

- Python 3.7+
- PostgreSQL (via Docker recommended)
- pip (Python package manager)

## 🚀 Setup

### 1. Start PostgreSQL Database (Docker)

```bash
docker run -d \
  --name my-postgres \
  -e POSTGRES_PASSWORD=root \
  -v acid:/var/lib/postgresql \
  -p 5432:5432 \
  postgres:18
```

### 2. Create Database and Tables

Connect to your PostgreSQL instance and run the schema SQL commands above, or use:

```bash
docker exec -it my-postgres psql -U postgres -c "CREATE DATABASE bankdb;"
```

Then connect to `bankdb` and create the tables.

### 3. Set Up Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### 4. Insert Sample Data (Optional)

```sql
INSERT INTO users (name) VALUES ('Alice'), ('Bob');
INSERT INTO accounts (user_id, balance) VALUES (1, 1000), (2, 500);
```

## 💻 Usage

### With Transactions (ACID Compliant)

```bash
# Interactive mode
python3 transfer_funds.py

# Command-line mode
python3 transfer_funds.py <from_user> <to_user> <amount>
# Example: python3 transfer_funds.py 1 2 100
```

**Features:**
- Uses `BEGIN TRANSACTION` to start a transaction
- Executes Step A (deduct funds)
- Pauses for user confirmation
- Executes Step B (add funds)
- Pauses for user confirmation
- Allows you to **COMMIT** or **ROLLBACK** the entire transaction
- If you rollback, both steps are undone

### Without Transactions (ACID Violations)

```bash
# Interactive mode
python3 transfer_funds_no_transaction.py

# Command-line mode
python3 transfer_funds_no_transaction.py <from_user> <to_user> <amount>
# Example: python3 transfer_funds_no_transaction.py 1 2 100
```

**Features:**
- Uses `autocommit = True` (no transactions)
- Each step commits immediately
- If Step B fails, Step A is already committed (money lost!)
- Cannot rollback once a step is committed
- Demonstrates loss of ACID properties

## 🔬 ACID Properties Explained

### Atomicity
**"All or Nothing"** - A transaction is treated as a single unit. Either all operations succeed, or all are rolled back.

- ✅ **With Transactions**: If Step B fails, Step A is automatically rolled back
- ❌ **Without Transactions**: If Step B fails, Step A is already committed (partial transaction)

### Consistency
**"Valid State"** - A transaction brings the database from one valid state to another valid state.

- ✅ **With Transactions**: Database constraints are checked before commit
- ❌ **Without Transactions**: Database can be in inconsistent state between steps

### Isolation
**"Concurrent Transactions Don't Interfere"** - Concurrent transactions are isolated from each other.

- ✅ **With Transactions**: Other transactions cannot see intermediate states
- ❌ **Without Transactions**: Other transactions can see Step A completed before Step B

### Durability
**"Committed Changes Persist"** - Once a transaction is committed, changes are permanent.

- ✅ **With Transactions**: Changes are durable after commit
- ✅ **Without Transactions**: Changes are durable, but you can't undo committed steps

## 📊 Comparison

| Feature | With Transactions | Without Transactions |
|---------|------------------|----------------------|
| **Atomicity** | ✅ Both steps succeed or both fail | ❌ Partial transactions possible |
| **Consistency** | ✅ Always in valid state | ❌ Can be inconsistent between steps |
| **Isolation** | ✅ Other transactions see complete state | ❌ Other transactions see intermediate states |
| **Rollback** | ✅ Can rollback entire transaction | ❌ Cannot rollback committed steps |
| **Error Recovery** | ✅ Automatic rollback on error | ❌ Manual recovery needed |

## 📁 Project Structure

```
ACID-properties/
├── transfer_funds.py              # With transactions (ACID compliant)
├── transfer_funds_no_transaction.py  # Without transactions (demonstrates violations)
├── requirements.txt               # Python dependencies
├── activate.sh                    # Virtual environment activation helper
├── .gitignore                     # Git ignore file
└── README.md                      # This file
```

## 🧪 Testing Scenarios

### Scenario 1: Successful Transfer
Both versions will complete successfully, but the transaction version allows rollback.

### Scenario 2: Failure After Step A
- **With Transactions**: Step A is rolled back automatically
- **Without Transactions**: Step A is committed, money is lost!

### Scenario 3: Concurrent Transfers
- **With Transactions**: Transactions are isolated, no interference
- **Without Transactions**: Can see intermediate states, potential race conditions

## 🔍 Key Takeaways

1. **Always use transactions** for multi-step operations that must be atomic
2. **ACID properties** ensure data integrity and reliability
3. **Without transactions**, you risk:
   - Partial operations completing
   - Data inconsistency
   - Lost updates
   - Unrecoverable errors

## 📝 License

This project is for educational purposes.

## 🤝 Contributing

Feel free to fork this project and experiment with different scenarios to understand ACID properties better!

---

**Note**: This is a demonstration project. In production systems, always use transactions for critical operations like fund transfers.

