#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
تشغيل التطبيق
"""
import os
import sys
from io import TextIOWrapper

# إعداد UTF-8 للـ stdout
if sys.stdout.encoding != 'utf-8':
    sys.stdout = TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Set working directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Add current directory to path
sys.path.insert(0, os.getcwd())

try:
    from app import create_app
    
    app = create_app()
    
    # Run the app
    print("\n" + "="*50)
    print("تطبيق إدارة المطعم")
    print("="*50)
    print("🚀 التطبيق يعمل على: http://localhost:5000")
    print("⏹️  اضغط Ctrl+C للإيقاف")
    print("="*50 + "\n")
    
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=False,
        use_reloader=False,
        threaded=True
    )

except Exception as e:
    print(f"❌ خطأ: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
