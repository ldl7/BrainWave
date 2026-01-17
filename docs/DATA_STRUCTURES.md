# Data Structures Documentation

## Overview
This document provides comprehensive documentation of all data structures used in the Brainwave SAT Pedagogy Pack.

## Table of Contents
- [Taxonomy Structure](#taxonomy-structure)
- [Skill Structure](#skill-structure)
- [Exemplar Structure](#exemplar-structure)
- [Template Structure](#template-structure)
- [Rubric Structure](#rubric-structure)
- [Field Naming Conventions](#field-naming-conventions)
- [Validation Rules](#validation-rules)

---

## Taxonomy Structure

### File Location
- `taxonomy/brainwave_math.json`
- `taxonomy/brainwave_rw.json`

### Schema
```json
{
  "taxonomy": {
    "version": "string",
    "sections": [
      {
        "name": "string",
        "domains": ["string"],
        "difficulty_scale": {
          "min": 1,
          "max": 3,
          "legend": {
            "1": "Easy",
            "2": "Medium",
            "3": "Hard"
          }
        },
        "skills": [/* Skill objects */],
        "cross_tags": ["string"]
      }
    ]
  }
}
```

### Field Descriptions

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `taxonomy` | object | Yes | Root container for taxonomy data |
| `version` | string | Yes | Version identifier (e.g., "Brainwave SAT v1.0") |
| `sections` | array | Yes | Array of section objects |
| `sections[].name` | string | Yes | Section name (e.g., "Brainwave Math") |
| `sections[].domains` | array | Yes | List of domain names |
| `sections[].difficulty_scale` | object | Yes | Difficulty scale definition |
| `sections[].skills` | array | Yes | Array of skill objects |
| `sections[].cross_tags` | array | Yes | List of all valid tags for this section |

### Example
```json
{
  "taxonomy": {
    "version": "Brainwave SAT v1.0 (Digital-aligned)",
    "sections": [
      {
        "name": "Brainwave Math",
        "domains": ["Algebra", "Advanced Math", "Problem Solving & Data", "Geometry & Trig"],
        "difficulty_scale": {
          "min": 1,
          "max": 3,
          "legend": {
            "1": "Easy",
            "2": "Medium",
            "3": "Hard"
          }
        },
        "skills": [/* ... */],
        "cross_tags": ["calculator-ok", "no-calculator-ok", "data-table"]
      }
    ]
  }
}
```

---

## Skill Structure

### Schema
```json
{
  "id": "string",
  "name": "string",
  "desc": "string",
  "domain": "string",
  "difficulty": 1-3,
  "tags": ["string"]
}
```

### Field Descriptions

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `id` | string | Yes | Unique skill identifier | Must match pattern `^[MR]\d+$` (e.g., M1, R5) |
| `name` | string | Yes | Skill name | Max 100 characters |
| `desc` | string | Yes | One-line skill description | Max 200 characters |
| `domain` | string | Yes | Domain this skill belongs to | Must be in valid domains list |
| `difficulty` | integer | Yes | Difficulty level | Must be 1, 2, or 3 |
| `tags` | array | Yes | List of applicable tags | Min 1, max 10 tags; must be valid tags |

### Example
```json
{
  "id": "M1",
  "name": "Linear Equations in One Variable",
  "desc": "Solve single-variable linear equations and interpret solutions in context",
  "domain": "Algebra",
  "difficulty": 1,
  "tags": ["calculator-ok", "no-calculator-ok", "context"]
}
```

---

## Exemplar Structure

### File Location
- `exemplars/math_exemplars.json`
- `exemplars/rw_exemplars.json`

### Schema
```json
{
  "exemplars": [
    {
      "id": "string",
      "skill": "string",
      "difficulty": 1-3,
      "qa_bank_item": {/* QA Item object */},
      "explanation_markdown": "string",
      "rubric_mapping": {/* Rubric mapping object */}
    }
  ]
}
```

### Field Descriptions

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `id` | string | Yes | Unique exemplar identifier | Must match pattern `^[MR]X\d+$` (e.g., MX1, RX3) |
| `skill` | string | Yes | Reference to skill ID | Must exist in corresponding taxonomy |
| `difficulty` | integer | Yes | Difficulty level | Must be 1, 2, or 3 |
| `qa_bank_item` | object | Yes | Question/answer item | See QA Item structure below |
| `explanation_markdown` | string | Yes | Step-by-step explanation | LaTeX for Math, Markdown for R/W |
| `rubric_mapping` | object | Yes | Rubric scores and rationales | See Rubric Mapping structure below |

### QA Bank Item Structure

```json
{
  "id": "string",
  "question": "string",
  "choices": ["string"] | null,
  "passage": "string" | null,
  "graphic_markdown": "string" | null,
  "solution": "string" | "number" | ["string"],
  "user_answer": "string" | "number" | null,
  "calculator": boolean
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | QA item identifier (can be placeholder) |
| `question` | string | Yes | Question text (LaTeX allowed for Math) |
| `choices` | array or null | No | Multiple choice options |
| `passage` | string or null | No | Reading passage (for R/W) |
| `graphic_markdown` | string or null | No | Table, chart, or graph in Markdown |
| `solution` | string, number, or array | Yes | Correct answer |
| `user_answer` | string, number, or null | No | Student's answer (if applicable) |
| `calculator` | boolean | No | Whether calculator is allowed |

### Rubric Mapping Structure

```json
{
  "clarity": {
    "score": 1-4,
    "why": "string"
  },
  "correctness": {
    "score": 1-4,
    "why": "string"
  },
  "pedagogy": {
    "score": 1-4,
    "why": "string"
  },
  "format": {
    "score": 1-4,
    "why": "string"
  }
}
```

| Dimension | Description | Score Range |
|-----------|-------------|-------------|
| `clarity` | Organization, step labels, transitions | 1-4 |
| `correctness` | Accuracy, verification, evidence | 1-4 |
| `pedagogy` | Scaffolding, misconception coaching | 1-4 |
| `format` | LaTeX/Markdown usage, visual hierarchy | 1-4 |

---

## Template Structure

### File Location
- `templates/math_template.json`
- `templates/rw_template.json`

### Schema
```json
{
  "template_name": "string",
  "purpose": "string",
  "params_schema": {/* Parameter definitions */},
  "response_format": {/* Response structure */},
  "guardrails": ["string"],
  "validation_examples": [/* Example objects */]
}
```

### Field Descriptions

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `template_name` | string | Yes | Unique template identifier |
| `purpose` | string | Yes | Description of template purpose |
| `params_schema` | object | Yes | Input parameter definitions |
| `response_format` | object | Yes | Expected response structure |
| `guardrails` | array | Yes | List of constraints and rules |
| `validation_examples` | array | Yes | Example inputs and outputs |

---

## Rubric Structure

### File Location
- `rubric/brainwave_rubric.json`

### Schema
```json
{
  "rubric": {
    "version": "string",
    "dimensions": [
      {
        "name": "string",
        "weight": 0.25,
        "scale": {
          "min": 1,
          "max": 4
        },
        "criteria": {/* Scoring criteria */}
      }
    ]
  }
}
```

---

## Field Naming Conventions

### Consistency Rules

1. **Use snake_case for all field names**
   - ✅ `qa_bank_item`
   - ❌ `qaBankItem`
   - ❌ `QABankItem`

2. **Use consistent terminology**
   - Always use `id` (not `ID`, `Id`, or `identifier`)
   - Always use `desc` (not `description` or `descr`)
   - Always use `difficulty` (not `level` or `difficulty_level`)

3. **Boolean fields should be descriptive**
   - ✅ `calculator` (implies "calculator allowed")
   - ✅ `help_requested`
   - ❌ `is_calculator` (redundant)

4. **Array fields should be plural**
   - ✅ `skills`, `tags`, `choices`
   - ❌ `skill`, `tag`, `choice`

5. **Nested objects should be descriptive**
   - ✅ `qa_bank_item` (clearly indicates it's a QA item)
   - ✅ `rubric_mapping` (clearly indicates rubric scores)

---

## Validation Rules

### Skill IDs
- **Pattern**: `^[MR]\d+$`
- **Examples**: `M1`, `M25`, `R1`, `R25`
- **Math skills**: Start with `M`
- **R/W skills**: Start with `R`

### Exemplar IDs
- **Pattern**: `^[MR]X\d+$`
- **Examples**: `MX1`, `MX3`, `RX1`, `RX2`
- **Math exemplars**: Start with `MX`
- **R/W exemplars**: Start with `RX`

### Difficulty Levels
- **Valid values**: 1, 2, 3
- **Labels**: Easy (1), Medium (2), Hard (3)
- **Type**: Integer (not string)

### Tags
- Must be from the valid tags list for the skill type
- Minimum 1 tag per skill
- Maximum 10 tags per skill

### Rubric Scores
- **Valid values**: 1, 2, 3, 4
- **Type**: Integer
- **All dimensions required**: clarity, correctness, pedagogy, format
- **Equal weights**: 0.25 each

---

## Cross-Reference Validation

### Exemplar → Skill References
- Every exemplar's `skill` field must reference a valid skill `id` from the corresponding taxonomy
- Math exemplars must reference Math skills (M-prefix)
- R/W exemplars must reference R/W skills (R-prefix)

### Tag Validation
- All tags in a skill must exist in the `cross_tags` list of the taxonomy section
- Tags should be consistent across related skills

### Domain Validation
- Every skill's `domain` must be one of the valid domains listed in the taxonomy section

---

## Error Handling

### Common Validation Errors

1. **Missing Required Field**
   ```
   Error: Missing required field 'difficulty' in Skill #5
   ```

2. **Invalid Type**
   ```
   Error: Field 'difficulty' must be an integer, got string
   ```

3. **Invalid Reference**
   ```
   Error: Exemplar #2 references non-existent skill ID 'M99'
   ```

4. **Duplicate ID**
   ```
   Error: Duplicate skill ID 'M5' found in taxonomy
   ```

5. **Invalid Value Range**
   ```
   Error: Difficulty must be between 1 and 3, got 5
   ```

---

## Best Practices

### When Adding New Skills
1. Assign a unique ID following the pattern
2. Ensure difficulty is appropriate (1-3)
3. Use only valid tags from the cross_tags list
4. Keep descriptions concise (under 200 characters)
5. Assign to a valid domain

### When Creating Exemplars
1. Reference an existing skill ID
2. Match the difficulty level to the skill
3. Include all required rubric dimensions
4. Provide clear, step-by-step explanations
5. Use LaTeX for Math, Markdown for R/W

### When Modifying Data Structures
1. Update this documentation
2. Run validation tests
3. Check all cross-references
4. Update constants.py if field names change
5. Update validator.py if validation rules change

---

## Related Files
- `utils/constants.py` - Centralized constants and field names
- `utils/validator.py` - Validation logic and rules
- `schemas/learning_components_schema.json` - JSON Schema definitions
