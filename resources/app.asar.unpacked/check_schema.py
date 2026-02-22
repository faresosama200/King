#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3

db_path = 'instance/restaurant.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get schema for menu_items table
cursor.execute("PRAGMA table_info(menu_items)")
columns = cursor.fetchall()

print("Menu Items Table Schema:")
print("=" * 60)
for col in columns:
    col_id, col_name, col_type, not_null, default, pk = col
    print(f"  {col_name:20} | {col_type:10} | PK={bool(pk)}, NOT NULL={bool(not_null)}")

conn.close()
