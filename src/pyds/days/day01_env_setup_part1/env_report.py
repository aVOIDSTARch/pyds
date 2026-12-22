# env_report.py
# This script generates a report of the current environment setup, including Python version, import paths, and system information.

import platform
import sys
import sysconfig
from typing import Any


def get_info() -> dict[str, Any]:
    """Retrieve system information"""
    prefix_matches: bool = sys.base_prefix == sys.prefix
    return {
        "version": platform.python_version(),
        "platform": platform.system(),
        "architecture": platform.machine(),
        "implementation": sys.implementation.name,
        "packages_path": sysconfig.get_paths()["purelib"],
        "python_interpreter_path": sys.executable,
        "prefix_matches": prefix_matches,
        "sys_path": sys.path,
    }


def print_env_report(sys_info: dict[str, str]) -> None:
    # Output results
    print(f"{'Interpreter Path:':<20}{sys_info['python_interpreter_path']}")
    print(f"{'Version:':<20}{sys_info['version']}")
    print(f"{'Platform:':<20}{sys_info['platform']}")
    print(f"{'Architecture:':<20}{sys_info['architecture']}")
    print(f"{'Implementation:':<20}{sys_info['implementation']}")
    print(f"{'Packages Path:':<20}{sys_info['packages_path']}")

    # Print whether running in a virtual environment
    if sys_info["prefix_matches"]:
        print(f"{'In Venv:':<20}Not running in a virtual environment.")
    else:
        print(f"{'In Venv:':<20}Running in a virtual environment.")
    print()

    # Print first 5 import search paths
    print("First 5 Import Search Paths:")
    for i, entry in enumerate(sys_info["sys_path"][:5], start=1):
        print(f"{'Directory':<20}#{i}: {entry}")


# main function to execute the environment report generation
def main() -> None:
    print("Generating Environment Report...")
    print()
    print_env_report(get_info())
    print()
    print("Environment Report Generation Complete.")


if __name__ == "__main__":
    main()
