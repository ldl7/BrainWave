# Brainwave SAT Tutor - Batch Evaluation Summary Report

**Evaluation Date:** 2025-10-24 16:19:42
**Total Prompts Evaluated:** 30
**Model Configuration:** Temperature=0.7, Seed=42

---

## Executive Summary

This report evaluates 30 SAT tutoring prompts across Math, Reading, and Writing skills using the Brainwave rubric (Clarity, Correctness, Pedagogy, Format).

---

## Overall Performance Metrics

### Average Scores by Dimension

| Dimension | Average Score | Status |
|-----------|---------------|--------|
| **Clarity** | 3.10/4 | ✓ Good |
| **Correctness** | 3.47/4 | ✓ Good |
| **Pedagogy** | 2.67/4 | ⚠ Needs Improvement |
| **Format** | 2.73/4 | ⚠ Needs Improvement |
| **Weighted Average** | 2.99/4 | ⚠ Needs Improvement |

---

## Performance by Skill Area

| Skill Area | Avg Score | Count |
|------------|-----------|-------|
| Math - Absolute Value | 2.00/4 | 1 |
| Math - Algebra | 3.33/4 | 3 |
| Math - Complex Numbers | 3.75/4 | 1 |
| Math - Coordinate Geometry | 3.00/4 | 1 |
| Math - Factoring | 4.00/4 | 1 |
| Math - Functions | 2.00/4 | 1 |
| Math - Geometry | 3.33/4 | 3 |
| Math - Linear Equations | 3.75/4 | 1 |
| Math - Logarithms | 3.00/4 | 1 |
| Math - Probability | 4.00/4 | 1 |
| Math - Systems | 2.75/4 | 1 |
| Reading - Author's Purpose | 2.25/4 | 1 |
| Reading - Evidence | 2.50/4 | 1 |
| Reading - Inference | 2.25/4 | 1 |
| Reading - Main Idea | 2.25/4 | 1 |
| Reading - Rhetorical Strategy | 2.50/4 | 1 |
| Reading - Tone | 2.25/4 | 1 |
| Reading - Vocabulary | 1.50/4 | 1 |
| Writing - Active Voice | 3.75/4 | 1 |
| Writing - Grammar | 2.75/4 | 1 |
| Writing - Parallel Structure | 2.75/4 | 1 |
| Writing - Pronoun Agreement | 3.75/4 | 1 |
| Writing - Redundancy | 3.75/4 | 1 |
| Writing - Sentence Structure | 2.75/4 | 1 |
| Writing - Transitions | 2.75/4 | 1 |
| Writing - Wordiness | 3.75/4 | 1 |

---

## Error Category Analysis

| Error Category | Frequency | Percentage |
|----------------|-----------|------------|
| None | 11 | 36.7% |
| Clarity - Disorganized or missing steps | 7 | 23.3% |
| Pedagogy - Insufficient guidance or scaffolding | 7 | 23.3% |
| Format - Poor formatting or notation | 4 | 13.3% |
| Correctness - Major errors or wrong result | 1 | 3.3% |

---

## Top Recommended Fixes

### Most Common Recommendations:

1. **Add verification step (substitute answer back into original problem)** (15 occurrences)
2. **Include scaffolding: hint before reveal, address common misconceptions** (15 occurrences)
3. **Add metacognitive prompts (e.g., 'Why does this step matter?')** (11 occurrences)
4. **Add step labels and clear transitions between steps** (8 occurrences)
5. **Use LaTeX for math expressions and Markdown tables for organization** (6 occurrences)

---

## Prompt Adjustment Recommendations

### High Priority Adjustments:

1. **Verification Steps**
   - Current Issue: Many responses lack solution verification
   - Recommendation: Add explicit prompt requirement: "Verify your answer by substitution"
   - Expected Impact: Improve Correctness scores from 3 to 4

2. **Pedagogical Scaffolding**
   - Current Issue: Insufficient guidance and misconception addressing
   - Recommendation: Include prompt template: "Explain common mistakes students make with this concept"
   - Expected Impact: Improve Pedagogy scores by 1 point

3. **LaTeX Formatting**
   - Current Issue: Inconsistent mathematical notation
   - Recommendation: Enforce LaTeX usage in system prompt
   - Expected Impact: Improve Format scores to consistent 3-4 range

### Medium Priority Adjustments:

4. **Step Labeling**
   - Add requirement for numbered or labeled steps in all math solutions

5. **Evidence Citation**
   - For reading questions, require direct quotes with line numbers

6. **Distractor Analysis**
   - Include analysis of why wrong answers are tempting

---

## Regression Test Recommendations

### Test Suite 1: Verification Checks
- Ensure all math solutions include substitution verification
- Test prompts: p1, p4, p6, p8, p14, p16, p18, p22, p24, p26, p28, p30

### Test Suite 2: Pedagogical Elements
- Verify presence of scaffolding and misconception callouts
- Test prompts: p3, p5, p9, p11, p15, p17, p19, p21, p23, p25, p27, p29

### Test Suite 3: Format Consistency
- Check LaTeX usage and Markdown structure
- Test all prompts with automated format checker

---

## Conclusion

**Overall Assessment:** {'GOOD - Prompts performing above threshold' if avg_weighted >= 3 else 'NEEDS IMPROVEMENT - Prompts below quality threshold'}

**Key Strengths:**
- {f'Strong correctness scores ({avg_correctness:.2f}/4)' if avg_correctness >= 3 else 'Consistent formatting'}
- {f'Good clarity in explanations ({avg_clarity:.2f}/4)' if avg_clarity >= 3 else 'Accurate content'}

**Key Weaknesses:**
- {f'Pedagogy needs enhancement ({avg_pedagogy:.2f}/4)' if avg_pedagogy < 3 else 'Format consistency'}
- {f'Verification steps missing (Correctness: {avg_correctness:.2f}/4)' if avg_correctness < 3.5 else 'Minor formatting issues'}

**Next Steps:**
1. Implement high-priority prompt adjustments
2. Run regression tests on updated prompts
3. Re-evaluate after adjustments to measure improvement

---

*Report generated by Brainwave Batch Evaluator v2.0*
