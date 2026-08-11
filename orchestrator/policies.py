import re
from typing import Dict, Any, List
from orchestrator.models import PolicyEvaluationResult


class PolicyEngine:
    @staticmethod
    def evaluate_security_policy(code_artifacts: Dict[str, str]) -> PolicyEvaluationResult:
        violations = []
        dangerous_patterns = [
            (r"eval\(", "Use of eval() detected (CWE-95)"),
            (r"exec\(", "Use of exec() detected (CWE-95)"),
            (r"SELECT\s+.*\s+FROM\s+.*%s", "Possible raw SQL string concatenation (CWE-89)"),
            (r"(?i)password\s*=\s*['\"][^'\"]+['\"]", "Hardcoded credentials detected (CWE-798)")
        ]

        for filepath, content in code_artifacts.items():
            for pattern, message in dangerous_patterns:
                if re.search(pattern, content):
                    violations.append(f"{filepath}: {message}")

        return PolicyEvaluationResult(
            passed=len(violations) == 0,
            policy_name="OWASP_Secure_Coding_Standard",
            violations=violations,
            remediation_suggestion="Use parameterized SQLAlchemy queries, Pydantic settings, and eliminate dynamic code execution."
        )

    @staticmethod
    def evaluate_schema_backwards_compatibility(old_schema: Dict[str, Any],
                                                new_schema: Dict[str, Any]) -> PolicyEvaluationResult:
        violations = []
        for table, old_cols in old_schema.items():
            if table not in new_schema:
                violations.append(f"Table '{table}' was removed, which is a breaking change.")
                continue
            new_cols = new_schema[table]
            for col, col_def in old_cols.items():
                if col not in new_cols:
                    violations.append(f"Column '{table}.{col}' was deleted, breaking backward compatibility.")
                elif col_def.get("nullable") is False and new_cols[col].get("nullable") is True:
                    pass

        return PolicyEvaluationResult(
            passed=len(violations) == 0,
            policy_name="Database_Zero_Downtime_Migration_Policy",
            violations=violations,
            remediation_suggestion="Deprecate columns across 2 release cycles using soft deletes or defaults before removal."
        )