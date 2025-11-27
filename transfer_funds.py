import psycopg2
import sys


def transfer_funds(from_user, to_user, amount, db_config=None):
    """
    Transfer funds from one user to another using a database transaction.
    
    Args:
        from_user: The user_id to transfer funds from
        to_user: The user_id to transfer funds to
        amount: The amount to transfer (must be positive)
        db_config: Dictionary with database connection parameters
                   Default: {'host': 'localhost', 'database': 'bankdb', 
                            'user': 'postgres', 'password': 'root'}
    
    Returns:
        True if transfer was successful, False otherwise
    """
    # Default database configuration (matches Docker PostgreSQL setup)
    if db_config is None:
        db_config = {
            'host': 'localhost',
            'database': 'bankdb',
            'user': 'postgres',
            'password': 'root',
            'port': 5432
        }
    
    conn = None
    try:
        # Connect to the database
        conn = psycopg2.connect(**db_config)
        cur = conn.cursor()
        
        # Begin transaction
        conn.autocommit = False
        cur.execute("BEGIN TRANSACTION")
        print(f"Transaction started: Transferring ${amount} from user {from_user} to user {to_user}")
        
        # Step A: Deduct amount from from_user
        print("\n--- Step A: Deducting funds from sender ---")
        cur.execute(
            "UPDATE accounts SET balance = balance - %s WHERE user_id = %s",
            (amount, from_user)
        )
        rows_affected = cur.rowcount
        if rows_affected == 0:
            print(f"ERROR: User {from_user} not found in accounts table")
            conn.rollback()
            return False
        
        # Check balance after deduction
        cur.execute("SELECT balance FROM accounts WHERE user_id = %s", (from_user,))
        new_balance = cur.fetchone()
        if new_balance and new_balance[0] < 0:
            print(f"ERROR: Transfer would result in negative balance: ${new_balance[0]}")
            conn.rollback()
            return False
        
        # Verify Step A with user
        print(f"\n--- Step A Verification ---")
        print(f"What happened: ${amount} was deducted from user {from_user}")
        print(f"New balance for user {from_user}: ${new_balance[0] if new_balance else 'N/A'}")
        print(f"Rows affected: {rows_affected}")
        
        # Wait for user confirmation before proceeding
        input("\nPress Enter to proceed to Step B...")
        
        # Step B: Add amount to to_user
        print("\n--- Step B: Adding funds to recipient ---")
        cur.execute(
            "UPDATE accounts SET balance = balance + %s WHERE user_id = %s",
            (amount, to_user)
        )
        rows_affected = cur.rowcount
        if rows_affected == 0:
            print(f"ERROR: User {to_user} not found in accounts table")
            conn.rollback()
            return False
        
        # Check balance after addition
        cur.execute("SELECT balance FROM accounts WHERE user_id = %s", (to_user,))
        to_new_balance = cur.fetchone()
        
        # Get current balance of from_user for summary
        cur.execute("SELECT balance FROM accounts WHERE user_id = %s", (from_user,))
        from_new_balance = cur.fetchone()
        
        # Verify Step B with user
        print(f"\n--- Step B Verification ---")
        print(f"What happened: ${amount} was added to user {to_user}")
        print(f"New balance for user {to_user}: ${to_new_balance[0] if to_new_balance else 'N/A'}")
        print(f"Rows affected: {rows_affected}")
        
        # Ask user if they want to commit or rollback
        print("\n--- Transaction Summary ---")
        print(f"Step A: ${amount} deducted from user {from_user}")
        print(f"  → User {from_user} balance: ${from_new_balance[0] if from_new_balance else 'N/A'}")
        print(f"Step B: ${amount} added to user {to_user}")
        print(f"  → User {to_user} balance: ${to_new_balance[0] if to_new_balance else 'N/A'}")
        
        while True:
            choice = input("\nDo you want to COMMIT or ROLLBACK this transaction? (commit/rollback): ").strip().lower()
            if choice in ['commit', 'c']:
                conn.commit()
                print("\n✓ Transaction COMMITTED successfully!")
                return True
            elif choice in ['rollback', 'r']:
                conn.rollback()
                print("\n✗ Transaction ROLLED BACK. All changes have been undone.")
                return False
            else:
                print("Invalid choice. Please enter 'commit' or 'rollback'.")
        
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        print(f"Database error: {e}")
        return False
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error: {e}")
        return False
    finally:
        if conn:
            cur.close()
            conn.close()


# Example usage
if __name__ == "__main__":
    # Database configuration matches Docker PostgreSQL container
    db_config = {
        'host': 'localhost',
        'database': 'bankdb',
        'user': 'postgres',
        'password': 'root',
        'port': 5432
    }
    
    # Check if command-line arguments are provided
    if len(sys.argv) == 4:
        try:
            from_user = int(sys.argv[1])
            to_user = int(sys.argv[2])
            amount = float(sys.argv[3])
            transfer_funds(from_user, to_user, amount, db_config)
        except ValueError:
            print("Error: Invalid arguments. Use: python transfer_funds.py <from_user> <to_user> <amount>")
            print("Example: python transfer_funds.py 1 2 100")
    else:
        # Interactive mode - prompt for input
        print("=== Fund Transfer Tool ===")
        try:
            from_user = int(input("Enter sender user_id: "))
            to_user = int(input("Enter recipient user_id: "))
            amount = float(input("Enter amount to transfer: "))
            transfer_funds(from_user, to_user, amount, db_config)
        except ValueError:
            print("Error: Invalid input. Please enter numeric values.")
        except KeyboardInterrupt:
            print("\n\nTransfer cancelled by user.")

