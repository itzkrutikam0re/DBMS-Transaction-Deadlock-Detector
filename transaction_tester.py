"""
Transaction Tester and Deadlock Detector
Database Management Systems mini-project

Run:
    python transaction_tester.py

This is an educational in-memory simulation. It uses Python threads for
concurrent transactions and a logical lock manager so a deadlock can be
detected without freezing the program.
"""

from collections import defaultdict
from threading import Barrier, Lock, Thread
from time import sleep


class WaitForGraph:
    """Directed graph: T1 -> T2 means T1 is waiting for a lock held by T2."""

    def __init__(self):
        self.edges = defaultdict(set)

    def add_edge(self, waiting_tx, holding_tx):
        self.edges[waiting_tx].add(holding_tx)

    def remove_transaction(self, tx_id):
        self.edges.pop(tx_id, None)
        for targets in self.edges.values():
            targets.discard(tx_id)

    def find_cycle(self):
        """Return one cycle as a list of transaction IDs, or None."""
        visited = set()
        active = set()
        path = []

        def visit(node):
            visited.add(node)
            active.add(node)
            path.append(node)

            for neighbour in self.edges.get(node, set()):
                if neighbour not in visited:
                    result = visit(neighbour)
                    if result:
                        return result
                elif neighbour in active:
                    start = path.index(neighbour)
                    return path[start:] + [neighbour]

            path.pop()
            active.remove(node)
            return None

        for node in list(self.edges):
            if node not in visited:
                result = visit(node)
                if result:
                    return result
        return None

    def display(self):
        if not self.edges or not any(self.edges.values()):
            print("  Wait-For Graph: no waiting relationships")
            return
        print("  Wait-For Graph:")
        for tx_id in sorted(self.edges):
            for holder in sorted(self.edges[tx_id]):
                print(f"    {tx_id} --> {holder}")


class LockManager:
    """A small exclusive-lock manager with deadlock detection."""

    def __init__(self):
        self.lock_table = {}       # resource -> transaction holding it
        self.held_locks = defaultdict(set)
        self.graph = WaitForGraph()
        self.mutex = Lock()
        self.aborted = set()

    def acquire(self, tx_id, resource):
        with self.mutex:
            if tx_id in self.aborted:
                return False

            holder = self.lock_table.get(resource)

            if holder is None or holder == tx_id:
                self.lock_table[resource] = tx_id
                self.held_locks[tx_id].add(resource)
                self.graph.remove_transaction(tx_id)
                print(f"{tx_id} LOCK GRANTED on {resource}")
                return True

            print(f"{tx_id} must WAIT for {resource}; it is held by {holder}")
            self.graph.add_edge(tx_id, holder)

            cycle = self.graph.find_cycle()
            if cycle:
                print("\n*** DEADLOCK DETECTED ***")
                print("Cycle:", " -> ".join(cycle))
                # The transaction that made the final request is selected
                # as the victim in this simple teaching example.
                print(f"Victim selected: {tx_id}")
                self.abort(tx_id)
                return False

            self.graph.display()
            return False

    def abort(self, tx_id):
        """Abort a transaction and release all its locks."""
        self.aborted.add(tx_id)
        for resource in list(self.held_locks.get(tx_id, set())):
            if self.lock_table.get(resource) == tx_id:
                del self.lock_table[resource]
                print(f"  Released {resource} from {tx_id}")
        self.held_locks.pop(tx_id, None)
        self.graph.remove_transaction(tx_id)
        print(f"{tx_id} ABORTED to resolve the deadlock.\n")

    def release_all(self, tx_id):
        with self.mutex:
            for resource in list(self.held_locks.get(tx_id, set())):
                if self.lock_table.get(resource) == tx_id:
                    del self.lock_table[resource]
                    print(f"{tx_id} RELEASED {resource}")
            self.held_locks.pop(tx_id, None)
            self.graph.remove_transaction(tx_id)

    def show_locks(self):
        print("\nCURRENT LOCK TABLE")
        if not self.lock_table:
            print("  No locks are currently held.")
        else:
            for resource, holder in sorted(self.lock_table.items()):
                print(f"  {resource}: held by {holder}")


