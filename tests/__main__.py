"""Run every test:  python3 -m tests"""
import importlib

for part in ("physics", "camera", "players", "match", "dust", "pixels"):
    try:
        module = importlib.import_module(f"tests.test_{part}")
    except ModuleNotFoundError as error:
        if error.name != "PIL":
            raise
        print("skip  pixels (needs Pillow)")
        continue
    print(part)
    for name, test in list(vars(module).items()):
        if name.startswith("test_"):
            test()
            print("ok  ", name[5:].replace("_", " "))
