import random
import json
import csv
import sys
import argparse
import re
from datetime import datetime, date, timedelta
from typing import Union, List, Optional, Dict, Tuple, Callable
from dataclasses import dataclass, field
from enum import Enum

# ============================================================================
# ENUMS AND CONFIGURATION
# ============================================================================

class Gender(Enum):
    """Gender options for ID generation."""
    FEMALE = "female"
    MALE = "male"
    RANDOM = "random"

class Citizenship(Enum):
    """Citizenship status options."""
    CITIZEN = 0
    PERMANENT_RESIDENT = 1
    REFUGEE = 2
    RANDOM = None

@dataclass
class GenerationConfig:
    """Advanced configuration for ID generation with statistical controls."""
    birth_date: Union[date, str, Tuple[Union[date, str], Union[date, str]], None] = None
    gender: Gender = Gender.RANDOM
    citizenship: Citizenship = Citizenship.RANDOM
    status_digit: Optional[int] = 0
    gender_weights: Dict[Gender, float] = field(default_factory=lambda: {Gender.FEMALE: 0.5, Gender.MALE: 0.5})
    citizenship_weights: Dict[Citizenship, float] = field(default_factory=lambda: {
        Citizenship.CITIZEN: 0.85,
        Citizenship.PERMANENT_RESIDENT: 0.10,
        Citizenship.REFUGEE: 0.05
    })
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    max_attempts: int = 10

    def __post_init__(self):
        """Normalize weights to sum to 1.0."""
        total_gender = sum(self.gender_weights.values())
        self.gender_weights = {k: v/total_gender for k, v in self.gender_weights.items()}
        total_citizenship = sum(self.citizenship_weights.values())
        self.citizenship_weights = {k: v/total_citizenship for k, v in self.citizenship_weights.items()}

# ============================================================================
# VALIDATOR CLASS
# ============================================================================

