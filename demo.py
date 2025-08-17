#!/usr/bin/env python3

"""
Enhanced Password Cracker Demo
Demonstrates all features of the enhanced password cracker
"""

import hashlib
import os
import subprocess
import sys
from datetime import datetime

def print_header(title):
    """Print a formatted header."""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_section(title):
    """Print a formatted section."""
    print(f"\n--- {title} ---")

def create_test_hashes():
    """Create test hashes for demonstration."""
    test_passwords = {
        "password": "password",
        "admin": "admin", 
        "123456": "123456",
        "secret": "secret",
        "test": "test"
    }
    
    hashes = {}
    for name, password in test_passwords.items():
        hashes[name] = {
            "md5": hashlib.md5(password.encode()).hexdigest(),
            "sha1": hashlib.sha1(password.encode()).hexdigest(),
            "sha256": hashlib.sha256(password.encode()).hexdigest(),
            "sha512": hashlib.sha512(password.encode()).hexdigest()
        }
    
    return hashes

def run_command(cmd, description):
    """Run a command and display results."""
    print(f"\n{description}:")
    print(f"Command: {cmd}")
    print("-" * 40)
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.stdout:
            print("Output:")
            print(result.stdout)
        if result.stderr:
            print("Errors:")
            print(result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"Error running command: {e}")
        return False

def main():
    """Main demo function."""
    print_header("Enhanced Password Cracker Demo")
    print("This demo showcases all the enhanced features of the password cracker")
    
    # Check if required files exist
    if not os.path.exists("passwordCraker.py"):
        print("ERROR: passwordCraker.py not found!")
        return
    
    if not os.path.exists("sample_wordlist.txt"):
        print("ERROR: sample_wordlist.txt not found!")
        return
    
    # Create test hashes
    print_section("Creating Test Hashes")
    hashes = create_test_hashes()
    
    for password, hash_dict in hashes.items():
        print(f"\nPassword: '{password}'")
        for hash_type, hash_value in hash_dict.items():
            print(f"  {hash_type.upper()}: {hash_value}")
    
    # Demo 1: Basic MD5 cracking
    print_section("Demo 1: Basic MD5 Password Cracking")
    md5_hash = hashes["password"]["md5"]
    success = run_command(
        f'python passwordCraker.py -H {md5_hash} -t md5 -w sample_wordlist.txt',
        "Cracking MD5 hash of 'password'"
    )
    
    # Demo 2: SHA256 cracking with more threads
    print_section("Demo 2: SHA256 Cracking with Multiple Threads")
    sha256_hash = hashes["admin"]["sha256"]
    success = run_command(
        f'python passwordCraker.py -H {sha256_hash} -t sha256 -w sample_wordlist.txt -j 8',
        "Cracking SHA256 hash of 'admin' with 8 threads"
    )
    
    # Demo 3: Rainbow table generation
    print_section("Demo 3: Rainbow Table Generation")
    success = run_command(
        'python passwordCraker.py -H dummy -t md5 -w sample_wordlist.txt --generate-rainbow',
        "Generating MD5 rainbow table from wordlist"
    )
    
    # Demo 4: Using rainbow table for instant cracking
    if os.path.exists("rainbow_md5.json"):
        print_section("Demo 4: Rainbow Table Usage")
        success = run_command(
            f'python passwordCraker.py -H {md5_hash} -t md5 -w sample_wordlist.txt --rainbow-table rainbow_md5.json',
            "Using rainbow table for instant password cracking"
        )
    
    # Demo 5: Custom output file
    print_section("Demo 5: Custom JSON Report")
    success = run_command(
        f'python passwordCraker.py -H {hashes["secret"]["md5"]} -t md5 -w sample_wordlist.txt -o demo_report.json',
        "Cracking with custom JSON report output"
    )
    
    # Demo 6: Different hash types
    print_section("Demo 6: Multiple Hash Types")
    for hash_type in ["sha1", "sha512"]:
        hash_value = hashes["test"][hash_type]
        success = run_command(
            f'python passwordCraker.py -H {hash_value} -t {hash_type} -w sample_wordlist.txt --no-progress',
            f"Cracking {hash_type.upper()} hash of 'test' (no progress bar)"
        )
    
    # Demo 7: Failed cracking attempt
    print_section("Demo 7: Failed Cracking Attempt")
    fake_hash = "a" * 32  # Invalid MD5 hash
    success = run_command(
        f'python passwordCraker.py -H {fake_hash} -t md5 -w sample_wordlist.txt',
        "Attempting to crack a non-existent password"
    )
    
    # Show generated files
    print_section("Generated Files")
    generated_files = []
    for file in os.listdir("."):
        if file.startswith("password_crack_report_") or file.startswith("rainbow_"):
            generated_files.append(file)
    
    if generated_files:
        print("Generated files:")
        for file in sorted(generated_files):
            size = os.path.getsize(file)
            print(f"  {file} ({size} bytes)")
    else:
        print("No generated files found.")
    
    # Performance comparison
    print_section("Performance Comparison")
    print("Rainbow table vs. traditional cracking:")
    print("- Rainbow table: Instant lookup (O(1))")
    print("- Traditional: Linear search (O(n))")
    print("- Multithreading: Parallel processing")
    print("- Progress bar: Real-time feedback")
    
    # Security notes
    print_section("Security Notes")
    print("⚠️  IMPORTANT:")
    print("- This tool is for educational purposes only")
    print("- Only use on systems you own or have permission to test")
    print("- Rainbow tables can be large - ensure sufficient storage")
    print("- Hash values should be obtained through legitimate means")
    
    print_header("Demo Complete")
    print("All enhanced password cracker features have been demonstrated!")
    print("\nTo run the GUI version:")
    print("  python password_cracker_gui.py")
    print("\nFor help:")
    print("  python passwordCraker.py --help")

if __name__ == "__main__":
    main() 