class TransactionSimulator:
    """Runs two transactions in separate threads to demonstrate concurrency."""

    def __init__(self):
        self.lock_manager = LockManager()
        self.start_barrier = Barrier(2)
        self.results_lock = Lock()
        self.completed = []

    def transaction(self, tx_id, first_resource, second_resource):
        print(f"\n{tx_id} STARTED")
        if not self.lock_manager.acquire(tx_id, first_resource):
            return

        # Both transactions hold their first lock before requesting the
        # other resource. This creates the classic circular-wait situation.
        self.start_barrier.wait()

        if tx_id in self.lock_manager.aborted:
            return

        got_second = self.lock_manager.acquire(tx_id, second_resource)

        # If this transaction was the first one to wait, retry after the
        # other transaction is aborted and releases its locks.
        if not got_second and tx_id not in self.lock_manager.aborted:
            for _ in range(20):
                sleep(0.05)
                if self.lock_manager.acquire(tx_id, second_resource):
                    got_second = True
                    break
                if tx_id in self.lock_manager.aborted:
                    break

        if got_second and tx_id not in self.lock_manager.aborted:
            print(f"{tx_id} COMPLETED successfully.")
            with self.results_lock:
                self.completed.append(tx_id)
            self.lock_manager.release_all(tx_id)

    def run(self):
        print("=" * 62)
        print(" TRANSACTION TESTER AND DEADLOCK DETECTOR")
        print("=" * 62)
        print("Starting T1 and T2 concurrently...")
        t1 = Thread(target=self.transaction, args=("T1", "Account_A", "Account_B"))
        t2 = Thread(target=self.transaction, args=("T2", "Account_B", "Account_A"))
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        self.lock_manager.show_locks()
        print("\nConcurrency test summary")
        print("  Completed:", ", ".join(self.completed) if self.completed else "None")
        print("  Aborted:", ", ".join(sorted(self.lock_manager.aborted)) or "None")


class RecoveryManager:
    """
    Demonstrates write-ahead logging with simple UNDO/REDO.

    Log record format:
      (transaction, account, old_value, new_value, status)
    """

    def __init__(self):
        self.database = {"Account_A": 1000, "Account_B": 500}
        self.log = []

    def update(self, tx_id, account, new_value, committed=False):
        old_value = self.database[account]
        self.log.append({
            "tx": tx_id,
            "account": account,
            "old": old_value,
            "new": new_value,
            "committed": committed,
        })
        self.database[account] = new_value

    def show_database(self, heading):
        print(f"\n{heading}")
        for account, balance in self.database.items():
            print(f"  {account} = {balance}")

    def show_log(self):
        print("\nTRANSACTION LOG")
        for item in self.log:
            status = "COMMITTED" if item["committed"] else "UNCOMMITTED"
            print(
                f"  {item['tx']}: {item['account']} | "
                f"old={item['old']} | new={item['new']} | {status}"
            )

    def recover_after_crash(self):
        print("\nSimulated system crash! Starting recovery...")
        # REDO committed operations in log order.
        print("\nREDO phase: reapply committed transactions.")
        for item in self.log:
            if item["committed"]:
                self.database[item["account"]] = item["new"]
                print(f"  REDO {item['tx']}: set {item['account']} to {item['new']}")

        # UNDO uncommitted operations in reverse log order.
        print("\nUNDO phase: reverse uncommitted transactions.")
        for item in reversed(self.log):
            if not item["committed"]:
                self.database[item["account"]] = item["old"]
                print(f"  UNDO {item['tx']}: restore {item['account']} to {item['old']}")

        self.show_database("DATABASE AFTER RECOVERY")


def run_recovery_demo():
    print("\n" + "=" * 62)
    print(" RECOVERY DEMONSTRATION (UNDO AND REDO)")
    print("=" * 62)
    recovery = RecoveryManager()
    recovery.show_database("DATABASE BEFORE TRANSACTIONS")

    # T3 is committed; its change must be REDONE after the crash.
    recovery.update("T3", "Account_A", 900, committed=True)
    # T4 is not committed; its change must be UNDONE after the crash.
    recovery.update("T4", "Account_B", 700, committed=False)

    recovery.show_database("DATABASE STATE AT THE MOMENT OF CRASH")
    recovery.show_log()
    recovery.recover_after_crash()


def main():
    print("Choose an option:")
    print("1. Run concurrent transaction and deadlock test")
    print("2. Demonstrate recovery using UNDO and REDO")
    print("3. Run both demonstrations")
    choice = input("Enter your choice (1/2/3): ").strip()

    if choice == "1":
        TransactionSimulator().run()
    elif choice == "2":
        run_recovery_demo()
    elif choice == "3":
        TransactionSimulator().run()
        run_recovery_demo()
    else:
        print("Invalid choice. Please run the program again and enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