class SouthAfricanIDValidator:
    """Comprehensive validator for South African ID numbers (YYMMDDSSSSCAZ format)."""
    
    CITIZENSHIP_LABELS = {0: "South African Citizen", 1: "Permanent Resident", 2: "Refugee"}
    GENDER_RANGES = {'female': (0, 4999), 'male': (5000, 9999)}

    @staticmethod
    def validate_luhn_checksum(id_number: str) -> bool:
        """Validate ONLY the Luhn checksum digit (Algorithmic validation)."""
        if not isinstance(id_number, str) or len(id_number) != 13 or not id_number.isdigit():
            return False
        base = id_number[:12]
        provided_checksum = int(id_number[12])
        calculated_checksum = SouthAfricanIDValidator._calculate_luhn_checksum(base)
        return provided_checksum == calculated_checksum

    @staticmethod
    def _calculate_luhn_checksum(id_without_checksum: str) -> int:
        """Calculate Luhn checksum digit."""
        digits = [int(d) for d in id_without_checksum]
        for i in range(len(digits) - 1, -1, -2):
            doubled = digits[i] * 2
            digits[i] = doubled - 9 if doubled > 9 else doubled
        total_sum = sum(digits)
        return (total_sum * 9) % 10

    @staticmethod
    def validate_format(id_number: str) -> Tuple[bool, List[str]]:
        """Validate ID format and structure (Non-Luhn validation)."""
        errors = []
        if not isinstance(id_number, str):
            errors.append("ID must be a string")
            return False, errors
        if len(id_number) != 13:
            errors.append(f"ID must be exactly 13 digits (got {len(id_number)})")
        if not id_number.isdigit():
            errors.append("ID must contain only digits")
        if errors:
            return False, errors

        date_part = id_number[:6]
        birth_date = SouthAfricanIDValidator._parse_date_with_century(date_part)
        if birth_date is None:
            errors.append(f"Invalid date component: {date_part}")
        elif birth_date > date.today():
            errors.append(f"Birth date cannot be in the future: {birth_date}")
        elif birth_date < date(1900, 1, 1):
            errors.append(f"Birth date cannot be before 1900: {birth_date}")

        gender_part = int(id_number[6:10])
        if not (0 <= gender_part <= 9999):
            errors.append(f"Gender number must be 0-9999 (got {gender_part})")
        
        citizenship = int(id_number[10])
        if citizenship not in SouthAfricanIDValidator.CITIZENSHIP_LABELS:
            errors.append(f"Invalid citizenship value: {citizenship} (must be 0, 1, or 2)")
        
        status_digit = int(id_number[11])
        if not (0 <= status_digit <= 9):
            errors.append(f"Status digit must be 0-9 (got {status_digit})")
        
        return len(errors) == 0, errors

    @staticmethod
    def validate(id_number: str) -> bool:
        """Full validation: format, consistency, AND Luhn checksum."""
        format_valid, _ = SouthAfricanIDValidator.validate_format(id_number)
        return format_valid and SouthAfricanIDValidator.validate_luhn_checksum(id_number)

    @staticmethod
    def get_validation_report(id_number: str) -> Dict:
        """Get detailed validation report for an ID."""
        report = {
            'id_number': id_number,
            'is_valid': False,
            'luhn_valid': False,
            'format_valid': False,
            'errors': [],
            'components': {}
        }
        format_valid, errors = SouthAfricanIDValidator.validate_format(id_number)
        report['format_valid'] = format_valid
        report['errors'] = errors
        if format_valid:
            report['components'] = SouthAfricanIDValidator._parse_components(id_number)
            luhn_valid = SouthAfricanIDValidator.validate_luhn_checksum(id_number)
            report['luhn_valid'] = luhn_valid
            report['is_valid'] = luhn_valid
        return report

    @staticmethod
    def _parse_components(id_number: str) -> Dict:
        """Parse ID into components (assumes valid format)."""
        date_part = id_number[:6]
        gender_part = id_number[6:10]
        birth_date = SouthAfricanIDValidator._parse_date_with_century(date_part)
        gender_num = int(gender_part)
        gender = 'female' if gender_num <= 4999 else 'male'
        citizenship = int(id_number[10])
        status_digit = int(id_number[11])
        
        return {
            'birth_date': birth_date,
            'gender': gender,
            'gender_number': gender_num,
            'citizenship': citizenship,
            'citizenship_label': SouthAfricanIDValidator.CITIZENSHIP_LABELS[citizenship],
            'status_digit': status_digit,
            'checksum': int(id_number[12])
        }

    @staticmethod
    def _parse_date_with_century(date_str: str) -> Optional[date]:
        """
        Parse YYMMDD date string with century correction.
        If the parsed date is in the future, interpret as 1900s instead of 2000s.
        """
        try:
            birth_date = datetime.strptime(date_str, "%y%m%d").date()
            if birth_date > date.today():
                year, month, day = int(date_str[:2]), int(date_str[2:4]), int(date_str[4:6])
                if year < 100:  # YY format
                    if year > 30:  # Assuming 1930+ should be 1900s
                        century = 1900
                    else:
                        century = 2000
                    birth_date = date(century + year, month, day)
                else:
                    birth_date = date(1900 + year, month, day)
            return birth_date
        except ValueError:
            return None

    @staticmethod
    def batch_validate(id_numbers: List[str]) -> Dict:
        """Validate multiple IDs and return summary."""
        results = {'total': len(id_numbers), 'valid': 0, 'invalid': 0, 'details': []}
        for id_num in id_numbers:
            report = SouthAfricanIDValidator.get_validation_report(id_num)
            results['details'].append(report)
            if report['is_valid']:
                results['valid'] += 1
            else:
                results['invalid'] += 1
        results['valid_percentage'] = (results['valid'] / results['total'] * 100) if results['total'] > 0 else 0
        return results

# ============================================================================
# MAIN GENERATOR CLASS
# ============================================================================

