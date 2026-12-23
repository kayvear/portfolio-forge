import importlib

import pytest


@pytest.mark.parametrize("package", ["data", "portfolio", "agents", "api"])
def test_package_imports(package):
    importlib.import_module(package)
