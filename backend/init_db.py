#!/usr/bin/env python3
"""初始化数据库"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from database import init_database

if __name__ == "__main__":
    print("🔄 Initializing database...")
    init_database()
    print("✅ Done!")
