# Transaction Tester and Deadlock Detector

## 1. Project overview
This Python application demonstrates how a DBMS handles concurrent transactions,
locks, deadlocks, and crash recovery.

It uses a simple in-memory database with two records: `Account_A` and `Account_B`.

## 2. Requirements
- Python 3.8 or newer
- No external Python packages are required.

## 3. How to run
1. Extract the ZIP file.
2. Open a terminal or command prompt in the project folder.
3. Run:

   ```bash
   python transaction_tester.py
   ```

4. Select:
   - `1` to run the concurrent transaction and deadlock test.
   - `2` to demonstrate UNDO and REDO recovery.
   - `3` to run both demonstrations.

On some systems, use `python3` instead of `python`.

## 4. Main concepts

### Transaction
A transaction is a group of database operations treated as one logical unit.
The simulator runs T1 and T2 in separate Python threads.

### Lock
A lock controls access to a database resource. This project uses exclusive locks:
only one transaction can hold a resource at a time.

### Wait-For Graph
A directed edge `T1 -> T2` means T1 is waiting for a resource currently held by T2.
A cycle in this graph indicates a deadlock.

### Deadlock resolution
The simulator detects a cycle and aborts the transaction that made the request
which completed the cycle. It releases that transaction's locks, allowing the
other transaction to continue.

### UNDO and REDO
- UNDO restores the old value for an uncommitted transaction.
- REDO reapplies the new value for a committed transaction.

The recovery demonstration simulates a crash after one committed and one
uncommitted update.

## 5. Expected demonstration
The concurrency test should show:
- T1 and T2 starting in separate threads.
- Each transaction acquiring a different account lock.
- Both transactions requesting the other's lock.
- A cycle in the Wait-For Graph.
- One transaction being aborted and its locks released.
- The other transaction completing.

The recovery test should show:
- A committed update being redone.
- An uncommitted update being undone.
- The final database values after recovery.

Thread scheduling can change which transaction becomes the deadlock victim.
That is normal; the important result is that a cycle is detected and one
transaction is aborted so the other can proceed.

## 6. Project structure
- `transaction_tester.py` — complete application source code.
- `README.md` — project explanation and run instructions.

## 7. Limitations
This is a learning simulator, not a production database engine. It uses
in-memory data, exclusive locks, and a simplified transaction log. A real DBMS
also needs durable log storage, checkpoints, isolation-level rules, and more
advanced recovery handling.
##<img width="468" height="771" alt="transaction tester" src="https://github.com/user-attachments/assets/faf14205-2284-464c-8e76-9731059e9594" />
##<img width="401" height="332" alt="transaction tester 2" src="https://github.com/user-attachments/assets/263f9b64-8ac6-4530-a74a-b00933d477af" />



