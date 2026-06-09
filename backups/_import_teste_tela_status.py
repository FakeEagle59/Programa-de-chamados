import traceback
try:
    import importlib
    importlib.invalidate_caches()
    import tela_status
    print('IMPORT_OK')
except Exception:
    traceback.print_exc()
