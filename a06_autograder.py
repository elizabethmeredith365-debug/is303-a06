"""
IS 303 Autograder - A06: Data at Scale (Data Pipeline)

This autograder checks student Python files against a rubric JSON file.
Students can run this locally before submitting to verify their work meets
the basic requirements.

Usage:
    python a06_autograder.py

    By default, the autograder looks for .py files in the current directory
    and uses a06_rubric.json for grading instructions. You can also pass
    a folder path as an argument to grade a specific folder.

    python a06_autograder.py /path/to/student/folder

Checks performed:
    1. File identification: matches file names to known problem contexts
    2. Content checks: verifies I/P/O block, Pandas import, data loading,
       cleaning operations, assert statements, groupby, matplotlib, savefig,
       function organization, chart title and labels
    3. Run check: executes the program and verifies it produces output
       without crashing (requires CSV data file to be in the same folder)
"""

import json
import os
import re
import subprocess
import sys


def load_rubric(rubric_path):
    """Load and return the rubric from a JSON file."""
    with open(rubric_path, "r", encoding="utf-8") as f:
        return json.load(f)


def identify_problem(file_name, rubric):
    """
    Match a file name to a problem context using the rubric's naming dictionary.
    Returns the problem name if matched, or None if no match is found.
    """
    file_lower = file_name.lower()
    for problem_name, possible_names in rubric["problem_naming"].items():
        for name in possible_names:
            if name.lower() == file_lower:
                return problem_name
    return None


def check_file_contents(file_path, content_checks):
    """
    Check the file contents against the rubric's content checks.
    Returns a tuple of (points_earned, list_of_notes, warnings_count,
    passes_count).

    Content checks can be point-bearing (like I/P/O block) or warn-only
    (like checking for Pandas import, which earns no points but warns
    if missing).

    Supports min_count: if a check has min_count > 1, the autograder
    counts how many matches exist and warns if fewer than required.
    """
    points = 0
    notes = []
    warnings = 0
    passes = 0

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    for check in content_checks:
        field = check["field"]
        regexes = check["regexes"]
        check_points = check.get("points", 0)
        warn_only = check.get("warn_only", False)
        warn_message = check.get("warn_message", "")
        min_count = check.get("min_count", 1)
        found = False

        if min_count > 1:
            # Count total matches across all regex patterns
            total_matches = 0
            for regex in regexes:
                matches = re.findall(regex, content, re.IGNORECASE | re.DOTALL)
                total_matches += len(matches)

            if total_matches >= min_count:
                found = True
                points += check_points
                passes += 1
            else:
                if warn_only:
                    warnings += 1
                    notes.append(f"  WARNING: {warn_message}")
                    if total_matches > 0:
                        notes.append(
                            f"    Found {total_matches}, need at least "
                            f"{min_count}."
                        )
                else:
                    notes.append(f"  MISSING: {field}")
        else:
            for regex in regexes:
                if re.search(regex, content, re.IGNORECASE | re.DOTALL):
                    found = True
                    break

            if found:
                points += check_points
                passes += 1
            else:
                if warn_only:
                    warnings += 1
                    notes.append(f"  WARNING: {warn_message}")
                else:
                    notes.append(f"  MISSING: {field}")

    return points, notes, warnings, passes


