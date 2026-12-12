ABC Retail Data Warehouse - Local Web Application

التشغيل:
1) ثبّت Python 3.10 أو أحدث، وفعل Add Python to PATH أثناء التثبيت.
2) فك ضغط الملف.
3) افتح مجلد ABC_Retail_Web في VS Code.
4) افتح Terminal داخل المجلد واكتب:
   py -m pip install -r requirements.txt
   py app.py
5) افتح المتصفح على:
   http://127.0.0.1:5000

ملاحظات مهمة عن الدقة:
- التطبيق يستخدم SQLite المدمجة مع Python لتسهيل التشغيل المحلي دون تثبيت MySQL أو XAMPP.
- تم إنشاء جداول Star Schema الخمسة: Fact_Sales وDim_Date وDim_Customer وDim_Product وDim_Branch.
- ملف PDF يعرض عينات من البيانات ونتائج إجمالية، ولا يحتوي على ملف Excel الكامل ذي 280 صفاً.
- لذلك يحتوي التطبيق على 80 معاملة توضيحية مولّدة للتجربة، وليست البيانات الأصلية ولا تعيد إنتاج إجماليات PDF.
- صفحة PDF Reference تعرض الأرقام المنشورة في التقرير كمرجع منفصل، ولا تدّعي أنها ناتجة عن بيانات العرض.
- يمكن استبدال بيانات العرض بالبيانات الأصلية عند توفر ملف Excel الكامل.
