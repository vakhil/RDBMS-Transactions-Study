import psycopg2
import sys


def transfer_funds(from_user, to_user, amount, db_config=None):
    """
    Transfer funds from one user to another WITHOUT using transactions.
    Each step commits immediately - demonstrating loss of ACID properties.
    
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
        # Connect to the database with autocommit enabled (NO TRANSACTIONS)
        conn = psycopg2.connect(**db_config)
        conn.autocommit = True  # Each statement commits immediately
        cur = conn.cursor()
        
        print(f"⚠️  NO TRANSACTION MODE: Each step will commit immediately!")
        print(f"Transferring ${amount} from user {from_user} to user {to_user}")
        
        # Step A: Deduct amount from from_user (COMMITS IMMEDIATELY)
        print("\n--- Step A: Deducting funds from sender ---")
        cur.execute(
            "UPDATE accounts SET balance = balance - %s WHERE user_id = %s",
            (amount, from_user)
        )
        rows_affected = cur.rowcount
        if rows_affected == 0:
            print(f"ERROR: User {from_user} not found in accounts table")
            return False
        
        # Check balance after deduction (already committed!)
        cur.execute("SELECT balance FROM accounts WHERE user_id = %s", (from_user,))
        new_balance = cur.fetchone()
        if new_balance and new_balance[0] < 0:
            print(f"ERROR: Transfer resulted in negative balance: ${new_balance[0]}")
            print("⚠️  WARNING: Step A is already COMMITTED! Cannot rollback!")
            return False
        
        # Verify Step A with user
        print(f"\n--- Step A Verification ---")
        print(f"What happened: ${amount} was deducted from user {from_user}")
        print(f"New balance for user {from_user}: ${new_balance[0] if new_balance else 'N/A'}")
        print(f"Rows affected: {rows_affected}")
        print(f"⚠️  Step A is already COMMITTED to the database!")
        
        # Wait for user confirmation before proceeding
        input("\nPress Enter to proceed to Step B...")
        
        # Step B: Add amount to to_user (COMMITS IMMEDIATELY)
        print("\n--- Step B: Adding funds to recipient ---")
        cur.execute(
            "UPDATE accounts SET balance = balance + %s WHERE user_id = %s",
            (amount, to_user)
        )
        rows_affected = cur.rowcount
        if rows_affected == 0:
            print(f"ERROR: User {to_user} not found in accounts table")
            print("⚠️  WARNING: Step A is already COMMITTED! Money deducted but not added!")
            print("⚠️  This demonstrates loss of ATOMICITY - partial transaction completed!")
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
        print(f"⚠️  Step B is already COMMITTED to the database!")
        
        # Show final summary
        print("\n--- Transfer Summary ---")
        print(f"Step A: ${amount} deducted from user {from_user} (COMMITTED)")
        print(f"  → User {from_user} balance: ${from_new_balance[0] if from_new_balance else 'N/A'}")
        print(f"Step B: ${amount} added to user {to_user} (COMMITTED)")
        print(f"  → User {to_user} balance: ${to_new_balance[0] if to_new_balance else 'N/A'}")
        print("\n⚠️  Both steps are already committed - no rollback possible!")
        print("⚠️  This demonstrates what happens WITHOUT transactions:")
        print("   - Loss of ATOMICITY: If Step B fails, Step A is already committed")
        print("   - Loss of ISOLATION: Other transactions can see intermediate states")
        print("   - Loss of CONSISTENCY: Database can be in inconsistent state between steps")
        
        return True
        
    except psycopg2.Error as e:
        print(f"Database error: {e}")
        print("⚠️  If Step A already executed, it is COMMITTED and cannot be rolled back!")
        return False
    except Exception as e:
        print(f"Error: {e}")
        print("⚠️  If Step A already executed, it is COMMITTED and cannot be rolled back!")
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
            print("Error: Invalid arguments. Use: python transfer_funds_no_transaction.py <from_user> <to_user> <amount>")
            print("Example: python transfer_funds_no_transaction.py 1 2 100")
    else:
        # Interactive mode - prompt for input
        print("=== Fund Transfer Tool (NO TRANSACTION MODE) ===")
        print("⚠️  WARNING: This version does NOT use transactions!")
        print("⚠️  Each step commits immediately - demonstrating ACID property violations")
        try:
            from_user = int(input("\nEnter sender user_id: "))
            to_user = int(input("Enter recipient user_id: "))
            amount = float(input("Enter amount to transfer: "))
            transfer_funds(from_user, to_user, amount, db_config)
        except ValueError:
            print("Error: Invalid input. Please enter numeric values.")
        except KeyboardInterrupt:
            print("\n\nTransfer cancelled by user.")

