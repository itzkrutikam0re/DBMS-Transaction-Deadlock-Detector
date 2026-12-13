# PROJECT REPORT
## Construct a Transaction Tester and Deadlock Detector

**Subject:** Database Management Systems  
**Project type:** Python command-line application

## 1. Introduction
A database management system allows multiple transactions to access data at the
same time. Locks help prevent conflicting operations, but transactions can
sometimes wait for one another forever. This situation is called a deadlock.

This project builds a small transaction tester that demonstrates concurrent
transactions, lock management, deadlock detection using a Wait-For Graph, and
recovery using UNDO and REDO.

## 2. Objectives
1. Simulate two or more concurrent database transactions.
2. Manage exclusive locks on database resources.
3. Detect deadlocks by finding cycles in a Wait-For Graph.
4. Resolve a deadlock by aborting one transaction and releasing its locks.
5. Demonstrate UNDO and REDO after a simulated crash.
6. Provide a simple command-line interface.

## 3. Tools and technologies
- Programming language: Python
- Libraries: `threading`, `collections`, and `time` (Python standard library)
- Interface: Command-line menu
- Database: Small in-memory example with Account_A and Account_B

No external package installation is needed.

## 4. System design
The program is divided into four main parts:

### 4.1 TransactionSimulator
Starts T1 and T2 in separate threads. Each transaction first locks one account
and then requests the other account. A thread barrier makes sure both first
locks have been acquired before the second requests are made.

### 4.2 LockManager
Maintains a lock table showing which transaction owns each resource. If a
resource is already held by another transaction, the requesting transaction
must wait.

### 4.3 WaitForGraph
Represents waiting relationships as directed edges. For example, `T1 -> T2`
means T1 is waiting for a resource held by T2. A cycle means that the
transactions are deadlocked.

### 4.4 RecoveryManager
Maintains a simple log containing the transaction ID, account, old value, new
value, and commit status. After a simulated crash, it redoes committed updates
and undoes uncommitted updates.

## 5. Deadlock example
The test creates this situation:

1. T1 locks Account_A.
2. T2 locks Account_B.
3. T1 requests Account_B and waits for T2.
4. T2 requests Account_A and waits for T1.
5. The graph contains `T1 -> T2` and `T2 -> T1`.
6. The cycle detector identifies the deadlock.
7. One transaction is selected as the victim and aborted.
8. Its locks are released, allowing the other transaction to finish.

The program selects the transaction whose request completes the cycle as the
victim. Thread scheduling can mean either T1 or T2 is selected.

## 6. Recovery example
The recovery test starts with:
- Account_A = 1000
- Account_B = 500

It then records:
- T3 changes Account_A to 900 and commits.
- T4 changes Account_B to 700 but does not commit.
- A crash is simulated.

During recovery:
- REDO reapplies T3, so Account_A remains 900.
- UNDO restores T4's old value, so Account_B returns to 500.

Final recovered values:
- Account_A = 900
- Account_B = 500

## 7. How to execute
1. Extract `Transaction_Tester_Deadlock_Detector_Project.zip`.
2. Open a terminal in the extracted folder.
3. Run `python transaction_tester.py` (or `python3 transaction_tester.py`).
4. Enter 1, 2, or 3 in the menu.

## 8. Evaluation criteria
- **Code quality and readability:** The application uses separate classes,
  descriptive names, and comments.
- **Functionality and accuracy:** It demonstrates concurrent transactions,
  lock conflicts, cycle detection, deadlock resolution, and recovery.
- **Efficiency and best practices:** The Wait-For Graph uses depth-first
  search for cycle detection. Standard-library modules are used, so no
  third-party dependencies are required.

## 9. Limitations
This is an educational simulator rather than a production DBMS. The database
and log are stored in memory, and the recovery demonstration is a controlled
simulation. A production DBMS would require durable log storage, checkpoints,
more complete transaction scheduling, and stronger crash consistency.

## 10. Conclusion
The project demonstrates how concurrent transactions can create a deadlock,
how a Wait-For Graph can detect the circular wait, and how aborting one
transaction releases locks so another can continue. It also demonstrates
the basic recovery rule of redoing committed work and undoing uncommitted
work. Therefore, the project covers the main implementation requirements
provided in the assignment.
