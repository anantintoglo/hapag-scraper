#!/usr/bin/env python3
"""
Quick structure validation test without browser execution.
Tests: imports, function definitions, logic flow.
"""

import sys
import ast


def test_imports():
    """Test if all required imports are syntactically correct."""
    print("Testing imports...")

    try:
        # Test utils.py
        with open("utils.py") as f:
            compile(f.read(), "utils.py", "exec")
        print("  ✓ utils.py syntax valid")

        # Test scraper.py (without playwright import)
        with open("scraper.py") as f:
            code = f.read()
            # Check structure without importing playwright
            ast.parse(code)
        print("  ✓ scraper.py syntax valid")

        # Test main.py
        with open("main.py") as f:
            compile(f.read(), "main.py", "exec")
        print("  ✓ main.py syntax valid")

    except SyntaxError as e:
        print(f"  ✗ Syntax error: {e}")
        return False

    return True


def test_function_definitions():
    """Verify all required functions are defined."""
    print("\nTesting function definitions...")

    with open("scraper.py") as f:
        tree = ast.parse(f.read())

    classes = {node.name: node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)}

    if "HapagInlandTariffScraper" not in classes:
        print("  ✗ Missing HapagInlandTariffScraper class")
        return False

    print("  ✓ HapagInlandTariffScraper class found")

    # Get methods
    scraper_class = classes["HapagInlandTariffScraper"]
    methods = [node.name for node in ast.walk(scraper_class) if isinstance(node, ast.FunctionDef)]

    required_methods = ["fill_form", "submit_form", "extract_table_data", "run"]
    for method in required_methods:
        if method in methods:
            print(f"  ✓ Method '{method}' defined")
        else:
            print(f"  ✗ Missing method '{method}'")
            return False

    return True


def test_utils_functions():
    """Test utils.py functions."""
    print("\nTesting utils.py functions...")

    with open("utils.py") as f:
        tree = ast.parse(f.read())

    functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

    required = ["save_to_json", "get_user_input"]
    for func in required:
        if func in functions:
            print(f"  ✓ Function '{func}' defined")
        else:
            print(f"  ✗ Missing function '{func}'")
            return False

    return True


def test_selectors():
    """Check if selectors are defined (not placeholders)."""
    print("\nTesting selectors...")

    with open("scraper.py") as f:
        content = f.read()

    # Check for placeholder indicators
    placeholders = ["TODO", "FIXME", "YOUR_", "PLACEHOLDER"]
    for placeholder in placeholders:
        if placeholder in content:
            print(f"  ✗ Found placeholder: {placeholder}")
            return False

    print("  ✓ No placeholders found")

    # Check for key selectors
    key_selectors = [
        "table tbody tr",
        "button:has-text('Find')",
        "text=Inland Tariff"
    ]

    for selector in key_selectors:
        if selector in content:
            print(f"  ✓ Found selector: '{selector}'")
        else:
            print(f"  ⚠ Selector not found: '{selector}'")

    return True


def test_output_directory():
    """Test output directory creation logic."""
    print("\nTesting output directory logic...")

    import os

    # Test save_to_json function
    sys.path.insert(0, ".")
    from utils import save_to_json

    test_data = [{"test": "data"}]
    test_file = "output/test_result.json"

    try:
        filename = save_to_json(test_data, test_file)
        print(f"  ✓ Created test file: {filename}")

        # Verify file exists
        if os.path.exists(test_file):
            print(f"  ✓ File exists and is readable")

            # Clean up
            os.remove(test_file)
            print(f"  ✓ Cleanup successful")
        else:
            print(f"  ✗ File not created")
            return False

    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

    return True


def main():
    print("=" * 60)
    print("Hapag Scraper Structure Validation Test")
    print("=" * 60)

    tests = [
        test_imports,
        test_function_definitions,
        test_utils_functions,
        test_selectors,
        test_output_directory,
    ]

    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n✗ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)

    print("\n" + "=" * 60)
    print(f"Results: {sum(results)}/{len(results)} tests passed")
    print("=" * 60)

    if all(results):
        print("\n✅ All structural tests passed!")
        print("\nTo run full browser test:")
        print("  1. Install: pip install playwright")
        print("  2. Setup: playwright install chromium")
        print("  3. Run: python main.py")
        return 0
    else:
        print("\n❌ Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