def run_program(file_path, timeout=30):
    """
    Run the student's program and check that it produces output.
    Returns (points_earned, list_of_notes).

    A06 programs read from CSV files (no interactive input), so we
    run them without providing stdin. The program should produce
    printed output showing its analysis results.
    """
    points = 0
    notes = []

    try:
        result = subprocess.run(
            [sys.executable, os.path.abspath(file_path)],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=os.path.dirname(os.path.abspath(file_path)),
        )

        if result.returncode != 0:
            notes.append("  ERROR: Program crashed during execution")
            if result.stderr:
                error_lines = result.stderr.strip().split("\n")
                last_line = error_lines[-1]

                if "FileNotFoundError" in result.stderr:
                    notes.append(
                        "    The program could not find its data file."
                    )
                    notes.append(
                        "    Make sure your CSV file is in the same folder "
                        "as your program."
                    )
                    # Extract the file name from the error if possible
                    for line in error_lines:
                        if "No such file" in line:
                            notes.append(f"    {line.strip()}")
                            break
                elif "ModuleNotFoundError" in result.stderr:
                    notes.append(
                        "    A required library is not installed."
                    )
                    notes.append(f"    {last_line}")
                    notes.append(
                        "    Run: pip install pandas matplotlib"
                    )
                elif "AssertionError" in result.stderr:
                    notes.append(
                        "    An assert statement failed. This means your "
                        "data did not pass a validation check."
                    )
                    notes.append(f"    {last_line}")
                    notes.append(
                        "    Check that your cleaning step handles the "
                        "issues your asserts check for."
                    )
                else:
                    notes.append(f"    {last_line}")
        else:
            output = result.stdout.strip()
            if len(output) > 0:
                points = 8
                # Count lines of output as a rough quality measure
                output_lines = output.split("\n")
                if len(output_lines) < 3:
                    notes.append(
                        "  NOTE: Program produced very little output "
                        f"({len(output_lines)} lines)."
                    )
                    notes.append(
                        "    Consider printing more analysis results "
                        "(groupby tables, summary statistics, findings)."
                    )
            else:
                notes.append(
                    "  WARNING: Program ran without errors but produced "
                    "no output."
                )
                notes.append(
                    "    Add print() statements to show your analysis "
                    "results."
                )

    except subprocess.TimeoutExpired:
        notes.append(
            f"  TIMEOUT: Program took more than {timeout} seconds."
        )
        notes.append(
            "    Check for infinite loops. Also note that plt.show() "
            "may block execution."
        )
        notes.append(
            "    The autograder cannot interact with GUI windows. "
            "Consider commenting out plt.show() for autograder testing."
        )
    except Exception as e:
        notes.append(f"  ERROR: {str(e)}")

    return points, notes


def grade_file(file_path, rubric):
    """
    Grade a single file. Returns (points_earned, list_of_notes).
    """
    total_points = 0
    all_notes = []

    # Check file contents
    content_checks = rubric["content_checks"]
    pts, notes, warnings, passes = check_file_contents(
        file_path, content_checks
    )
    total_points += pts
    all_notes.extend(notes)

    # Summary of content checks
    total_checks = len(content_checks)
    all_notes.insert(
        0,
        f"  Content checks: {passes} of {total_checks} passed, "
        f"{warnings} warnings"
    )

    # Run the program
    run_check = rubric.get("run_check", {})
    timeout = run_check.get("timeout", 30)
    pts, notes = run_program(file_path, timeout)
    total_points += pts
    all_notes.extend(notes)

    return total_points, all_notes


def find_student_files(folder_path, rubric):
    """
    Scan a folder for .py files that match known problem contexts.
    Returns a list of (file_path, problem_name) tuples.
    Ignores the autograder file itself.
    """
    matches = []
    autograder_name = os.path.basename(__file__).lower()

    for file_name in sorted(os.listdir(folder_path)):
        if not file_name.endswith(".py"):
            continue
        if file_name.lower() == autograder_name:
            continue

        problem_name = identify_problem(file_name, rubric)
        if problem_name:
            matches.append((os.path.join(folder_path, file_name), problem_name))

    return matches


def find_any_python_files(folder_path):
    """
    If no context-matched files are found, look for any .py file
    that imports pandas (likely the student's analysis file with
    a non-standard name).
    """
    autograder_name = os.path.basename(__file__).lower()
    candidates = []

    for file_name in sorted(os.listdir(folder_path)):
        if not file_name.endswith(".py"):
            continue
        if file_name.lower() == autograder_name:
            continue

        file_path = os.path.join(folder_path, file_name)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            if re.search(r"import\s+pandas|from\s+pandas", content):
                candidates.append((file_path, "Unknown Context"))
        except Exception:
            pass

    return candidates


def print_separator():
    """Print a visual separator line."""
    print("-" * 60)


