# API Reference

## Overview
This document provides a complete reference for all utilities, functions, and modules in the Brainwave SAT Pedagogy Pack.

---

## Validator Module

### Location
`utils/validator.py`

### Purpose
Validates data structures and cross-references across taxonomy, exemplar, template, and rubric files.

### Classes

#### `ValidationError`
Custom exception for validation errors.

**Inherits from**: `Exception`

**Usage**:
```python
raise ValidationError("Invalid data structure")
```

---

#### `DataValidator`

Main validation class for the codebase.

##### Constructor

```python
DataValidator(base_path: str)
```

**Parameters**:
- `base_path` (str): Root directory of the project

**Example**:
```python
validator = DataValidator("c:/path/to/2025_capstone")
```

##### Methods

###### `load_json(file_path: Path) -> Dict[str, Any]`

Safely loads and parses a JSON file.

**Parameters**:
- `file_path` (Path): Path to JSON file

**Returns**:
- `Dict[str, Any]`: Parsed JSON data

**Raises**:
- `ValidationError`: If file cannot be loaded or parsed

**Example**:
```python
data = validator.load_json(Path("taxonomy/brainwave_math.json"))
```

---

###### `validate_required_fields(data: Dict[str, Any], required_fields: List[str], context: str) -> List[str]`

Validates that all required fields are present in a dictionary.

**Parameters**:
- `data` (Dict[str, Any]): Dictionary to validate
- `required_fields` (List[str]): List of required field names
- `context` (str): Description for error messages

**Returns**:
- `List[str]`: List of validation error messages (empty if valid)

**Example**:
```python
errors = validator.validate_required_fields(
    skill_data, 
    ["id", "name", "difficulty"], 
    "Skill #5"
)
```

---

###### `validate_skill_structure(skill: Dict[str, Any], skill_index: int) -> List[str]`

Validates individual skill structure.

**Parameters**:
- `skill` (Dict[str, Any]): Skill dictionary to validate
- `skill_index` (int): Index of skill in list

**Returns**:
- `List[str]`: List of validation error messages

**Example**:
```python
errors = validator.validate_skill_structure(skill, 0)
```

---

###### `validate_taxonomy(taxonomy_file: str) -> Tuple[List[str], Set[str]]`

Validates taxonomy file structure and extracts skill IDs.

**Parameters**:
- `taxonomy_file` (str): Name of taxonomy file (e.g., "brainwave_math.json")

**Returns**:
- `Tuple[List[str], Set[str]]`: Tuple of (error_list, skill_ids_set)

**Example**:
```python
errors, skill_ids = validator.validate_taxonomy("brainwave_math.json")
```

---

###### `validate_exemplar_structure(exemplar: Dict[str, Any], exemplar_index: int) -> List[str]`

Validates individual exemplar structure.

**Parameters**:
- `exemplar` (Dict[str, Any]): Exemplar dictionary to validate
- `exemplar_index` (int): Index of exemplar in list

**Returns**:
- `List[str]`: List of validation error messages

**Example**:
```python
errors = validator.validate_exemplar_structure(exemplar, 0)
```

---

###### `validate_exemplars(exemplar_file: str, valid_skill_ids: Set[str]) -> List[str]`

Validates exemplar file and checks skill ID references.

**Parameters**:
- `exemplar_file` (str): Name of exemplar file (e.g., "math_exemplars.json")
- `valid_skill_ids` (Set[str]): Set of valid skill IDs from taxonomy

**Returns**:
- `List[str]`: List of validation error messages

**Example**:
```python
errors = validator.validate_exemplars("math_exemplars.json", math_skill_ids)
```

---

###### `validate_all() -> Dict[str, List[str]]`

Runs all validations and returns comprehensive report.

**Returns**:
- `Dict[str, List[str]]`: Dictionary mapping file names to lists of errors

**Example**:
```python
results = validator.validate_all()
for file_name, errors in results.items():
    if errors:
        print(f"{file_name}: {len(errors)} errors")
```

---

###### `print_validation_report() -> bool`

Runs validation and prints formatted report.

**Returns**:
- `bool`: True if all validations passed, False otherwise

**Example**:
```python
success = validator.print_validation_report()
if not success:
    sys.exit(1)
```

---

### Command Line Usage

```bash
# Run from project root
python utils/validator.py

# Or specify a custom path
python utils/validator.py /path/to/project
```

**Exit Codes**:
- `0`: All validations passed
- `1`: Validation failures detected

---

## Constants Module

### Location
`utils/constants.py`

### Purpose
Centralizes all constant values, field names, and configuration to ensure consistency.

