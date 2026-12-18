import argparse
import sqlite3
from datetime import datetime

parser = argparse.ArgumentParser()   #creates the main argument parser.
sub = parser.add_subparsers(dest="command", required=True)   #allows your program to have multiple commands.

add_p = sub.add_parser("add")
add_p.add_argument("place")
add_p.add_argument("item")
add_p.add_argument("amount", type=float)

delete_p = sub.add_parser("delete")
delete_p.add_argument("id", type=int)

sub.add_parser("total")
sub.add_parser("list")
sub.add_parser("daily")
sub.add_parser("monthly")
sub.add_parser("byplace")

args = parser.parse_args()

date = datetime.now().strftime("%Y-%m-%d %H:%M")

conn = sqlite3.connect("expenses.db")
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    place TEXT,
    date TEXT,
    item TEXT,
    amount REAL
    )
""")

if args.command == "add":
    if args.amount <= 0:
        print(f"{args.amount} is an invalid amount, Enter valid amount.")
    else:
        cur.execute(
            "INSERT INTO expenses (place, date, item, amount) VALUES (?, ?, ?, ?)",
            (args.place, date, args.item, args.amount)
        )
        conn.commit()
        print(f"Added: {args.item} at {args.place}, {args.amount:.2f}")
    
elif args.command == "delete":
    cur.execute(
        "DELETE FROM expenses WHERE id = ?", (args.id,) 
    )
    conn.commit()
    if cur.rowcount == 0:
        print(f"No expense with id {args.id} found to be deleted.")
    else:
        print(f"Expense {args.id} deleted successfully.")

elif args.command == "total":
    cur.execute("SELECT SUM(amount) FROM expenses")
    row = cur.fetchone()
    total = row[0]
    if total is None:
        print(f"{0:.2f}")
    else:
        print(f"{total:.2f}")
    
elif args.command == "list":
    cur.execute("SELECT * FROM expenses")
    for row in cur.fetchall():
        print(f"{row[0]}: {row[3]} at {row[1]}, {row[4]:.2f} ({row[2]})")
        
elif args.command == "daily":
    cur.execute("""
        SELECT substr(date, 1, 10), SUM(amount)
        FROM expenses
        GROUP BY substr(date, 1, 10)
    """)
    for row in cur.fetchall():
        print(f"{row[0]} {row[1]:.2f}")
        
elif args.command == "monthly":
    cur.execute("""
        SELECT substr(date, 1, 7), SUM(amount)
        FROM expenses
        GROUP BY substr(date, 1, 7)
    """)
    for row in cur.fetchall():
        print(f"{row[0]} {row[1]:.2f}")
  
elif args.command == "byplace":
    cur.execute("""
        SELECT place, SUM(amount)
        FROM expenses
        GROUP BY place
    """)
    for row in cur.fetchall():
        print(f"{row[0]}: {row[1]:.2f}")
        
conn.close()