def main():
    # Determine folder and rubric paths
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    else:
        folder_path = os.path.dirname(os.path.abspath(__file__))

    rubric_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "a06_rubric.json"
    )

    if not os.path.exists(rubric_path):
        print(f"Error: Cannot find a06_rubric.json at {rubric_path}")
        print("Make sure the rubric file is in the same folder as this "
              "autograder.")
        sys.exit(1)

    rubric = load_rubric(rubric_path)

    print()
    print("=" * 60)
    print("  IS 303 Autograder: A06 - Data at Scale (Data Pipeline)")
    print("=" * 60)
    print(f"  Scanning: {folder_path}")
    print()

    # Find matching files
    matches = find_student_files(folder_path, rubric)

    # If no context-matched files, try to find any Pandas-using .py file
    if not matches:
        matches = find_any_python_files(folder_path)
        if matches:
            print("  No files matched a known context name, but found")
            print("  Python file(s) that import Pandas:")
            for fp, _ in matches:
                print(f"    {os.path.basename(fp)}")
            print()
            print("  Grading these files. For full credit, use one of the")
            print("  suggested file names from the assignment page.")
            print()

    if not matches:
        print("  No recognized Python files found.")
        print()
        print("  Make sure your file name matches one of these patterns:")
        for problem, names in rubric["problem_naming"].items():
            print(f"    {problem}: {', '.join(names[:3])}")
        print()
        print("  Or name your file anything ending in .py that imports")
        print("  pandas (the autograder will detect it automatically).")
        print()
        sys.exit(1)

    # Grade each file
    total_score = 0

    for file_path, problem_name in matches:
        file_name = os.path.basename(file_path)

        print_separator()
        print(f"  File: {file_name}")
        print(f"  Context: {problem_name}")
        print()

        pts, notes = grade_file(file_path, rubric)
        total_score += pts

        # Calculate max possible
        max_content = sum(
            c["points"] for c in rubric["content_checks"]
            if not c.get("warn_only", False)
        )
        max_run = rubric.get("run_check", {}).get("points", 0)
        max_possible = max_content + max_run

        print(f"  Score: {pts}/{max_possible}")

        if notes:
            print()
            print("  Details:")
            for note in notes:
                print(f"    {note}")
        else:
            print("  All checks passed!")

        print()

    # Check for CSV files
    csv_files = [
        f for f in os.listdir(folder_path)
        if f.lower().endswith((".csv", ".xlsx", ".xls"))
    ]

    # Check for analysis summary
    summary_files = [
        f for f in os.listdir(folder_path)
        if f.lower().startswith("analysis") and f.lower().endswith(
            (".txt", ".md")
        )
    ]

    # Check for chart images
    image_files = [
        f for f in os.listdir(folder_path)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".svg", ".pdf"))
        and not f.lower().startswith(".")
    ]

    # Summary
    print_separator()
    print()
    print("  SUMMARY")
    print()
    print(f"  Autograder score: {total_score} (I/P/O block + run check)")
    print()

    # File inventory
    print("  Files detected:")
    print(f"    Python files: {len(matches)}")
    print(f"    Data files (CSV/Excel): {len(csv_files)}")
    if csv_files:
        for cf in csv_files[:5]:
            print(f"      - {cf}")
    print(f"    Chart images: {len(image_files)}")
    if image_files:
        for img in image_files[:5]:
            print(f"      - {img}")
    print(f"    Analysis summary: {len(summary_files)}")
    if summary_files:
        for sf in summary_files:
            print(f"      - {sf}")
    print()

    # Warnings about missing files
    if not csv_files:
        print("  WARNING: No CSV or Excel data files found.")
        print("    Your data file must be in the same folder as your")
        print("    program so the autograder (and your instructor) can")
        print("    run your code.")
        print()

    if not summary_files:
        print("  WARNING: No analysis summary file found.")
        print("    Create an analysis.txt or analysis.md file with your")
        print("    dataset description, findings, and limitations.")
        print("    (15 points of your grade)")
        print()

    print("  Note: This score does NOT include points for:")
    print("    - Data cleaning quality (8 points, instructor-graded)")
    print("    - Assert quality (4 points, instructor-graded)")
    print("    - Groupby analysis quality (8 points, instructor-graded)")
    print("    - Visualization quality (10 points, instructor-graded)")
    print("    - Code organization (7 points, instructor-graded)")
    print("    - Output quality (5 points, instructor-graded)")
    print("    - Analysis summary (15 points, instructor-graded)")
    print("    - GitHub submission (15 points)")
    print()
    print("  The autograder checks structure (imports, cleaning ops,")
    print("  groupby, savefig, functions) as warnings. If you see")
    print("  warnings above, fix them before submitting.")
    print()

    if total_score > 0 and not any(
        "WARNING" in n or "ERROR" in n or "MISSING" in n
        for _, notes_list in [(None, [])]
    ):
        print("  TIP: If plt.show() causes the autograder to hang,")
        print("  comment it out temporarily for testing. The autograder")
        print("  cannot close GUI windows. Your instructor will test")
        print("  with plt.show() enabled.")

    print("=" * 60)


if __name__ == "__main__":
    main()
