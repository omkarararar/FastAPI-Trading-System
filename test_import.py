try:
    from models import Base
    print("SUCCESS: Models imported")
except Exception as e:
    import traceback
    print("ERROR importing models:")
    traceback.print_exc()
