#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
تشغيل خادم Flask لـ Electron
هذا الملف مخصص للعمل مع Electron فقط - يعطل debug mode لتجنب المشاكل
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
    
    # Run the app - بدون debug mode لتجنب مشاكل Electron
    print("\n" + "="*50)
    print("🚀 خادم Flask جاهز للاتصال مع Electron")
    print("="*50 + "\n")
    sys.stdout.flush()
    
    app.run(
        host='127.0.0.1',
        port=5001,
        debug=False,
        use_reloader=False,
        threaded=True
    )

except Exception as e:
    print(f"❌ خطأ: {str(e)}", file=sys.stderr)
    import traceback
    traceback.print_exc()
    sys.exit(1)
