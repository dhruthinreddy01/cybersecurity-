#!/usr/bin/env python3

"""
Enhanced Password Cracker
Author: Enhanced version based on original by Nik Alleyne
Features: Multi-hash support, multithreading, CLI, progress bar, rainbow tables, JSON reporting
"""

import argparse
import hashlib
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    from tqdm import tqdm
except ImportError:
    print("Warning: tqdm not found. Install with: pip install tqdm")
    tqdm = None

# Hash algorithms supported
HASH_ALGORITHMS = {
    'md5': hashlib.md5,
    'sha1': hashlib.sha1,
    'sha256': hashlib.sha256,
    'sha512': hashlib.sha512
}

class PasswordCracker:
    def __init__(self, hash_value: str, hash_type: str, wordlist_path: str, 
                 max_workers: int = 4, rainbow_table_path: Optional[str] = None):
        self.hash_value = hash_value.lower()
        self.hash_type = hash_type.lower()
        self.wordlist_path = wordlist_path
        self.max_workers = max_workers
        self.rainbow_table_path = rainbow_table_path
        self.rainbow_table = {}
        self.start_time = None
        self.end_time = None
        self.cracked_password = None
        
        if self.hash_type not in HASH_ALGORITHMS:
            raise ValueError(f"Unsupported hash type: {hash_type}. Supported: {list(HASH_ALGORITHMS.keys())}")
    
    def hash_password(self, password: str) -> str:
        """Hash a password using the specified algorithm."""
        hash_func = HASH_ALGORITHMS[self.hash_type]
        return hash_func(password.encode('utf-8')).hexdigest()
    
    def load_rainbow_table(self) -> bool:
        """Load existing rainbow table if available."""
        if not self.rainbow_table_path or not os.path.exists(self.rainbow_table_path):
            return False
        
        try:
            with open(self.rainbow_table_path, 'r') as f:
                self.rainbow_table = json.load(f)
            print(f"[*] Loaded rainbow table with {len(self.rainbow_table)} entries")
            return True
        except Exception as e:
            print(f"[-] Failed to load rainbow table: {e}")
            return False
    
    def generate_rainbow_table(self) -> None:
        """Generate rainbow table from wordlist."""
        if not self.wordlist_path or not os.path.exists(self.wordlist_path):
            print("[-] Wordlist not found for rainbow table generation")
            return
        
        print(f"[*] Generating rainbow table for {self.hash_type}...")
        rainbow_table = {}
        
        try:
            with open(self.wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                words = f.read().splitlines()
            
            if tqdm:
                words = tqdm(words, desc="Generating rainbow table")
            
            for word in words:
                word = word.strip()
                if word:
                    hashed = self.hash_password(word)
                    rainbow_table[hashed] = word
            
            # Save rainbow table
            if self.rainbow_table_path:
                with open(self.rainbow_table_path, 'w') as f:
                    json.dump(rainbow_table, f, indent=2)
                print(f"[+] Rainbow table saved to {self.rainbow_table_path}")
            
            self.rainbow_table = rainbow_table
            print(f"[+] Generated rainbow table with {len(rainbow_table)} entries")
            
        except Exception as e:
            print(f"[-] Error generating rainbow table: {e}")
    
    def check_password(self, password: str) -> bool:
        """Check if a password matches the target hash."""
        return self.hash_password(password) == self.hash_value
    
    def crack_password(self) -> Optional[str]:
        """Main password cracking function with multithreading."""
        self.start_time = time.time()
        
        # Try rainbow table first
        if self.rainbow_table and self.hash_value in self.rainbow_table:
            self.cracked_password = self.rainbow_table[self.hash_value]
            self.end_time = time.time()
            print(f"[+] Password found in rainbow table: {self.cracked_password}")
            return self.cracked_password
        
        # Load wordlist
        try:
            with open(self.wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                words = [line.strip() for line in f if line.strip()]
        except Exception as e:
            print(f"[-] Error reading wordlist: {e}")
            return None
        
        print(f"[*] Loaded {len(words)} words from wordlist")
        print(f"[*] Starting password cracking with {self.max_workers} threads...")
        
        # Create progress bar
        if tqdm:
            pbar = tqdm(total=len(words), desc="Cracking password")
        else:
            pbar = None
        
        # Multithreaded password checking
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_password = {
                executor.submit(self.check_password, word): word 
                for word in words
            }
            
            # Process completed tasks
            for future in as_completed(future_to_password):
                password = future_to_password[future]
                try:
                    if future.result():
                        self.cracked_password = password
                        self.end_time = time.time()
                        if pbar:
                            pbar.close()
                        print(f"[+] Password found: {password}")
                        return password
                except Exception as e:
                    print(f"[-] Error checking password {password}: {e}")
                
                if pbar:
                    pbar.update(1)
        
        if pbar:
            pbar.close()
        
        self.end_time = time.time()
        print("[-] Password not found in wordlist")
        return None
    
    def generate_report(self, output_file: str = None) -> Dict:
        """Generate JSON report of the cracking session."""
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"password_crack_report_{timestamp}.json"
        
        report = {
            "session_info": {
                "timestamp": datetime.now().isoformat(),
                "hash_value": self.hash_value,
                "hash_type": self.hash_type,
                "wordlist_path": self.wordlist_path,
                "max_workers": self.max_workers,
                "rainbow_table_used": bool(self.rainbow_table)
            },
            "results": {
                "password_found": self.cracked_password is not None,
                "cracked_password": self.cracked_password,
                "time_taken_seconds": self.end_time - self.start_time if self.end_time and self.start_time else None,
                "hash_type": self.hash_type
            }
        }
        
        try:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"[+] Report saved to {output_file}")
        except Exception as e:
            print(f"[-] Error saving report: {e}")
        
        return report

def main():
    parser = argparse.ArgumentParser(
        description="Enhanced Password Cracker with multi-hash support and multithreading",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -H 5f4dcc3b5aa765d61d8327deb882cf99 -t md5 -w wordlist.txt
  %(prog)s -H 5f4dcc3b5aa765d61d8327deb882cf99 -t md5 -w wordlist.txt --generate-rainbow
  %(prog)s -H 5f4dcc3b5aa765d61d8327deb882cf99 -t md5 -w wordlist.txt --rainbow-table rainbow.json
        """
    )
    
    parser.add_argument('-H', '--hash', required=True, help='Hash value to crack')
    parser.add_argument('-t', '--hash-type', required=True, 
                       choices=list(HASH_ALGORITHMS.keys()), 
                       help='Hash algorithm type')
    parser.add_argument('-w', '--wordlist', required=True, help='Path to wordlist file')
    parser.add_argument('-j', '--threads', type=int, default=4, 
                       help='Number of threads (default: 4)')
    parser.add_argument('--generate-rainbow', action='store_true',
                       help='Generate rainbow table from wordlist')
    parser.add_argument('--rainbow-table', help='Path to rainbow table file')
    parser.add_argument('-o', '--output', help='Output JSON report file')
    parser.add_argument('--no-progress', action='store_true',
                       help='Disable progress bar')
    
    args = parser.parse_args()
    
    # Validate inputs
    if not os.path.exists(args.wordlist):
        print(f"[-] Wordlist file not found: {args.wordlist}")
        return 1
    
    if args.rainbow_table and not os.path.exists(args.rainbow_table):
        print(f"[-] Rainbow table file not found: {args.rainbow_table}")
        return 1
    
    # Create password cracker instance
    try:
        cracker = PasswordCracker(
            hash_value=args.hash,
            hash_type=args.hash_type,
            wordlist_path=args.wordlist,
            max_workers=args.threads,
            rainbow_table_path=args.rainbow_table
        )
    except ValueError as e:
        print(f"[-] {e}")
        return 1
    
    # Handle rainbow table generation
    if args.generate_rainbow:
        rainbow_path = args.rainbow_table or f"rainbow_{args.hash_type}.json"
        cracker.rainbow_table_path = rainbow_path
        cracker.generate_rainbow_table()
        return 0
    
    # Load rainbow table if specified
    if args.rainbow_table:
        cracker.load_rainbow_table()
    
    # Disable progress bar if requested
    if args.no_progress:
        global tqdm
        tqdm = None
    
    # Start cracking
    print(f"[*] Cracking {args.hash_type} hash: {args.hash}")
    print(f"[*] Using wordlist: {args.wordlist}")
    print(f"[*] Threads: {args.threads}")
    
    result = cracker.crack_password()
    
    # Generate report
    report = cracker.generate_report(args.output)
    
    # Print summary
    if result:
        time_taken = report["results"]["time_taken_seconds"]
        print(f"\n[+] SUCCESS: Password cracked in {time_taken:.2f} seconds")
        print(f"[+] Password: {result}")
    else:
        print(f"\n[-] FAILED: Password not found in wordlist")
    
    return 0 if result else 1

if __name__ == '__main__':
    exit(main())
    
