# Enhanced Password Cracker

An advanced password cracking tool with multi-hash support, multithreading, rainbow tables, and comprehensive reporting.

## Features

- **Multi-Hash Support**: MD5, SHA1, SHA256, SHA512
- **Multithreading**: Parallel password checking for faster execution
- **Rainbow Tables**: Precomputed hash lookups for instant cracking
- **Progress Bar**: Real-time cracking status with tqdm
- **JSON Reporting**: Structured session data and results
- **CLI Interface**: Flexible command-line arguments
- **Error Handling**: Robust error handling and validation

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd SimplePasswordCracker-master
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Crack a password hash using a wordlist:
```bash
python passwordCraker.py -H <hash> -t <hash_type> -w <wordlist>
```

### Examples

**Crack an MD5 hash:**
```bash
python passwordCraker.py -H 5f4dcc3b5aa765d61d8327deb882cf99 -t md5 -w sample_wordlist.txt
```

**Crack with multiple threads:**
```bash
python passwordCraker.py -H 5f4dcc3b5aa765d61d8327deb882cf99 -t md5 -w sample_wordlist.txt -j 8
```

**Generate a rainbow table:**
```bash
python passwordCraker.py -H dummy -t md5 -w sample_wordlist.txt --generate-rainbow
```

**Use a rainbow table for faster cracking:**
```bash
python passwordCraker.py -H 5f4dcc3b5aa765d61d8327deb882cf99 -t md5 -w sample_wordlist.txt --rainbow-table rainbow_md5.json
```

**Save results to a specific JSON file:**
```bash
python passwordCraker.py -H 5f4dcc3b5aa765d61d8327deb882cf99 -t md5 -w sample_wordlist.txt -o my_results.json
```

### Command Line Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `-H, --hash` | Hash value to crack | Yes |
| `-t, --hash-type` | Hash algorithm (md5, sha1, sha256, sha512) | Yes |
| `-w, --wordlist` | Path to wordlist file | Yes |
| `-j, --threads` | Number of threads (default: 4) | No |
| `--generate-rainbow` | Generate rainbow table from wordlist | No |
| `--rainbow-table` | Path to rainbow table file | No |
| `-o, --output` | Output JSON report file | No |
| `--no-progress` | Disable progress bar | No |

### Hash Types Supported

- **MD5**: 32-character hexadecimal
- **SHA1**: 40-character hexadecimal  
- **SHA256**: 64-character hexadecimal
- **SHA512**: 128-character hexadecimal

## Rainbow Tables

Rainbow tables are precomputed hash tables that allow for instant password cracking. They trade storage space for speed.

### Generating Rainbow Tables

```bash
python passwordCraker.py -H dummy -t md5 -w wordlist.txt --generate-rainbow
```

This creates a JSON file with all hashes from the wordlist.

### Using Rainbow Tables

```bash
python passwordCraker.py -H <hash> -t md5 -w wordlist.txt --rainbow-table rainbow_md5.json
```

## JSON Reports

The tool automatically generates JSON reports with session information:

```json
{
  "session_info": {
    "timestamp": "2024-01-15T10:30:45.123456",
    "hash_value": "5f4dcc3b5aa765d61d8327deb882cf99",
    "hash_type": "md5",
    "wordlist_path": "wordlist.txt",
    "max_workers": 4,
    "rainbow_table_used": false
  },
  "results": {
    "password_found": true,
    "cracked_password": "password",
    "time_taken_seconds": 2.45,
    "hash_type": "md5"
  }
}
```

## Performance Tips

1. **Use rainbow tables** for repeated cracking with the same wordlist
2. **Increase thread count** for faster processing (use `-j` flag)
3. **Use optimized wordlists** with common passwords first
4. **Disable progress bar** with `--no-progress` for maximum speed

## Security Notes

- This tool is for educational and authorized testing purposes only
- Always ensure you have permission to test password security
- Rainbow tables can be large - ensure sufficient storage space
- Hash values should be obtained through legitimate means

## Troubleshooting

**"tqdm not found" warning:**
```bash
pip install tqdm
```

**Wordlist not found:**
Ensure the wordlist file path is correct and the file exists.

**Invalid hash type:**
Use one of the supported hash types: md5, sha1, sha256, sha512.

**Memory issues with large wordlists:**
- Use smaller wordlists
- Reduce thread count
- Consider using rainbow tables

## Original Author

Based on original work by Nik Alleyne
- Blog: www.securitynik.com
- Original posts:
  - https://www.securitynik.com/2019/03/understanding-password-cracking-basics.html
  - https://www.securitynik.com/2019/03/understanding-password-cracking-basics_2.html