### Constants

#### Version Information

```python
VERSION = "1.0.0"
TAXONOMY_VERSION = "Brainwave SAT v1.0 (Digital-aligned)"
```

#### Difficulty Levels

```python
class DifficultyLevel(Enum):
    EASY = 1
    MEDIUM = 2
    HARD = 3

DIFFICULTY_LEGEND = {1: "Easy", 2: "Medium", 3: "Hard"}
MIN_DIFFICULTY = 1
MAX_DIFFICULTY = 3
```

#### Domains

```python
MATH_DOMAINS = [
    "Algebra",
    "Advanced Math",
    "Problem Solving & Data",
    "Geometry & Trig"
]

RW_DOMAINS = [
    "Information & Ideas",
    "Craft & Structure",
    "Expression of Ideas",
    "Standard English Conventions"
]
```

#### Skill ID Prefixes

```python
MATH_SKILL_PREFIX = "M"
RW_SKILL_PREFIX = "R"
MATH_EXEMPLAR_PREFIX = "MX"
RW_EXEMPLAR_PREFIX = "RX"
```

#### Tags

```python
MATH_TAGS = [
    "calculator-ok", "no-calculator-ok", "data-table",
    "graph", "statistics", "probability", "geometry",
    "units", "context", "restrictions", "latex-ok"
]

RW_TAGS = [
    "data-table", "graph", "evidence", "structure",
    "rhetoric", "tone", "style", "revision", "purpose",
    "organization", "grammar", "punctuation", "vocab",
    "synthesis", "cohesion", "passage-general"
]
```

#### Field Names

```python
# Taxonomy Fields
TAXONOMY_FIELDS = {
    "ROOT": "taxonomy",
    "VERSION": "version",
    "SECTIONS": "sections",
    # ... more fields
}

# Skill Fields
SKILL_FIELDS = {
    "ID": "id",
    "NAME": "name",
    "DESC": "desc",
    # ... more fields
}

# Exemplar Fields
EXEMPLAR_FIELDS = {
    "ROOT": "exemplars",
    "ID": "id",
    "SKILL": "skill",
    # ... more fields
}
```

#### Rubric Scoring

```python
MIN_RUBRIC_SCORE = 1
MAX_RUBRIC_SCORE = 4
RUBRIC_DIMENSION_WEIGHT = 0.25
RUBRIC_DIMENSIONS = ["clarity", "correctness", "pedagogy", "format"]
```

#### File Paths

```python
PATHS = {
    "TAXONOMY": "taxonomy",
    "EXEMPLARS": "exemplars",
    "TEMPLATES": "templates",
    "RUBRIC": "rubric",
    "SCHEMAS": "schemas",
    "USAGE": "usage",
    "SUMMARIES": "summaries",
    "UTILS": "utils"
}

FILE_NAMES = {
    "MATH_TAXONOMY": "brainwave_math.json",
    "RW_TAXONOMY": "brainwave_rw.json",
    "MATH_EXEMPLARS": "math_exemplars.json",
    "RW_EXEMPLARS": "rw_exemplars.json",
    # ... more files
}
```

#### Help Policy

```python
HELP_POLICY = {
    "NO_HELP_CORRECT": "brief_congratulations",
    "NO_HELP_INCORRECT": "full_explanation",
    "HELP_FIRST_REQUEST": "hint_only",
    "HELP_SECOND_REQUEST": "full_explanation"
}
```

#### Error Messages

```python
ERROR_MESSAGES = {
    "FILE_NOT_FOUND": "File not found: {file_path}",
    "INVALID_JSON": "Invalid JSON in file: {file_path}",
    "MISSING_FIELD": "Missing required field '{field}' in {context}",
    # ... more messages
}
```

#### Validation Rules

```python
VALIDATION_RULES = {
    "SKILL_ID_PATTERN": r"^[MR]\d+$",
    "EXEMPLAR_ID_PATTERN": r"^[MR]X\d+$",
    "MAX_SKILL_NAME_LENGTH": 100,
    "MAX_SKILL_DESC_LENGTH": 200,
    "MIN_TAGS": 1,
    "MAX_TAGS": 10
}
```

### Utility Functions

#### `get_difficulty_label(difficulty: int) -> str`

Gets human-readable difficulty label.

**Parameters**:
- `difficulty` (int): Difficulty level (1-3)

**Returns**:
- `str`: Difficulty label string

**Example**:
```python
label = get_difficulty_label(2)  # Returns "Medium"
```

---

#### `is_valid_difficulty(difficulty: int) -> bool`

Checks if difficulty value is valid.