class SouthAfricanIDGenerator:
    """Advanced generator for South African ID numbers."""
    
    GENDER_RANGES = {'female': (0, 4999), 'male': (5000, 9999)}
    CITIZENSHIP_LABELS = {0: "South African Citizen", 1: "Permanent Resident", 2: "Refugee"}

    def __init__(self, seed: Optional[int] = None):
        """Initialize generator with optional seed for reproducibility."""
        self.random = random.Random(seed)
        self.stats = self._initialize_stats()
        self.validator = SouthAfricanIDValidator()

    def _initialize_stats(self) -> Dict:
        """Initialize statistics tracking dictionary."""
        return {
            'total_generated': 0,
            'by_gender': {'female': 0, 'male': 0},
            'by_citizenship': {0: 0, 1: 0, 2: 0},
            'by_status_digit': {}
        }

    def generate(
        self,
        birth_date: Optional[Union[date, str, Tuple]] = None,
        gender: Optional[str] = None,
        citizenship: Optional[int] = None,
        status_digit: Optional[int] = None,
        min_age: Optional[int] = None,
        max_age: Optional[int] = None,
        num_ids: int = 1,
        config: Optional[GenerationConfig] = None,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> Union[str, List[str]]:
        """Generate South African ID number(s) with customizable options."""
        if config is None:
            config = self._create_config_from_params(birth_date, gender, citizenship, status_digit, min_age, max_age)
        
        if num_ids < 1:
            raise ValueError("num_ids must be at least 1")
        
        results = []
        for i in range(num_ids):
            attempts = 0
            id_number = None
            
            while attempts < config.max_attempts:
                try:
                    candidate_id = self._generate_single_id(config)
                    if self.validator.validate(candidate_id):
                        id_number = candidate_id
                        break
                except Exception as e:
                    # Log the error for debugging if needed
                    if attempts == config.max_attempts - 1:
                        print(f"Warning: Last attempt failed: {e}", file=sys.stderr)
                attempts += 1
            
            if id_number is None:
                raise RuntimeError(f"Failed to generate valid ID after {config.max_attempts} attempts")
            
            results.append(id_number)
            if progress_callback:
                progress_callback(i + 1, num_ids)
        
        return results[0] if num_ids == 1 else results

    def _create_config_from_params(
        self,
        birth_date: Optional[Union[date, str, Tuple]],
        gender: Optional[str],
        citizenship: Optional[int],
        status_digit: Optional[int],
        min_age: Optional[int],
        max_age: Optional[int]
    ) -> GenerationConfig:
        """Create config object from simple parameters."""
        config = GenerationConfig()
        if birth_date is not None:
            config.birth_date = birth_date
        if gender is not None:
            config.gender = Gender.FEMALE if gender.lower() == 'female' else Gender.MALE
        if citizenship is not None:
            config.citizenship = Citizenship(citizenship)
        if status_digit is not None:
            config.status_digit = status_digit
        if min_age is not None:
            config.min_age = min_age
        if max_age is not None:
            config.max_age = max_age
        return config

    def _generate_single_id(self, config: GenerationConfig) -> str:
        """Generate a single ID based on configuration."""
        date_component = self._generate_date_component(config)
        gender_component = self._generate_gender_component(config)
        citizenship_component = self._generate_citizenship_component(config)
        status_component = self._generate_status_component(config)
        
        id_base = f"{date_component}{gender_component:04d}{citizenship_component}{status_component}"
        checksum = self.validator._calculate_luhn_checksum(id_base)
        final_id = f"{id_base}{checksum}"
        self._update_statistics(final_id)
        return final_id

    def _generate_date_component(self, config: GenerationConfig) -> str:
        """Generate YYMMDD component with age or date constraints."""
        if config.min_age is not None or config.max_age is not None:
            return self._generate_date_from_age_constraints(config)
        return self._generate_date_from_spec(config.birth_date)

    def _generate_date_from_age_constraints(self, config: GenerationConfig) -> str:
        """Calculate date range from age constraints."""
        today = date.today()
        start_date = today - timedelta(days=config.max_age * 365.25) if config.max_age else date(1900, 1, 1)
        end_date = today - timedelta(days=config.min_age * 365.25) if config.min_age else today
        return self._safe_random_date(start_date, end_date)

    def _generate_date_from_spec(self, date_spec) -> str:
        """Handle explicit date specifications."""
        if date_spec is None or date_spec == 'random':
            return self._safe_random_date(date(1900, 1, 1), date.today())
        elif isinstance(date_spec, tuple):
            start, end = date_spec
            return self._safe_random_date(self._parse_date_input(start), self._parse_date_input(end))
        else:
            return self._parse_date_input(date_spec).strftime("%y%m%d")

    def _parse_date_input(self, date_input) -> date:
        """Parse flexible date input formats."""
        if isinstance(date_input, date):
            return date_input
        elif isinstance(date_input, str):
            for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%Y%m%d"]:
                try:
                    return datetime.strptime(date_input, fmt).date()
                except ValueError:
                    continue
            raise ValueError(f"Cannot parse date '{date_input}' - use YYYY-MM-DD, DD/MM/YYYY, or YYYYMMDD")
        else:
            raise ValueError(f"Invalid date format: {type(date_input)}")

    def _safe_random_date(self, start: date, end: date) -> str:
        """Generate random date between two dates with safety checks."""
        if start > end:
            raise ValueError(f"Invalid date range: {start} to {end}")
        days = (end - start).days
        random_days = self.random.randint(0, max(0, days))
        result_date = start + timedelta(days=random_days)
        if result_date > date.today():
            result_date = date.today()
        return result_date.strftime("%y%m%d")

    def _generate_gender_component(self, config: GenerationConfig) -> int:
        """Generate SSSS component with weighted distribution."""
        if config.gender == Gender.RANDOM:
            genders = list(config.gender_weights.keys())
            weights = list(config.gender_weights.values())
            selected_gender = self.random.choices(genders, weights=weights, k=1)[0]
        else:
            selected_gender = config.gender
        range_key = 'female' if selected_gender == Gender.FEMALE else 'male'
        return self.random.randint(*self.GENDER_RANGES[range_key])

    def _generate_citizenship_component(self, config: GenerationConfig) -> int:
        """Generate citizenship component with weighted distribution."""
        if config.citizenship == Citizenship.RANDOM:
            citizenships = list(config.citizenship_weights.keys())
            weights = list(config.citizenship_weights.values())
            values = [c.value if c != Citizenship.RANDOM else 0 for c in citizenships]
            return self.random.choices(values, weights=weights, k=1)[0]
        else:
            return config.citizenship.value

    def _generate_status_component(self, config: GenerationConfig) -> int:
        """Generate status digit (A digit)."""
        if config.status_digit is None:
            return self.random.randint(0, 1)
        else:
            if not (0 <= config.status_digit <= 9):
                raise ValueError(f"Status digit must be 0-9 (got {config.status_digit})")
            return config.status_digit

    def _update_statistics(self, id_number: str):
        """Update generation statistics."""
        self.stats['total_generated'] += 1
        gender_part = int(id_number[6:10])
        gender = 'female' if gender_part <= 4999 else 'male'
        self.stats['by_gender'][gender] += 1
        citizenship = int(id_number[10])
        self.stats['by_citizenship'][citizenship] += 1
        status_digit = int(id_number[11])
        self.stats['by_status_digit'][status_digit] = self.stats['by_status_digit'].get(status_digit, 0) + 1

    def validate_id(self, id_number: str) -> bool:
        """Validate ID (alias for validator.validate())."""
        return self.validator.validate(id_number)

    def get_statistics(self) -> Dict:
        """Get detailed generation statistics."""
        total = self.stats['total_generated']
        if total == 0:
            return self.stats
        stats_copy = self.stats.copy()
        stats_copy['percentages'] = {
            'gender': {
                'female': (self.stats['by_gender']['female'] / total) * 100,
                'male': (self.stats['by_gender']['male'] / total) * 100
            },
            'citizenship': {
                0: (self.stats['by_citizenship'][0] / total) * 100,
                1: (self.stats['by_citizenship'][1] / total) * 100,
                2: (self.stats['by_citizenship'][2] / total) * 100
            },
            'status_digit': {
                digit: (count / total) * 100
                for digit, count in sorted(self.stats['by_status_digit'].items())
            }
        }
        return stats_copy

    def reset_statistics(self):
        """Reset all generation statistics to zero."""
        self.stats = self._initialize_stats()

    def parse_id(self, id_number: str) -> Dict:
        """Parse a valid ID into its constituent components."""
        if not self.validate_id(id_number):
            raise ValueError(f"Invalid South African ID: {id_number}")
        return self.validator._parse_components(id_number)

    def export_to_json(self, ids: List[str], filename: str, include_validation: bool = False):
        """
        Export IDs to JSON file with optional validation status.
        
        Args:
            ids: List of ID strings
            filename: Output filename
            include_validation: Add validation results to each entry
        """
        data = []
        for sa_id in ids:
            try:
                parsed = self.parse_id(sa_id)
                parsed['id_number'] = sa_id  # Add the ID number to the parsed data
                if include_validation:
                    parsed['is_valid'] = True
                data.append(parsed)
            except ValueError as e:
                if include_validation:
                    data.append({'id_number': sa_id, 'is_valid': False, 'error': str(e)})
                else:
                    data.append({'id_number': sa_id, 'error': str(e)})
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        
        print(f"✓ Exported {len(ids)} IDs to {filename}")
        if include_validation:
            valid_count = sum(1 for item in data if item.get('is_valid', False))
            print(f"  Valid: {valid_count}/{len(ids)} ({valid_count/len(ids)*100:.1f}%)")

    def export_to_csv(self, ids: List[str], filename: str, include_validation: bool = False):
        """
        Export IDs to CSV file with optional validation status.
        """
        import csv
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            headers = ['ID Number', 'Birth Date', 'Gender', 'Gender Number', 
                      'Citizenship', 'Status Digit', 'Checksum']
            if include_validation:
                headers.append('Is Valid')
            
            writer.writerow(headers)
            
            for sa_id in ids:
                try:
                    parsed = self.parse_id(sa_id)
                    row = [
                        sa_id,
                        parsed['birth_date'],
                        parsed['gender'],
                        parsed['gender_number'],
                        parsed['citizenship_label'],
                        parsed['status_digit'],
                        parsed['checksum']
                    ]
                    if include_validation:
                        row.append(True)
                except ValueError:
                    row = [sa_id] + ['Invalid ID'] * 6
                    if include_validation:
                        row.append(False)
                
                writer.writerow(row)

# ============================================================================
# COMMAND-LINE INTERFACE
# ============================================================================

def create_parser():
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        description="South African ID Number Generator & Validator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Generate 5 random IDs:
  $ python %(prog)s generate --count 5
  
  Generate 10,000 IDs and export to JSON (full details):
  $ python %(prog)s generate --count 10000 --output ids.json --format json
  
  Generate 10,000 IDs and export ONLY ID numbers:
  $ python %(prog)s generate --count 10000 --output ids.json --format json --simple
  
  Generate female citizens aged 18-65:
  $ python %(prog)s generate --gender female --citizenship 0 --min-age 18 --max-age 65 --count 100
  
  Validate a single ID:
  $ python %(prog)s validate 9405105009087
  
  Validate IDs from file and export report:
  $ python %(prog)s validate --input ids.txt --output report.json
  
  Use seed for reproducible generation:
  $ python %(prog)s generate --count 10 --seed 42 --output batch.json --format json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Generate command
    generate_parser = subparsers.add_parser('generate', help='Generate South African ID numbers')
    generate_parser.add_argument('--count', '-n', type=int, default=1, help='Number of IDs to generate (default: 1)')
    generate_parser.add_argument('--gender', choices=['male', 'female', 'random'], default='random', help='Gender for generated IDs (default: random)')
    generate_parser.add_argument('--citizenship', type=int, choices=[0, 1, 2], help='Citizenship: 0=South African, 1=Permanent Resident, 2=Refugee (default: random)')
    generate_parser.add_argument('--status-digit', type=int, choices=range(0, 10), help='Status digit (A) - typically 0 (default: random 0-1)')
    generate_parser.add_argument('--min-age', type=int, help='Minimum age constraint')
    generate_parser.add_argument('--max-age', type=int, help='Maximum age constraint')
    generate_parser.add_argument('--seed', type=int, help='Random seed for reproducible generation')
    generate_parser.add_argument('--output', '-o', help='Output file for export (supports .json and .csv)')
    generate_parser.add_argument('--format', '-f', choices=['json', 'csv'], help='Output format (required if using --output)')
    generate_parser.add_argument('--simple', action='store_true', help='Export only ID numbers (no parsing/validation details)')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate South African ID numbers')
    validate_parser.add_argument('ids', nargs='*', help='ID numbers to validate (space-separated)')
    validate_parser.add_argument('--input', '-i', help='Input file containing IDs (one per line)')
    validate_parser.add_argument('--output', '-o', help='Output JSON file for validation report')
    
    return parser

def sanitize_id_line(line: str) -> Optional[str]:
    """
    Sanitize a line from input file to extract only numeric characters.
    
    Args:
        line: Raw line from input file
        
    Returns:
        Sanitized ID string containing only digits, or None if no digits found
    """
    # Remove whitespace and extract only digits
    sanitized = ''.join(filter(str.isdigit, line.strip()))
    return sanitized if sanitized else None

def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # ============================================================================
    # GENERATE COMMAND
    # ============================================================================
    if args.command == 'generate':
        if args.output and not args.format:
            print("Error: --format is required when using --output", file=sys.stderr)
            sys.exit(1)
        
        # Create generator (seed=None gives true randomness each run)
        generator = SouthAfricanIDGenerator(seed=args.seed)
        
        # Show generation parameters
        print(f"Generating {args.count} ID(s)...")
        age_str = f", min_age={args.min_age}, max_age={args.max_age}" if args.min_age or args.max_age else ""
        print(f"Parameters: gender={args.gender}, citizenship={args.citizenship}, seed={args.seed}{age_str}")
        if args.simple and args.output:
            print(f"Simple export mode: only ID numbers will be saved")
        
        # Progress callback for large batches
        def progress(current, total):
            if total > 100 and (current % 100 == 0 or current == total):
                print(f"  Progress: {current}/{total} ({current/total*100:.0f}%)")
        
        # Generate IDs
        try:
            ids = generator.generate(
                gender=args.gender,
                citizenship=args.citizenship,
                status_digit=args.status_digit,
                min_age=args.min_age,
                max_age=args.max_age,
                num_ids=args.count,
                progress_callback=progress if args.count > 100 else None
            )
        except Exception as e:
            print(f"Generation failed: {e}", file=sys.stderr)
            sys.exit(1)
        
        # Display to console (limit for large batches)
        if args.count <= 20:
            print("\nGenerated IDs:")
            for i, sa_id in enumerate(ids if isinstance(ids, list) else [ids], 1):
                print(f"  {i}. {sa_id}")
        else:
            print(f"\nFirst 10 IDs:")
            for i, sa_id in enumerate(ids[:10], 1):
                print(f"  {i}. {sa_id}")
            print(f"  ... and {args.count - 10} more")
        
        # Show statistics
        stats = generator.get_statistics()
        print(f"\nGeneration Statistics:")
        print(f"  Total: {stats['total_generated']}")
        if stats['total_generated'] > 0:
            print(f"  Gender: {stats['by_gender']['female']} female, {stats['by_gender']['male']} male")
            print(f"  Citizenship: {stats['by_citizenship']} (0=SA, 1=PR, 2=Refugee)")
        
        # Export to file
        if args.output:
            try:
                ids_list = ids if isinstance(ids, list) else [ids]
                if args.format == 'json':
                    if args.simple:
                        # Export simple array of IDs
                        with open(args.output, 'w', encoding='utf-8') as f:
                            json.dump(ids_list, f, indent=2)
                        print(f"\n✓ Exported {len(ids_list)} ID numbers to {args.output}")
                    else:
                        generator.export_to_json(ids_list, args.output, include_validation=True)
                elif args.format == 'csv':
                    generator.export_to_csv(ids_list, args.output, include_validation=True)
            except Exception as e:
                print(f"Export failed: {e}", file=sys.stderr)
                sys.exit(1)
    
    # ============================================================================
    # VALIDATE COMMAND
    # ============================================================================
    elif args.command == 'validate':
        validator = SouthAfricanIDValidator()
        ids_to_validate = []
        
        # Collect IDs from command line arguments
        if args.ids:
            ids_to_validate.extend(args.ids)
        
        # Collect and sanitize IDs from input file
        if args.input:
            try:
                with open(args.input, 'r', encoding='utf-8') as f:
                    raw_lines = f.readlines()
                    file_ids = []
                    skipped_count = 0
                    
                    for line_num, line in enumerate(raw_lines, 1):
                        sanitized = sanitize_id_line(line)
                        if sanitized:
                            file_ids.append(sanitized)
                        else:
                            skipped_count += 1
                            if len(raw_lines) <= 20:  # Only show warnings for small files
                                print(f"Warning: Skipped empty/invalid line {line_num}: {line.strip()}")
                    
                    ids_to_validate.extend(file_ids)
                    
                    if skipped_count > 0:
                        print(f"Info: Sanitized {len(raw_lines)} lines, extracted {len(file_ids)} IDs, skipped {skipped_count} empty/invalid lines")
                    
            except FileNotFoundError:
                print(f"Error: Input file '{args.input}' not found", file=sys.stderr)
                sys.exit(1)
            except Exception as e:
                print(f"Error reading input file: {e}", file=sys.stderr)
                sys.exit(1)
        
        if not ids_to_validate:
            print("Error: No IDs to validate. Provide IDs as arguments or use --input", file=sys.stderr)
            sys.exit(1)
        
        # Validate IDs
        print(f"Validating {len(ids_to_validate)} ID(s)...")
        valid_count = 0
        
        for id_num in ids_to_validate:
            is_valid = validator.validate(id_num)
            if is_valid:
                valid_count += 1
                print(f"✓ {id_num}: VALID")
            else:
                print(f"✗ {id_num}: INVALID")
        
        print(f"\nValidation Summary:")
        print(f"  Total: {len(ids_to_validate)}")
        print(f"  Valid: {valid_count} ({valid_count/len(ids_to_validate)*100:.1f}%)")
        print(f"  Invalid: {len(ids_to_validate) - valid_count}")
        
        if args.output:
            try:
                reports = [validator.get_validation_report(id_num) for id_num in ids_to_validate]
                with open(args.output, 'w') as f:
                    json.dump(reports, f, indent=2, default=str)
                print(f"\nDetailed validation report saved to {args.output}")
            except Exception as e:
                print(f"Export failed: {e}", file=sys.stderr)
                sys.exit(1)

def quick_start_examples():
    """Print quick start examples."""
    print("""
Quick Start Examples:
--------------------
Generate 5 random IDs:
  $ python saidg.py generate --count 5

Generate 10,000 IDs and export to JSON (full details):
  $ python %(prog)s generate --count 10000 --output ids.json --format json

Generate 10,000 IDs and export ONLY ID numbers:
  $ python %(prog)s generate --count 10000 --output ids.json --format json --simple

Generate female citizens aged 18-65:
  $ python %(prog)s generate --gender female --citizenship 0 --min-age 18 --max-age 65 --count 100

Validate a single ID:
  $ python %(prog)s validate 9405105009087

Validate IDs from file and export report:
  $ python %(prog)s validate --input ids.txt --output report.json

Use seed for reproducible generation:
  $ python %(prog)s generate --count 10 --seed 42 --output batch.json --format json
""")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("South African ID Generator & Validator")
        print("=" * 60)
        quick_start_examples()
        print("\nFor detailed help: python saidg.py --help")
        print("For generate help: python saidg.py generate --help")
        print("For validate help: python saidg.py validate --help")
    else:
        main()