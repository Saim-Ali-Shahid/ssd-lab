# SSD Lab: Practicals 09 and 10

Secure Software Design (SSD) Lab, University of Wah.
Group: NETRO_HAWKS | Supervisor: Miss Muniba Khan

A small Flask + SQLite student portal with two versions:

| File | Purpose |
|---|---|
| `app_vulnerable.py` | Deliberately weak version (port 5000) |
| `app_secure.py` | Fixed version (port 5001) |
| `policy.py` | Central access-control rules |
| `rules/ssd.yml` | Custom Semgrep rules (5 rules) |
| `tests/` | Unit, black box and white box tests |
| `.github/workflows/codeql.yml` | CodeQL workflow (this README, section below) |
| `sonar-project.properties` | SonarScanner settings |

> Run the vulnerable app only on your own computer. Do not expose it to any network.

---

## CodeQL (GitHub code scanning)

### What it does
CodeQL is GitHub's code scanning engine. It builds a database from the Python
source and runs security queries that trace user input to risky functions.

### How it runs
- Workflow file: `.github/workflows/codeql.yml`
- It runs automatically on every push to `main`, and can also be started
  manually from **Actions → CodeQL → Run workflow**.
- Language analysed: Python.

### How to view the results
1. Open the **Actions** tab and wait for the CodeQL run to finish (green tick).
2. Open **Security → Code scanning**.
3. Use the filter `is:open branch:main`.

### Results (4 open alerts, all in `app_vulnerable.py`)

| # | Alert | Rule ID | Line | Severity |
|---|---|---|---|---|
| 1 | Flask app is run in debug mode | `py/flask-debug` | 52 | High |
| 2 | SQL query built from user-controlled sources | `py/sql-injection` | 13 | High |
| 3 | Reflected server-side cross-site scripting | `py/reflective-xss` | 49 | High |
| 4 | Use of a broken or weak cryptographic hashing algorithm on sensitive data | `py/weak-sensitive-data-hashing` | 21 | High |

`app_secure.py` produced **0 alerts**, which confirms the fixes.

### What CodeQL did not report
- Hard-coded Flask secret key (line 7)
- Missing CSRF protection (reported only by SonarQube)
- IDOR / broken access control (`/result/<id>` has no ownership check)

The IDOR flaw is not reported by any of the three scanners used
(Semgrep, SonarQube, CodeQL). It is found by a black box test, for example
logging in as `ali` and opening `/result/2`.

### Notes
- The SQL injection alert is reported at line 13, where the `query()` helper
  executes the string that was built from user input.
- Default CodeQL queries only report what their rules describe, so CodeQL is
  used together with Semgrep, SonarQube and manual testing.
