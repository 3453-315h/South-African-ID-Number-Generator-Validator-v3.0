# South African ID Number Generator & Validator v3.0

A comprehensive command-line tool for generating and validating South African ID numbers with advanced features including statistical controls, batch processing, and multiple export formats.

## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
  - [Generate Command](#generate-command)
  - [Validate Command](#validate-command)
- [ID Number Format](#id-number-format)
- [Examples](#examples)
- [Export Formats](#export-formats)
- [API Usage](#api-usage)
- [License](#license)

## Features

### Generation
- ✅ **Random ID Generation** with proper Luhn checksum validation
- ✅ **Gender Control** (male/female/random) with weighted distribution
- ✅ **Citizenship Options** (SA Citizen/Permanent Resident/Refugee)
- ✅ **Age Constraints** (min-age and max-age filters)
- ✅ **Reproducible Generation** using random seeds
- ✅ **Batch Generation** with progress tracking for large datasets
- ✅ **Statistical Tracking** with distribution analysis

### Validation
- ✅ **Luhn Checksum Verification** (algorithmic validation)
- ✅ **Format Validation** (structure and component checks)
- ✅ **Birth Date Validation** (century correction and range checks)
- ✅ **Batch Validation** from files or command line
- ✅ **Detailed Error Reports** with component breakdown

### Export
- ✅ **JSON Export** (simple ID list or full parsed details)
- ✅ **CSV Export** with all ID components
- ✅ **Validation Reports** in JSON format

## Installation

### Requirements
- Python 3.7 or higher
- No external dependencies (uses only Python standard library)

### Setup
1. Clone or download the script:
   ```bash
   git clone <repository-url>
   cd saidg
   ```

2. Make the script executable (optional):
   ```bash
   chmod +x saidngv.py
   ```

3. Verify installation:
   ```bash
   python saidngv.py --help
   ```

## Quick Start

```bash
# Generate a single random ID
python saidngv.py generate

# Generate 10 random IDs
python saidngv.py generate --count 10

# Validate an ID number
python saidngv.py validate 9405105009087

# Generate and export to JSON
python saidngv.py generate --count 100 --output ids.json --format json
```

## Usage

### Generate Command

#### Basic Syntax
```bash
python saidngv.py generate [OPTIONS]
```

#### Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `--count, -n` | int | Number of IDs to generate | 1 |
| `--gender` | choice | Gender: `male`, `female`, `random` | random |
| `--citizenship` | int | 0=SA Citizen, 1=Permanent Resident, 2=Refugee | random |
| `--status-digit` | int | Status digit (0-9), typically 0 | random (0-1) |
| `--min-age` | int | Minimum age constraint | None |
| `--max-age` | int | Maximum age constraint | None |
| `--seed` | int | Random seed for reproducibility | None |
| `--output, -o` | file | Output file path | None (console only) |
| `--format, -f` | choice | Export format: `json`, `csv` | None |
| `--simple` | flag | Export only ID numbers (no details) | False |

### Validate Command

#### Basic Syntax
```bash
python saidngv.py validate [ID1 ID2 ...] [OPTIONS]
```

#### Options

| Option | Type | Description |
|--------|------|-------------|
| `ids` | positional | ID numbers to validate (space-separated) |
| `--input, -i` | file | Input file with IDs (one per line) |
| `--output, -o` | file | Output JSON file for validation report |

## ID Number Format

South African ID numbers follow the **YYMMDDSSSSCAZ** format (13 digits):

| Component | Positions | Description |
|-----------|-----------|-------------|
| **YY** | 1-2 | Year of birth (2 digits) |
| **MM** | 3-4 | Month of birth (01-12) |
| **DD** | 5-6 | Day of birth (01-31) |
| **SSSS** | 7-10 | Gender number (0000-4999: female, 5000-9999: male) |
| **C** | 11 | Citizenship (0=SA, 1=Permanent Resident, 2=Refugee) |
| **A** | 12 | Status digit (usually 0) |
| **Z** | 13 | Luhn checksum digit |

### Example: `9405105009087`
- **Birth Date**: 1994-05-10
- **Gender**: Female (5009 < 5000)
- **Citizenship**: South African Citizen (0)
- **Status**: 8
- **Checksum**: 7 (valid)

## Examples

### Generation Examples

#### Generate 5 Random IDs
```bash
python saidngv.py generate --count 5
```

#### Generate 100 Female IDs
```bash
python saidngv.py generate --count 100 --gender female
```

#### Generate IDs for Ages 18-65
```bash
python saidngv.py generate --count 50 --min-age 18 --max-age 65
```

#### Generate with Specific Citizenship
```bash
python saidngv.py generate --count 20 --citizenship 0  # SA Citizens only
```

#### Generate Reproducible IDs (with seed)
```bash
python saidngv.py generate --count 10 --seed 42
```

#### Generate and Export to JSON (Simple)
```bash
python saidngv.py generate --count 10000 --output ids.json --format json --simple
```
Output: `["9405105009087", "8301234567890", ...]`

#### Generate and Export to JSON (Full Details)
```bash
python saidngv.py generate --count 100 --output ids_detailed.json --format json
```
Output includes parsed components, validation status, etc.

#### Generate and Export to CSV
```bash
python saidngv.py generate --count 100 --output ids.csv --format csv
```

### Validation Examples

#### Validate Single ID
```bash
python saidngv.py validate 9405105009087
```

#### Validate Multiple IDs
```bash
python saidngv.py validate 9405105009087 8301234567890 7512315678901
```

#### Validate IDs from File
```bash
python saidngv.py validate --input ids.txt
```

Format of `ids.txt` (one ID per line):
```
9405105009087
8301234567890
7512315678901
```

#### Validate and Export Report
```bash
python saidngv.py validate --input ids.txt --output validation_report.json
```

## Export Formats

### JSON (Simple Mode)
```json
[
  "9405105009087",
  "8301234567890",
  "7512315678901"
]
```

### JSON (Full Details Mode)
```json
[
  {
    "id_number": "9405105009087",
    "birth_date": "1994-05-10",
    "gender": "female",
    "gender_number": 5009,
    "citizenship": 0,
    "citizenship_label": "South African Citizen",
    "status_digit": 8,
    "checksum": 7,
    "is_valid": true
  }
]
```

### CSV Format
```csv
ID Number,Birth Date,Gender,Gender Number,Citizenship,Status Digit,Checksum,Is Valid
9405105009087,1994-05-10,female,5009,South African Citizen,8,7,True
8301234567890,1983-01-23,male,4567,South African Citizen,9,0,True
```

### Validation Report (JSON)
```json
[
  {
    "id_number": "9405105009087",
    "is_valid": true,
    "luhn_valid": true,
    "format_valid": true,
    "errors": [],
    "components": {
      "birth_date": "1994-05-10",
      "gender": "female",
      "gender_number": 5009,
      "citizenship": 0,
      "citizenship_label": "South African Citizen",
      "status_digit": 8,
      "checksum": 7
    }
  }
]
```

## API Usage

### Using as a Python Module

```python
from saidngv import SouthAfricanIDGenerator, SouthAfricanIDValidator

# Initialize generator
generator = SouthAfricanIDGenerator(seed=42)

# Generate single ID
single_id = generator.generate()
print(single_id)  # e.g., "9405105009087"

# Generate multiple IDs
ids = generator.generate(num_ids=10, gender='female')
print(ids)  # List of 10 female IDs

# Generate with age constraints
adult_ids = generator.generate(num_ids=5, min_age=18, max_age=65)

# Parse an ID
parsed = generator.parse_id("9405105009087")
print(parsed['birth_date'])  # 1994-05-10
print(parsed['gender'])       # female

# Validate an ID
validator = SouthAfricanIDValidator()
is_valid = validator.validate("9405105009087")
print(is_valid)  # True

# Get detailed validation report
report = validator.get_validation_report("9405105009087")
print(report['is_valid'])        # True
print(report['components'])      # Dict with all components

# Export to JSON/CSV
generator.export_to_json(ids, "output.json", include_validation=True)
generator.export_to_csv(ids, "output.csv", include_validation=True)
```

### Advanced Configuration

```python
from saidngv import SouthAfricanIDGenerator, GenerationConfig, Gender, Citizenship

# Create custom configuration
config = GenerationConfig(
    gender=Gender.FEMALE,
    citizenship=Citizenship.CITIZEN,
    min_age=18,
    max_age=65,
    gender_weights={Gender.FEMALE: 0.7, Gender.MALE: 0.3},
    citizenship_weights={
        Citizenship.CITIZEN: 0.90,
        Citizenship.PERMANENT_RESIDENT: 0.08,
        Citizenship.REFUGEE: 0.02
    }
)

# Generate with custom config
generator = SouthAfricanIDGenerator()
ids = generator.generate(num_ids=100, config=config)
```

## Statistics

The generator tracks statistical distributions:

```python
generator = SouthAfricanIDGenerator()
ids = generator.generate(num_ids=1000)

stats = generator.get_statistics()
print(stats['total_generated'])          # 1000
print(stats['by_gender'])                # {'female': 485, 'male': 515}
print(stats['by_citizenship'])           # {0: 850, 1: 100, 2: 50}
print(stats['percentages']['gender'])    # {'female': 48.5, 'male': 51.5}
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open-source and available under the MIT License.

## Disclaimer

This tool is intended for testing and development purposes only. Generated ID numbers are synthetic and should not be used for actual identification or fraudulent purposes.
