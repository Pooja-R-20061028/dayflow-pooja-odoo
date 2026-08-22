# Dayflow HRMS — Employee Module

Scope: **Login + Profile + Employee Dashboard**, based on the Dayflow HRMS SRS (Sections 3.1, 3.2.1, 3.3).

This is a self-contained module folder from the larger Dayflow HRMS project. It can be developed and demoed independently, then merged with teammates' modules (Attendance, Leave, Payroll, Admin) later.

## Folder structure

```
dayflow-employee-module/
├── backend/                 Express + MongoDB + JWT API
│   ├── src/
│   │   ├── config/db.js
│   │   ├── models/           Employee, Attendance, Leave (stubs for dashboard summary)
│   │   ├── controllers/      authController, profileController, dashboardController
│   │   ├── routes/           authRoutes, profileRoutes, dashboardRoutes
│   │   ├── middleware/       authMiddleware (JWT), uploadMiddleware (profile pic)
│   │   ├── utils/            generateToken, sendEmail
│   │   ├── app.js
│   │   └── server.js
│   ├── uploads/               profile pictures
│   ├── package.json
│   └── .env.example
│
└── frontend/                 React + TypeScript + Vite
    ├── src/
    │   ├── pages/             Login, Signup, VerifyEmail, Dashboard, Profile
    │   ├── components/        Navbar, ProtectedRoute
    │   ├── context/           AuthContext
    │   ├── api/                axiosClient, authApi, profileApi
    │   └── styles/global.css
    ├── package.json
    └── .env.example
```

## Features implemented (mapped to SRS)

| SRS Section | Feature | Status |
|---|---|---|
| 3.1.1 | Sign Up (Employee ID, email, password, role, email verification) | ✅ |
| 3.1.2 | Sign In (JWT, error handling, dashboard redirect) | ✅ |
| 3.2.1 | Employee Dashboard (quick-access cards, recent activity) | ✅ |
| 3.3.1 | View Profile (personal, job, salary, documents, picture) | ✅ |
| 3.3.2 | Edit Profile (employee: phone/address/picture; admin: full edit) | ✅ |

Attendance, Leave, and Payroll are stubbed at the data-model level only (so the Dashboard can show live counts) — the full modules belong to your teammates.

## Setup

### Backend
```bash
cd backend
cp .env.example .env      # fill in MONGO_URI and JWT_SECRET
npm install
npm run dev                # starts on http://localhost:5000
```

### Frontend
```bash
cd frontend
cp .env.example .env
npm install
npm run dev                # starts on http://localhost:5173
```

## API endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/auth/signup` | Public | Register employee/HR |
| GET | `/api/auth/verify-email/:token` | Public | Verify email |
| POST | `/api/auth/signin` | Public | Login, returns JWT |
| GET | `/api/profile/me` | Private | Get own profile |
| PUT | `/api/profile/me` | Private | Update own profile (+ picture upload) |
| GET | `/api/profile` | Admin | List all employees |
| PUT | `/api/profile/:employeeId` | Admin | Edit any employee |
| GET | `/api/dashboard` | Private | Dashboard cards + recent activity |

## Notes
- Password rule: min 8 chars, upper + lower + number + special character.
- Without SMTP credentials in `.env`, verification emails are logged to the backend console instead of sent — fine for local dev/demo.
- Swap Mongo URI for MongoDB Atlas when ready to deploy (e.g. on Vercel with serverless functions, same pattern as your other projects).