**Parameters**:
- `difficulty` (int): Difficulty level to validate

**Returns**:
- `bool`: True if valid, False otherwise

**Example**:
```python
if is_valid_difficulty(difficulty):
    # Process difficulty
```

---

#### `get_skill_prefix(skill_type: str) -> str`

Gets skill ID prefix for given type.

**Parameters**:
- `skill_type` (str): Either "math" or "rw"

**Returns**:
- `str`: Skill prefix string

**Raises**:
- `ValueError`: If skill_type is invalid

**Example**:
```python
prefix = get_skill_prefix("math")  # Returns "M"
```

---

#### `get_domains(skill_type: str) -> List[str]`

Gets list of domains for given skill type.

**Parameters**:
- `skill_type` (str): Either "math" or "rw"

**Returns**:
- `List[str]`: List of domain names

**Raises**:
- `ValueError`: If skill_type is invalid

**Example**:
```python
domains = get_domains("math")
# Returns ["Algebra", "Advanced Math", ...]
```

---

#### `get_valid_tags(skill_type: str) -> List[str]`

Gets list of valid tags for given skill type.

**Parameters**:
- `skill_type` (str): Either "math" or "rw"

**Returns**:
- `List[str]`: List of valid tag names

**Raises**:
- `ValueError`: If skill_type is invalid

**Example**:
```python
tags = get_valid_tags("math")
# Returns ["calculator-ok", "no-calculator-ok", ...]
```

---

## Usage Examples

### Example 1: Validate All Files

```python
from utils.validator import DataValidator

# Initialize validator
validator = DataValidator("c:/path/to/2025_capstone")

# Run all validations
results = validator.validate_all()

# Check results
for file_name, errors in results.items():
    if errors:
        print(f"❌ {file_name}:")
        for error in errors:
            print(f"   - {error}")
    else:
        print(f"✅ {file_name}: Valid")
```

### Example 2: Use Constants

```python
from utils.constants import (
    MATH_DOMAINS,
    get_difficulty_label,
    is_valid_difficulty
)

# Check if difficulty is valid
if is_valid_difficulty(2):
    print(f"Difficulty: {get_difficulty_label(2)}")

# Iterate through domains
for domain in MATH_DOMAINS:
    print(f"Domain: {domain}")
```

### Example 3: Validate Single File

```python
from utils.validator import DataValidator

validator = DataValidator("c:/path/to/2025_capstone")

# Validate taxonomy and get skill IDs
errors, skill_ids = validator.validate_taxonomy("brainwave_math.json")

if errors:
    print("Validation errors:")
    for error in errors:
        print(f"  - {error}")
else:
    print(f"Valid! Found {len(skill_ids)} skills")
```

### Example 4: Check Cross-References

```python
from utils.validator import DataValidator

validator = DataValidator("c:/path/to/2025_capstone")

# Validate taxonomy
math_errors, math_skills = validator.validate_taxonomy("brainwave_math.json")

# Validate exemplars with cross-reference check
exemplar_errors = validator.validate_exemplars(
    "math_exemplars.json", 
    math_skills
)

if exemplar_errors:
    print("Cross-reference errors found:")
    for error in exemplar_errors:
        print(f"  - {error}")
```

---

## Integration Guide

### Adding Validation to Your Workflow

1. **Pre-commit Hook**
   ```bash
   # .git/hooks/pre-commit
   python utils/validator.py
   if [ $? -ne 0 ]; then
       echo "Validation failed. Commit aborted."
       exit 1
   fi
   ```

2. **CI/CD Pipeline**
   ```yaml
   # .github/workflows/validate.yml
   - name: Validate Data
     run: python utils/validator.py
   ```

3. **Manual Testing**
   ```bash
   cd 2025_capstone
   python utils/validator.py
   ```

---

## Error Handling Best Practices

### Catching Validation Errors

```python
from utils.validator import DataValidator, ValidationError

try:
    validator = DataValidator("path/to/project")
    data = validator.load_json(Path("taxonomy/brainwave_math.json"))
except ValidationError as e:
    print(f"Validation error: {e}")
    # Handle error appropriately
```

### Custom Error Messages

```python
from utils.constants import ERROR_MESSAGES

# Use standardized error messages
error_msg = ERROR_MESSAGES["MISSING_FIELD"].format(
    field="difficulty",
    context="Skill #5"
)
print(error_msg)
```

---

## Related Documentation
- [Data Structures](DATA_STRUCTURES.md) - Complete data structure reference
- [Usage Guide](../usage/usage_guide.json) - Integration and usage examples
- [README](../ReadMe.md) - Project overview
