# RepoAudit Report

**Repository:** https://github.com/psf/requests

**Generated:** 2026-07-09 16:00:48

---

## Executive Summary

This repository received an overall score of **75.5/100**.

A total of **38** findings were detected.

---

## Overall Score

**Score:** 75.5/100

---

## Findings

### 🟢 LOW — [DOC-04] Documentation

**Issue:** CI workflow exists but no status badge appears in the README.

**Suggestion:** Add a CI status badge at the top of the README using shields.io.

**Estimated fix time:** 5 min

---

### 🟢 LOW — [DOC-07] Documentation

**Issue:** README doesn't mention a license.

**Suggestion:** Add a License section, even if just 'MIT License, see LICENSE file'.

**Estimated fix time:** 5 min

---

### 🟠 HIGH — [DOC-08] Documentation

**Issue:** README has no Overview/Introduction section explaining what the project does.

**Suggestion:** Add a 2-3 sentence Overview section at the top of the README.

**Estimated fix time:** 10 min

---

### 🟡 MEDIUM — [PORT-01] Portfolio Readiness

**Issue:** No demo link or screenshots section found.

**Suggestion:** Add a 'Demo' section with a live link or screenshots if available.

**Estimated fix time:** 15 min

---

### 🟢 LOW — [DOC-09] Documentation

**Issue:** No Contributing section found.

**Suggestion:** Add a short Contributing section, even if just 'PRs welcome, see issues tab'.

