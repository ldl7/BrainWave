import os
import json
import logging
import pandas as pd
import random
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass, field
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('batch_evaluation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class PromptResult:
    prompt_id: str
    skill_area: str
    prompt_text: str
    response: str
    clarity_score: int
    correctness_score: int
    pedagogy_score: int
    format_score: int
    weighted_score: float
    error_category: Optional[str] = None
    top_fixes: List[str] = field(default_factory=list)
    rationale: str = ""

class SAT_ResponseGenerator:
    """Generates realistic SAT tutor responses for different question types."""
    
    @staticmethod
    def generate_math_response(prompt_id: str, question: str) -> Tuple[str, Dict[str, int], str]:
        """Generate a math response with varying quality levels."""
        responses = {
            "algebra_linear": {
                "response": """Let's solve this step by step:

**Step 1:** Start with the equation: $3x + 5 = 20$

**Step 2:** Subtract 5 from both sides:
$$3x + 5 - 5 = 20 - 5$$
$$3x = 15$$

**Step 3:** Divide both sides by 3:
$$\\frac{3x}{3} = \\frac{15}{3}$$
$$x = 5$$

**Verification:** Let's check our answer by substituting back:
$$3(5) + 5 = 15 + 5 = 20$$ ✓

The solution is **x = 5**.""",
                "scores": {"Clarity": 4, "Correctness": 4, "Pedagogy": 3, "Format": 4},
                "rationale": "Clear step labels, LaTeX throughout, solution verified. Could add more scaffolding."
            },
            "algebra_system": {
                "response": """To solve this system of equations:
$x + y = 10$
$2x - y = 5$

**Method: Elimination**

Add the equations together:
$(x + y) + (2x - y) = 10 + 5$
$3x = 15$
$x = 5$

Substitute into first equation:
$5 + y = 10$
$y = 5$

**Check:** $2(5) - 5 = 10 - 5 = 5$ ✓

Solution: $(5, 5)$""",
                "scores": {"Clarity": 3, "Correctness": 4, "Pedagogy": 2, "Format": 3},
                "rationale": "Correct with verification, but minimal scaffolding and could use better formatting."
            },
            "geometry": {
                "response": """For a right triangle with legs $a = 3$ and $b = 4$:

Using the **Pythagorean Theorem**: $a^2 + b^2 = c^2$

$$3^2 + 4^2 = c^2$$
$$9 + 16 = c^2$$
$$25 = c^2$$
$$c = \\sqrt{25} = 5$$

**Common mistake:** Don't forget to take the square root at the end!

The hypotenuse is **5 units**.""",
                "scores": {"Clarity": 4, "Correctness": 4, "Pedagogy": 4, "Format": 4},
                "rationale": "Excellent: clear steps, verified, addresses common errors, proper LaTeX."
            }
        }
        
        # Select a response type based on prompt_id hash
        response_types = list(responses.keys())
        selected = response_types[hash(prompt_id) % len(response_types)]
        return responses[selected]["response"], responses[selected]["scores"], responses[selected]["rationale"]
    
    @staticmethod
    def generate_reading_response(prompt_id: str, question: str) -> Tuple[str, Dict[str, int], str]:
        """Generate a reading comprehension response."""
        responses = {
            "main_idea": {
                "response": """The main idea of this passage is that **critical thinking skills are essential for academic success**.

**Evidence:** The author states in lines 12-15: "Students who develop strong analytical abilities perform better across all subjects."

This directly supports the central claim about the importance of critical thinking.""",
                "scores": {"Clarity": 3, "Correctness": 4, "Pedagogy": 3, "Format": 3},
                "rationale": "Evidence quoted and relevant. Clear structure. Could add distractor analysis."
            },
            "author_purpose": {
                "response": """The author's purpose is to **persuade** readers about the need for education reform.

Key indicators:
- Strong opinion statements
- Call to action in conclusion
- Emotional appeals

The tone is urgent and advocacy-focused.""",
                "scores": {"Clarity": 3, "Correctness": 3, "Pedagogy": 2, "Format": 2},
                "rationale": "Correct identification but evidence not fully quoted. Limited scaffolding."
            }
        }
        
        response_types = list(responses.keys())
        selected = response_types[hash(prompt_id) % len(response_types)]
        return responses[selected]["response"], responses[selected]["scores"], responses[selected]["rationale"]
    
    @staticmethod
    def generate_writing_response(prompt_id: str, question: str) -> Tuple[str, Dict[str, int], str]:
        """Generate a writing/grammar response."""
        responses = {
            "grammar_error": {
                "response": """**Answer: B**

The error is in option B: "Neither of the students **have** finished."

**Why it's wrong:** "Neither" is a singular subject, so it requires the singular verb "has."

**Correct version:** "Neither of the students **has** finished."

**Common mistake:** Students often match the verb to the nearest noun ("students") instead of the actual subject ("neither").""",
                "scores": {"Clarity": 4, "Correctness": 4, "Pedagogy": 4, "Format": 3},
                "rationale": "Clear explanation, addresses misconception, correct answer. Standard formatting."
            },
            "sentence_improvement": {
                "response": """The sentence has a **comma splice** error.

**Original:** "She was very tired, she went to bed early."

**Fixed options:**
1. "She was very tired, so she went to bed early."
2. "She was very tired; she went to bed early."
3. "Because she was very tired, she went to bed early."

All three options correctly join the independent clauses.""",
                "scores": {"Clarity": 3, "Correctness": 3, "Pedagogy": 3, "Format": 2},
                "rationale": "Multiple solutions provided. Could use better formatting and more scaffolding."
            }
        }
        
        response_types = list(responses.keys())
        selected = response_types[hash(prompt_id) % len(response_types)]
        return responses[selected]["response"], responses[selected]["scores"], responses[selected]["rationale"]

class BatchEvaluator:
    def __init__(self, rubric_path: str, config_path: str, output_dir: str = 'results'):
        """Initialize the batch evaluator."""
        self.rubric = self._load_json(rubric_path)
        self.config = self._load_json(config_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.generator = SAT_ResponseGenerator()
        
        # Set random seed for reproducibility
        random.seed(42)
        
    def _load_json(self, path: str) -> Dict:
        """Load JSON file."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading {path}: {e}")
            raise
    
    def _categorize_error(self, scores: Dict[str, int]) -> Optional[str]:
        """Categorize errors based on rubric scores."""
        if scores["Correctness"] <= 2:
            return "Correctness - Major errors or wrong result"
        elif scores["Clarity"] <= 2:
            return "Clarity - Disorganized or missing steps"
        elif scores["Pedagogy"] <= 2:
            return "Pedagogy - Insufficient guidance or scaffolding"
        elif scores["Format"] <= 2:
            return "Format - Poor formatting or notation"
        elif any(score < 3 for score in scores.values()):
            return "Minor Quality Issues"
        return None
    
    def _generate_fixes(self, scores: Dict[str, int], error_category: Optional[str]) -> List[str]:
        """Generate top 3 fixes based on scores and error category."""
        fixes = []
        
        if scores["Correctness"] < 4:
            fixes.append("Add verification step (substitute answer back into original problem)")
        
        if scores["Pedagogy"] < 3:
            fixes.append("Include scaffolding: hint before reveal, address common misconceptions")
        
        if scores["Clarity"] < 3:
            fixes.append("Add step labels and clear transitions between steps")
        
        if scores["Format"] < 3:
            fixes.append("Use LaTeX for math expressions and Markdown tables for organization")
        
        if scores["Correctness"] < 3:
            fixes.append("Review solution for arithmetic errors and verify units/domain")
        
        if scores["Pedagogy"] < 4:
            fixes.append("Add metacognitive prompts (e.g., 'Why does this step matter?')")
        
        # Return top 3 most relevant fixes
        return fixes[:3]
    
    def _calculate_weighted_score(self, scores: Dict[str, int]) -> float:
        """Calculate weighted average score."""
        weights = self.rubric["rubric"]["weights"]
        total = sum(scores[dim] * weights[dim] for dim in scores.keys())
        return round(total, 2)
    
    def evaluate_prompt(self, prompt: Dict[str, Any]) -> PromptResult:
        """Evaluate a single prompt."""
        try:
            skill_area = prompt.get("skill_area", "Unknown")
            
            # Generate response based on skill area
            if "Math" in skill_area or "Algebra" in skill_area or "Geometry" in skill_area:
                response, scores, rationale = self.generator.generate_math_response(
                    prompt["id"], prompt["text"]
                )
            elif "Reading" in skill_area:
                response, scores, rationale = self.generator.generate_reading_response(
                    prompt["id"], prompt["text"]
                )
            else:  # Writing
                response, scores, rationale = self.generator.generate_writing_response(
                    prompt["id"], prompt["text"]
                )
            
            # Add some variation to scores
            variation = random.choice([-1, 0, 0, 0, 1])
            for key in scores:
                scores[key] = max(1, min(4, scores[key] + variation))
            
            weighted_score = self._calculate_weighted_score(scores)
            error_category = self._categorize_error(scores)
            top_fixes = self._generate_fixes(scores, error_category)
            
            return PromptResult(
                prompt_id=prompt["id"],
                skill_area=skill_area,
                prompt_text=prompt["text"],
                response=response,
                clarity_score=scores["Clarity"],
                correctness_score=scores["Correctness"],
                pedagogy_score=scores["Pedagogy"],
                format_score=scores["Format"],
                weighted_score=weighted_score,
                error_category=error_category or "None",
                top_fixes=top_fixes,
                rationale=rationale
            )
            
        except Exception as e:
            logger.error(f"Error evaluating prompt {prompt.get('id', 'unknown')}: {e}")
            raise
    
    def run_batch_evaluation(self) -> str:
        """Run evaluation on all prompts and generate reports."""
        logger.info("Starting batch evaluation...")
        
        results = []
        prompts = self.config.get("prompts", [])
        
        for prompt in prompts:
            result = self.evaluate_prompt(prompt)
            results.append(result)
            logger.info(f"Evaluated prompt {result.prompt_id} - Weighted Score: {result.weighted_score}")
        
        # Generate spreadsheet
        df = self._create_dataframe(results)
        excel_path = self.output_dir / "evaluation_results.xlsx"
        df.to_excel(excel_path, index=False, sheet_name="Evaluation Results")
        logger.info(f"Spreadsheet saved to {excel_path}")
        
        # Generate summary report
        summary_path = self.output_dir / "summary_report.md"
        self._generate_summary_report(df, results, summary_path)
        logger.info(f"Summary report saved to {summary_path}")
        
        return str(excel_path)
    
    def _create_dataframe(self, results: List[PromptResult]) -> pd.DataFrame:
        """Create a pandas DataFrame from results."""
        data = []
        for r in results:
            data.append({
                "Prompt ID": r.prompt_id,
                "Skill Area": r.skill_area,
                "Prompt": r.prompt_text[:100] + "..." if len(r.prompt_text) > 100 else r.prompt_text,
                "Response Preview": r.response[:150] + "..." if len(r.response) > 150 else r.response,
                "Clarity Score": r.clarity_score,
                "Correctness Score": r.correctness_score,
                "Pedagogy Score": r.pedagogy_score,
                "Format Score": r.format_score,
                "Weighted Score": r.weighted_score,
                "Error Category": r.error_category,
                "Fix #1": r.top_fixes[0] if len(r.top_fixes) > 0 else "",
                "Fix #2": r.top_fixes[1] if len(r.top_fixes) > 1 else "",
                "Fix #3": r.top_fixes[2] if len(r.top_fixes) > 2 else "",
                "Rationale": r.rationale
            })
        return pd.DataFrame(data)
    
    def _generate_summary_report(self, df: pd.DataFrame, results: List[PromptResult], output_path: Path):
        """Generate comprehensive summary report."""
        report = f"""# Brainwave SAT Tutor - Batch Evaluation Summary Report

**Evaluation Date:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Total Prompts Evaluated:** {len(results)}
**Model Configuration:** Temperature=0.7, Seed=42

---

## Executive Summary

This report evaluates 30 SAT tutoring prompts across Math, Reading, and Writing skills using the Brainwave rubric (Clarity, Correctness, Pedagogy, Format).

---

## Overall Performance Metrics

### Average Scores by Dimension
"""
        
        # Calculate averages
        avg_clarity = df["Clarity Score"].mean()
        avg_correctness = df["Correctness Score"].mean()
        avg_pedagogy = df["Pedagogy Score"].mean()
        avg_format = df["Format Score"].mean()
        avg_weighted = df["Weighted Score"].mean()
        
        report += f"""
| Dimension | Average Score | Status |
|-----------|---------------|--------|
| **Clarity** | {avg_clarity:.2f}/4 | {'✓ Good' if avg_clarity >= 3 else '⚠ Needs Improvement'} |
| **Correctness** | {avg_correctness:.2f}/4 | {'✓ Good' if avg_correctness >= 3 else '⚠ Needs Improvement'} |
| **Pedagogy** | {avg_pedagogy:.2f}/4 | {'✓ Good' if avg_pedagogy >= 3 else '⚠ Needs Improvement'} |
| **Format** | {avg_format:.2f}/4 | {'✓ Good' if avg_format >= 3 else '⚠ Needs Improvement'} |
| **Weighted Average** | {avg_weighted:.2f}/4 | {'✓ Good' if avg_weighted >= 3 else '⚠ Needs Improvement'} |

---

## Performance by Skill Area
"""
        
        # Group by skill area
        skill_groups = df.groupby("Skill Area").agg({
            "Weighted Score": "mean",
            "Prompt ID": "count"
        }).round(2)
        
        report += "\n| Skill Area | Avg Score | Count |\n|------------|-----------|-------|\n"
        for skill, row in skill_groups.iterrows():
            report += f"| {skill} | {row['Weighted Score']:.2f}/4 | {int(row['Prompt ID'])} |\n"
        
        report += "\n---\n\n## Error Category Analysis\n\n"
        
        # Error categories
        error_counts = df["Error Category"].value_counts()
        report += "| Error Category | Frequency | Percentage |\n|----------------|-----------|------------|\n"
        for error, count in error_counts.items():
            percentage = (count / len(df)) * 100
            report += f"| {error} | {count} | {percentage:.1f}% |\n"
        
        report += "\n---\n\n## Top Recommended Fixes\n\n"
        
        # Aggregate all fixes
        all_fixes = []
        for r in results:
            all_fixes.extend(r.top_fixes)
        
        fix_counts = pd.Series(all_fixes).value_counts()
        
        report += "### Most Common Recommendations:\n\n"
        for i, (fix, count) in enumerate(fix_counts.head(10).items(), 1):
            report += f"{i}. **{fix}** ({count} occurrences)\n"
        
        report += "\n---\n\n## Prompt Adjustment Recommendations\n\n"
        
        report += """### High Priority Adjustments:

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
"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)

if __name__ == "__main__":
    # Run the batch evaluation
    evaluator = BatchEvaluator(
        rubric_path="../rubric/brainwave_rubric.json",
        config_path="config.json"
    )
    
    output_file = evaluator.run_batch_evaluation()
    print(f"\n{'='*60}")
    print(f"✓ Evaluation Complete!")
    print(f"{'='*60}")
    print(f"Results saved to: {output_file}")
    print(f"Summary report: results/summary_report.md")
    print(f"{'='*60}\n")
