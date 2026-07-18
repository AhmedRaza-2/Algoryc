import zipfile

with zipfile.ZipFile("upload_me.zip", "w") as zf:
    zf.write("main.py", "form_filler/main.py")
    # OpenHome requires this empty file to treat the folder as a Python module!
    zf.writestr("form_filler/__init__.py", "")
    
print("Created upload_me.zip with __init__.py! Upload this file.")
