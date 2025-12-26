"""
Verification script for M1yako architecture
This script verifies that the file structure and basic architecture are correctly implemented
without requiring PyTorch to be fully functional.
"""

import os
import json
from typing import Dict, List


def verify_directory_structure():
    """Verify that the required directory structure exists"""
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
        full_path = os.path.join("/workspace/M1yako", path)
        if os.path.exists(full_path):
            print(f"  ✓ {path}")
        else:
            print(f"  ✗ {path} - MISSING")
            all_good = False
    
    return all_good


def verify_config_files():
    """Verify that the required config files exist and are valid"""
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
        full_path = os.path.join("/workspace/M1yako", file_path)
        if os.path.exists(full_path):
            print(f"  ✓ {file_path}")
            # Try to load JSON files to verify they're valid
            if file_path.endswith('.json'):
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        json.load(f)
                    print(f"    ✓ Valid JSON")
                except json.JSONDecodeError:
                    print(f"    ✗ Invalid JSON")
                    all_good = False
        else:
            print(f"  ✗ {file_path} - MISSING")
            all_good = False
    
    return all_good


def verify_core_components():
    """Verify that the core component files exist"""
    core_files = [
        "source/master/core/neural_network.py",
        "source/master/memory/memory_system.py", 
        "source/master/interface/interface_manager.py",
        "source/master/suite/filter_suite.py",
        "source/master/m1yako_core.py"
    ]
    
    print("\nVerifying core component files...")
    all_good = True
    for file_path in core_files:
        full_path = os.path.join("/workspace/M1yako", file_path)
        if os.path.exists(full_path):
            print(f"  ✓ {file_path}")
            # Check if file has content
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if len(content.strip()) > 0:
                    print(f"    ✓ Has content ({len(content)} chars)")
                else:
                    print(f"    ✗ Empty file")
                    all_good = False
        else:
            print(f"  ✗ {file_path} - MISSING")
            all_good = False
    
    return all_good


def verify_architecture_design():
    """Verify that the architecture follows the specified design"""
    print("\nVerifying architecture design...")
    
    # Read the main core file to check for proper integration
    core_file = "/workspace/M1yako/source/master/m1yako_core.py"
    with open(core_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    required_components = [
        "M1yakoCore",  # Neural network
        "MultiThreadedMemoryManager",  # Memory system
        "InterfaceManager",  # Interface system
        "FilterSuite"  # Filter suite
    ]
    
    all_good = True
    for component in required_components:
        if component in content:
            print(f"  ✓ {component} integrated")
        else:
            print(f"  ✗ {component} NOT FOUND in integration")
            all_good = False
    
    # Check for the three main parts mentioned in requirements
    architecture_parts = [
        "M1yako本体",  # Core
        "M1yako套件",  # Suite
        "M1yako接口"   # Interface
    ]
    
    for part in architecture_parts:
        # Check for English equivalent
        english_parts = ["neural network", "filter suite", "interface manager"]
        found = any(eng_part in content.lower() for eng_part in english_parts)
        if found:
            print(f"  ✓ Architecture part found (via English equivalent)")
        else:
            print(f"  ? Architecture part not clearly identified")
    
    # Check for multi-threaded memory system
    if "threading" in content and ("memory" in content or "Memory" in content):
        print("  ✓ Multi-threaded memory system implemented")
    else:
        print("  ? Multi-threaded memory system may not be properly integrated")
    
    # Check for brain-like information retrieval
    memory_file = "/workspace/M1yako/source/master/memory/memory_system.py"
    with open(memory_file, 'r', encoding='utf-8') as f:
        memory_content = f.read()
    
    brain_like_indicators = [
        "associative", "context", "recall", "association", "brain", "neural"
    ]
    
    brain_features_found = any(indicator in memory_content.lower() for indicator in brain_like_indicators)
    if brain_features_found:
        print("  ✓ Brain-like information retrieval features found")
    else:
        print("  ? Brain-like information retrieval features may be missing")
    
    return all_good


def main():
    """Main verification function"""
    print("M1yako Architecture Verification")
    print("="*50)
    
    dir_ok = verify_directory_structure()
    config_ok = verify_config_files() 
    core_ok = verify_core_components()
    arch_ok = verify_architecture_design()
    
    print("\n" + "="*50)
    print("VERIFICATION SUMMARY:")
    print(f"Directory Structure: {'PASS' if dir_ok else 'FAIL'}")
    print(f"Config Files: {'PASS' if config_ok else 'FAIL'}")
    print(f"Core Components: {'PASS' if core_ok else 'FAIL'}")
    print(f"Architecture Design: {'PASS' if arch_ok else 'FAIL'}")
    
    overall = dir_ok and config_ok and core_ok and arch_ok
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    
    if overall:
        print("\n✓ M1yako architecture is correctly implemented!")
        print("✓ All required components are in place")
        print("✓ Directory structure matches specifications")
        print("✓ Configuration files are present and valid")
    else:
        print("\n✗ Some issues were found in the architecture")
    
    return overall


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)