**Estimated fix time:** 5 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/_types.py has a low Maintainability Index (52.3/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'cert_verify' in src/requests/adapters.py has cyclomatic complexity 14 (threshold: 10).

**Suggestion:** Consider breaking 'cert_verify' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'send' in src/requests/adapters.py has cyclomatic complexity 20 (threshold: 10).

**Suggestion:** Consider breaking 'send' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/adapters.py has a low Maintainability Index (46.1/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'build_digest_header' in src/requests/auth.py has cyclomatic complexity 19 (threshold: 10).

**Suggestion:** Consider breaking 'build_digest_header' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/auth.py has a low Maintainability Index (42.8/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟠 HIGH — [SEC-ENTROPY-01] Security

**Issue:** High-entropy string found in src/requests/auth.py (entropy: 4.07) — possible unlabeled secret.

**Suggestion:** Verify this isn't a hardcoded secret. If it is, move it to an environment variable.

**Estimated fix time:** 10 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/certs.py has a low Maintainability Index (64.4/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/cookies.py has a low Maintainability Index (38.1/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/help.py has a low Maintainability Index (61.9/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function '_encode_params' in src/requests/models.py has cyclomatic complexity 11 (threshold: 10).

**Suggestion:** Consider breaking '_encode_params' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function '_encode_files' in src/requests/models.py has cyclomatic complexity 21 (threshold: 10).

**Suggestion:** Consider breaking '_encode_files' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'prepare_url' in src/requests/models.py has cyclomatic complexity 18 (threshold: 10).

**Suggestion:** Consider breaking 'prepare_url' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'prepare_body' in src/requests/models.py has cyclomatic complexity 19 (threshold: 10).

**Suggestion:** Consider breaking 'prepare_body' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/models.py has a low Maintainability Index (16.4/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟠 HIGH — [SEC-ENTROPY-01] Security

**Issue:** High-entropy string found in src/requests/models.py (entropy: 4.07) — possible unlabeled secret.

**Suggestion:** Verify this isn't a hardcoded secret. If it is, move it to an environment variable.

**Estimated fix time:** 10 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'resolve_redirects' in src/requests/sessions.py has cyclomatic complexity 15 (threshold: 10).

**Suggestion:** Consider breaking 'resolve_redirects' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'send' in src/requests/sessions.py has cyclomatic complexity 12 (threshold: 10).

**Suggestion:** Consider breaking 'send' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/sessions.py has a low Maintainability Index (35.5/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'super_len' in src/requests/utils.py has cyclomatic complexity 18 (threshold: 10).

**Suggestion:** Consider breaking 'super_len' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'get_netrc_auth' in src/requests/utils.py has cyclomatic complexity 16 (threshold: 10).

**Suggestion:** Consider breaking 'get_netrc_auth' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'should_bypass_proxies' in src/requests/utils.py has cyclomatic complexity 19 (threshold: 10).

**Suggestion:** Consider breaking 'should_bypass_proxies' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-COMPLEX-01] Code Quality

**Issue:** Function 'guess_json_utf' in src/requests/utils.py has cyclomatic complexity 11 (threshold: 10).

**Suggestion:** Consider breaking 'guess_json_utf' into smaller functions.

**Estimated fix time:** 30 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** src/requests/utils.py has a low Maintainability Index (22.6/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [SEC-ENTROPY-01] Security

**Issue:** High-entropy string found in src/requests/utils.py (entropy: 5.70) — possible unlabeled secret (no variable context).

**Suggestion:** Verify this isn't a hardcoded secret. If it is, move it to an environment variable.

**Estimated fix time:** 10 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** tests/test_lowlevel.py has a low Maintainability Index (44.2/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** tests/test_requests.py has a low Maintainability Index (0.0/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [SEC-ENTROPY-01] Security

**Issue:** High-entropy string found in tests/test_requests.py (entropy: 4.01) — possible unlabeled secret (no variable context).

**Suggestion:** Verify this isn't a hardcoded secret. If it is, move it to an environment variable.

**Estimated fix time:** 10 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** tests/test_structures.py has a low Maintainability Index (41.1/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** tests/test_testserver.py has a low Maintainability Index (49.2/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** tests/test_utils.py has a low Maintainability Index (18.4/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

### 🟡 MEDIUM — [SEC-ENTROPY-01] Security

**Issue:** High-entropy string found in tests/test_utils.py (entropy: 4.14) — possible unlabeled secret (no variable context).

**Suggestion:** Verify this isn't a hardcoded secret. If it is, move it to an environment variable.

**Estimated fix time:** 10 min

---

### 🟡 MEDIUM — [CODE-MAINT-01] Code Quality

**Issue:** tests/testserver/server.py has a low Maintainability Index (52.3/100).

**Suggestion:** Reduce complexity and increase documentation to improve maintainability.

**Estimated fix time:** 45 min

---

## Suggested Fixes

- [DOC-04] Add a CI status badge at the top of the README using shields.io.
- [DOC-07] Add a License section, even if just 'MIT License, see LICENSE file'.
- [DOC-08] Add a 2-3 sentence Overview section at the top of the README.
- [PORT-01] Add a 'Demo' section with a live link or screenshots if available.
- [DOC-09] Add a short Contributing section, even if just 'PRs welcome, see issues tab'.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-COMPLEX-01] Consider breaking 'cert_verify' into smaller functions.
- [CODE-COMPLEX-01] Consider breaking 'send' into smaller functions.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-COMPLEX-01] Consider breaking 'build_digest_header' into smaller functions.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [SEC-ENTROPY-01] Verify this isn't a hardcoded secret. If it is, move it to an environment variable.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-COMPLEX-01] Consider breaking '_encode_params' into smaller functions.
- [CODE-COMPLEX-01] Consider breaking '_encode_files' into smaller functions.
- [CODE-COMPLEX-01] Consider breaking 'prepare_url' into smaller functions.
- [CODE-COMPLEX-01] Consider breaking 'prepare_body' into smaller functions.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [SEC-ENTROPY-01] Verify this isn't a hardcoded secret. If it is, move it to an environment variable.
- [CODE-COMPLEX-01] Consider breaking 'resolve_redirects' into smaller functions.
- [CODE-COMPLEX-01] Consider breaking 'send' into smaller functions.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-COMPLEX-01] Consider breaking 'super_len' into smaller functions.
- [CODE-COMPLEX-01] Consider breaking 'get_netrc_auth' into smaller functions.
- [CODE-COMPLEX-01] Consider breaking 'should_bypass_proxies' into smaller functions.
- [CODE-COMPLEX-01] Consider breaking 'guess_json_utf' into smaller functions.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [SEC-ENTROPY-01] Verify this isn't a hardcoded secret. If it is, move it to an environment variable.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [SEC-ENTROPY-01] Verify this isn't a hardcoded secret. If it is, move it to an environment variable.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.
- [SEC-ENTROPY-01] Verify this isn't a hardcoded secret. If it is, move it to an environment variable.
- [CODE-MAINT-01] Reduce complexity and increase documentation to improve maintainability.

---

## Priority Levels

| Priority | Count |
|----------|------:|
| Critical | 0 |
| High | 3 |
| Medium | 32 |
| Low | 3 |