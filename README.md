# Navicat → Sequel Ace Migration Tool

A Docker-based tool to decrypt passwords from Navicat connection exports (.ncx files) and migrate them to Sequel Ace.

## Features

- **Runs in Docker** - No need to install dependencies on host machine
- **Batch import support** - Import connections in bulk using plist format
- **Dual output formats** - Choose between plist (auto) and text (manual) formats
- **Simple setup** - Ready to use in a few commands
- **Secure** - Sensitive files automatically excluded from Git
- **Tested** - Verified with large numbers of connections

## Prerequisites

- macOS
- Docker Desktop for Mac or OrbStack
- [Sequel Ace](https://sequel-ace.com/) (installed)

## Quick Start

### Basic Workflow

1. Clone the repository
2. Place your NCX file in the `input/` folder
3. Build the Docker image
4. Generate both plist and text formats (recommended)
5. Import into Sequel Ace + configure passwords

```bash
# 1. Clone repository
git clone https://github.com/YOUR_USERNAME/navicat-to-sequel-ace-migration.git
cd navicat-to-sequel-ace-migration

# 2. Place NCX file
cp ~/Downloads/connections.ncx input/

# 3. Build Docker image
docker build -t navicat-extractor .

# 4. Generate both formats (recommended)
# plist format (for bulk import)
docker run --rm -v "$(pwd)":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist

# text format (for password reference)
docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt

# 5. Import into Sequel Ace
# File → Import → Favorites → select output/favorites.plist
# Set passwords for each connection using output/passwords.txt
```

**Done!** See the "Migration to Sequel Ace" section for detailed instructions.

## Usage Examples

### Export as plist format (auto import)

Place NCX file in `input/` folder and convert to plist:

```bash
# 1. Copy NCX file to input folder
cp /path/to/connections.ncx input/

# 2. Export as plist format
docker run --rm -v "$(pwd)":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist

# 3. Import into Sequel Ace
# File → Import → Favorites → select output/favorites.plist
```

### Export as text format (manual input)

Extract passwords to a text file:

```bash
# 1. Copy NCX file to input folder
cp /path/to/connections.ncx input/

# 2. Extract passwords (output to output folder)
docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt

# 3. Manually enter into Sequel Ace using output/passwords.txt
```

### Different filename

```bash
# For a file named my-connections.ncx
cp /path/to/my-connections.ncx input/

# plist format
docker run --rm -v "$(pwd)":/data navicat-extractor --plist /data/input/my-connections.ncx /data/output/my-favorites.plist

# text format
docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/my-connections.ncx > output/my-passwords.txt
```

### Verify output without saving

```bash
docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/connections.ncx
```

## Command Explanation

### plist format

```bash
docker run --rm -v "$(pwd)":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist
```

- `docker run` - Run Docker container
- `--rm` - Automatically remove container after execution
- `-v "$(pwd)":/data` - Mount current directory to `/data`
- `navicat-extractor` - Image name to use
- `--plist` - Option to output in plist format
- `/data/input/connections.ncx` - NCX file path in container
- `/data/output/favorites.plist` - Output plist file path

### text format

```bash
docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt
```

- `docker run` - Run Docker container
- `--rm` - Automatically remove container after execution
- `-v "$(pwd)":/data` - Mount current directory to `/data`
- `navicat-extractor` - Image name to use
- `/data/input/connections.ncx` - NCX file path in container
- `> output/passwords.txt` - Redirect standard output to file

## Output Information

`passwords.txt` contains the following information:

```
----------------connection-name-----------------
Connection Type  = MYSQL
Host             = localhost
Port             = 3306
UserName         = dbuser
Password         = decrypted_password_here
SSH Host         = ssh.example.com
SSH Port         = 22
SSH UserName     = sshuser
SSH Password     = ssh_password_here

----------------another-connection-----------------
...
```

## Migration to Sequel Ace

### Important Note About Passwords

**Due to Sequel Ace's security specifications, passwords are NOT automatically saved to the keychain when using the Import function.**

This is by design due to Sequel Ace's security sandbox mechanism ([see official documentation](https://sequel-ace.com/get-started/migrating-from-sequel-pro.html)). To save passwords to the keychain, use one of the following methods:

---

### Method 1: plist Import + Keychain Save (Recommended)

Import connection information in bulk and set passwords afterward. Best for many connections.

#### Steps

```bash
# 1. Generate plist file
docker run --rm -v "$(pwd)":/data navicat-extractor --plist /data/input/connections.ncx /data/output/favorites.plist

# 2. Also generate text format (for password reference)
docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt
```

**Import and configuration in Sequel Ace:**

1. **Import connection information**
   - Open Sequel Ace
   - Menu: `File` → `Import` → `Favorites...`
   - Select `output/favorites.plist`

2. **Save passwords to keychain**
   - Open `output/passwords.txt` to view passwords
   - Double-click each connection in Sequel Ace
   - Enter password in the password field
   - Check "Save password in keychain" when connecting
   - Authorization dialog appears on first connection (required for each connection)

3. **Reconfigure SSH keys** (for SSH connections)
   - Select private key file again in SSH Key tab (PEM format files in `~/.ssh/`)

**Benefits:**
- Connection information (host, port, username, etc.) imported in bulk
- Only need to set passwords afterward
- Passwords safely stored in keychain

---

### Method 2: Manual Text Input (Reliable & Secure)

Manually enter everything. Guarantees passwords are saved to keychain.

```bash
# Export as text format
docker run --rm -v "$(pwd)":/data navicat-extractor /data/input/connections.ncx > output/passwords.txt
```

**Configuration in Sequel Ace:**

1. Open `output/passwords.txt`
2. Open Sequel Ace
3. Create new connection (`⌘N` or `File` → `New Connection`)
4. Enter connection information referencing the password list:
   - **Name**: Connection name
   - **Host**: Hostname or IP address
   - **Username**: Username
   - **Password**: Password (decrypted)
   - **Port**: Port number (default: 3306)
5. For SSH connections:
   - **SSH Host**: SSH server host
   - **SSH User**: SSH username
   - **SSH Key**: Select private key file (PEM format)
6. Test connection with "Test Connection"
7. Save with "Add to Favorites" (automatically saved to keychain)

**Benefits:**
- Passwords reliably saved to keychain
- Verify each item during manual entry

**Drawbacks:**
- Time-consuming with many connections

## Troubleshooting

### Docker not running

```bash
# Start Docker Desktop
open -a Docker

# Start OrbStack
open -a OrbStack
```

### File not found error

```bash
# Check if NCX file exists in input folder
ls input/connections.ncx

# Copy if not present
cp /path/to/connections.ncx input/
```

### Rebuild image

```bash
# Rebuild without cache
docker build --no-cache -t navicat-extractor .
```

### SSH key in PPK format

Sequel Ace does not support PuTTY's PPK format. Convert to PEM format:

```bash
# Install putty-tools
brew install putty

# Convert PPK to PEM
puttygen key.ppk -O private-openssh -o key.pem

# Set permissions
chmod 600 key.pem
```

### SSH key permission error

```bash
# Fix SSH key permissions
chmod 600 /path/to/your/key.pem
```

## Security Considerations

**Important Notes**

1. **Password file handling**
   - `output/passwords.txt` contains **plaintext passwords**
   - Handle this file with care
   - Delete after migration is complete:
     ```bash
     rm output/passwords.txt
     ```

2. **NCX file handling**
   - `input/connections.ncx` contains encrypted passwords
   - Handle this file appropriately

3. **SSH private key handling**
   - Always set private key file permissions to 600
   - Never share private keys

4. **Git exclusion**
   - `.gitignore` automatically excludes `*.ncx` and `*-passwords.txt`
   - Sensitive files will not be accidentally committed

## Cleanup

### Delete after use

```bash
# Delete sensitive files from input/output folders
rm -rf input/* output/*

# Delete Docker image
docker rmi navicat-extractor

# Delete entire project folder (if needed)
cd ..
rm -rf navicat-to-sequel-ace-migration
```

### Check disk usage

```bash
# Check image size
docker images navicat-extractor
```

## Display Help

```bash
docker run --rm navicat-extractor --help
```

## File Structure

```
navicat-to-sequel-ace-migration/
├── README.md                    # This file
├── LICENSE                      # MIT License
├── .gitignore                   # Git exclusion settings
├── Dockerfile                   # Docker image definition
├── docker-entrypoint.sh         # Entry point script
├── convert-to-plist.py          # plist conversion script
├── input/                       # Folder for placing NCX files
│   └── .gitkeep                 # File to keep folder in Git
├── output/                      # Folder for conversion output
│   └── .gitkeep                 # File to keep folder in Git
└── navicat-decrypt/             # Decryption tool (auto-cloned in Docker)
```

## References

- [how-does-navicat-encrypt-password](https://github.com/HyperSine/how-does-navicat-encrypt-password) - Navicat decryption tool
- [Sequel Ace](https://sequel-ace.com/) - MySQL client for macOS
- [Sequel Ace GitHub](https://github.com/Sequel-Ace/Sequel-Ace)

## License

This tool is released under the MIT License.

The decryption tool used (how-does-navicat-encrypt-password) is separately licensed under GPL-3.0.

## Contributing

Improvement suggestions and bug reports are welcome.
