"""
Verification script for M1yako architecture.
Checks directory structure and chat-only architecture consistency.
"""

import os
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def verify_directory_structure():
    required_paths = [
        "config",
        "config/interface",
        "config/M1yako",
        "config/suite",
        "memory",
        "memory/deep_memory",
        "memory/short_memory",
        "source",
        "source/main",
        "source/master",
        "source/master/core",
        "source/master/memory",
        "source/master/interface",
        "source/master/suite"
    ]

    print("Verifying directory structure...")
    all_good = True
    for path in required_paths:
        full_path = ROOT / path
        if full_path.exists():
            print(f"  ✓ {path}")
        else:
            print(f"  ✗ {path} - MISSING")
            all_good = False

    return all_good


def verify_config_files():
    config_files = [
        "mainconf.json",
        "config/etc.json",
        "config/filter.json",
        "config/main.json",
        "config/M1yako.toml"
    ]

    print("\nVerifying config files...")
    all_good = True
    for file_path in config_files:
        full_path = ROOT / file_path
        if full_path.exists():
            print(f"  ✓ {file_path}")
            if file_path.endswith('.json'):
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        json.load(f)
                    print("    ✓ Valid JSON")
                except json.JSONDecodeError:
                    print("    ✗ Invalid JSON")
                    all_good = False
        else:
            print(f"  ✗ {file_path} - MISSING")
            all_good = False

    return all_good


def verify_core_components():
    core_files = [
        "source/master/core/neural_network.py",
        "source/master/core/llm_engine.py",
        "source/master/memory/memory_system.py",
        "source/master/interface/interface_manager.py",
        "source/master/suite/filter_suite.py",
        "source/master/m1yako_core.py"
    ]

    print("\nVerifying core component files...")
    all_good = True
    for file_path in core_files:
        full_path = ROOT / file_path
        if full_path.exists():
            print(f"  ✓ {file_path}")
            if full_path.read_text(encoding='utf-8').strip():
                print("    ✓ Has content")
            else:
                print("    ✗ Empty file")
                all_good = False
        else:
            print(f"  ✗ {file_path} - MISSING")
            all_good = False

    return all_good


def verify_architecture_design():
    print("\nVerifying architecture design...")
    core_file = ROOT / "source/master/m1yako_core.py"
    content = core_file.read_text(encoding='utf-8')

    required_components = ["LLMEngine", "MultiThreadedMemoryManager", "InterfaceManager", "FilterSuite", "ChatInterface"]
    all_good = True

    for component in required_components:
        if component in content:
            print(f"  ✓ {component} integrated")
        else:
            print(f"  ✗ {component} NOT FOUND")
            all_good = False

    removed_components = ["TwitchInterface", "GameInterface"]
    for component in removed_components:
        if component in content:
            print(f"  ✗ {component} should be removed")
            all_good = False
        else:
            print(f"  ✓ {component} removed")

    return all_good


def main():
    print("M1yako Architecture Verification")
    print("=" * 50)

    dir_ok = verify_directory_structure()
    config_ok = verify_config_files()
    core_ok = verify_core_components()
    arch_ok = verify_architecture_design()

    print("\n" + "=" * 50)
    print("VERIFICATION SUMMARY:")
    print(f"Directory Structure: {'PASS' if dir_ok else 'FAIL'}")
    print(f"Config Files: {'PASS' if config_ok else 'FAIL'}")
    print(f"Core Components: {'PASS' if core_ok else 'FAIL'}")
    print(f"Architecture Design: {'PASS' if arch_ok else 'FAIL'}")

    overall = dir_ok and config_ok and core_ok and arch_ok
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return overall


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
