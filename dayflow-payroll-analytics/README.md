# Dayflow HRMS — Payroll + Analytics + UI Module

This is **your portion** of the Dayflow HRMS team project: Payroll management,
the Analytics/Reports dashboard, and the shared UI shell (login, navbar,
dashboards). It's built to run **standalone** so you can develop and demo it
without waiting on teammates' Auth / Attendance / Leave modules — those are
stubbed with just enough data to make Payroll and Analytics work.

## Stack

- Java 21, Spring Boot 3.3.4
- Spring Data JPA + MySQL
- Spring Security (role-based: `ADMIN` vs `EMPLOYEE`)
- Thymeleaf + Bootstrap 5 (server-rendered UI, no build step)
- Chart.js for the analytics charts

## Folder structure

```
dayflow-payroll-analytics/
├── pom.xml
├── README.md
├── .gitignore
└── src
    ├── main
    │   ├── java/com/dayflow
    │   │   ├── DayflowApplication.java
    │   │   ├── config/
    │   │   │   └── SecurityConfig.java        # role-based access rules
    │   │   ├── model/
    │   │   │   ├── Employee.java
    │   │   │   ├── User.java                  # STUB login account
    │   │   │   ├── SalaryStructure.java
    │   │   │   ├── Payslip.java
    │   │   │   ├── AttendanceRecord.java       # STUB source data for Analytics
    │   │   │   └── LeaveRequest.java           # STUB source data for Analytics
    │   │   ├── repository/                     # Spring Data JPA interfaces
    │   │   ├── service/
    │   │   │   ├── PayrollService.java         # salary structure + payslip generation
    │   │   │   ├── AnalyticsService.java       # aggregates data for the dashboard
    │   │   │   └── AppUserDetailsService.java  # STUB auth bridge
    │   │   ├── controller/
    │   │   │   ├── DashboardController.java
    │   │   │   ├── PayrollController.java
    │   │   │   └── AnalyticsController.java
    │   │   └── dto/
    │   │       ├── PayslipDTO.java
    │   │       └── AnalyticsSummaryDTO.java
    │   └── resources/
    │       ├── application.properties
    │       ├── data.sql                        # demo seed data
    │       ├── static/css/style.css             # flat, solid-color design system
    │       └── templates/
    │           ├── login.html
    │           ├── dashboard-employee.html
    │           ├── dashboard-admin.html
    │           ├── fragments/ (head.html, navbar.html)
    │           ├── payroll/ (view-payslip, salary-structure, generate-payslip)
    │           └── analytics/dashboard.html
    └── test/java/com/dayflow/DayflowApplicationTests.java
```

## Why the stubs are there

Your spec (section 3) covers Auth, Dashboard, Profile, Attendance, Leave, and
**Payroll** — you're only building Payroll + Analytics + UI. But Payroll needs
someone to log in as, and Analytics needs attendance/leave numbers to chart.
So:

- `model.User` + `AppUserDetailsService` + `SecurityConfig` = a minimal login
  system, just so role-based access (Employee vs Admin) works.
- `model.AttendanceRecord` and `model.LeaveRequest` = just enough columns,
  seeded via `data.sql`, for the Analytics charts to have real numbers.

**When you merge into the team's shared repo:** drop your `payroll` and
`analytics` packages in as-is, and swap the stub `User`/auth pieces for
whatever your teammate building Sign Up/Sign In produces — as long as their
User model exposes a `ROLE_ADMIN` / `ROLE_EMPLOYEE` authority, your Payroll
and Analytics screens don't need to change.

## Running it locally

1. Install MySQL and make sure it's running on `localhost:3306`.
2. Update `src/main/resources/application.properties` with your MySQL
   username/password if they're not `root`/`root`.
3. From the project root:
   ```bash
   ./mvnw spring-boot:run
   ```
   (or use your IDE's Spring Boot run button / VS Code's "Run" on
   `DayflowApplication.java`)
4. Open `http://localhost:8080/login`. Demo accounts (seeded automatically):
   - Admin: `admin@dayflow.com` / `admin123`
   - Employee: `anitha@dayflow.com` / `emp123`

The schema is created automatically (`ddl-auto=update`) and `data.sql` seeds
demo employees, salary structures, payslips, attendance, and leave records.

> **Note:** this scaffold was written in a sandbox without access to Maven
> Central, so the build itself wasn't compiled/verified here — double-check
> it builds cleanly with `./mvnw clean compile` once you're in VS Code with a
> normal internet connection, and ping me with any errors to fix.

## Pushing this to GitHub from VS Code

1. **Open the folder**: File → Open Folder → select `dayflow-payroll-analytics`.
2. **Install the Java/Maven extensions** if prompted (Extension Pack for Java).
3. **Create the GitHub repo first** (either on github.com, or from VS Code's
   Source Control panel → "Publish to GitHub" which creates it for you).
4. In VS Code's **Source Control** tab (`Ctrl+Shift+G`):
   - Click **Initialize Repository** (this runs `git init`).
   - Stage all files (`+` icon), write a commit message like
     `Initial commit: Payroll + Analytics + UI module`, and commit.
   - Click **Publish Branch** → choose your GitHub account → pick public/private.
5. Or via terminal inside VS Code (`` Ctrl+` ``):
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Payroll + Analytics + UI module"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<repo-name>.git
   git push -u origin main
   ```

The `.gitignore` already excludes `target/`, `.vscode/`, `.idea/`, and log
files so your repo stays clean.

## What's left / good next steps

- Wire this into whatever repo structure your teammates land on (they may
  want their modules under the same `com.dayflow` package, or as separate
  services — ask them how they're structuring Auth/Attendance/Leave).
- Add validation/error pages (e.g. what happens if Payroll is viewed before
  Employee profile setup is done by the Profile module).
- If the team wants downloadable payslip PDFs, that's a natural next feature
  on top of `PayrollService.generatePayslip`.
