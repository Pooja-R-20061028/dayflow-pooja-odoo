const crypto = require("crypto");
const bcrypt = require("bcryptjs");
const Employee = require("../models/Employee");
const generateToken = require("../utils/generateToken");
const sendEmail = require("../utils/sendEmail");

// @desc   Register new employee
// @route  POST /api/auth/signup
// @access Public
const signup = async (req, res) => {
  try {
    const { employeeId, name, email, password, role } = req.body;

    if (!employeeId || !name || !email || !password) {
      return res.status(400).json({ message: "All fields are required" });
    }

    // Password rules: min 8 chars, at least 1 uppercase, 1 lowercase, 1 number, 1 special char
    const passwordRule = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;
    if (!passwordRule.test(password)) {
      return res.status(400).json({
        message:
          "Password must be at least 8 characters and include uppercase, lowercase, number, and special character",
      });
    }

    const existing = await Employee.findOne({ $or: [{ email }, { employeeId }] });
    if (existing) {
      return res.status(409).json({ message: "Employee ID or email already registered" });
    }

    const hashedPassword = await bcrypt.hash(password, 10);

    const verificationToken = crypto.randomBytes(32).toString("hex");
    const hashedVerificationToken = crypto
      .createHash("sha256")
      .update(verificationToken)
      .digest("hex");

    const employee = await Employee.create({
      employeeId,
      name,
      email,
      password: hashedPassword,
      role: role === "admin" ? "admin" : "employee",
      emailVerificationToken: hashedVerificationToken,
      emailVerificationExpires: Date.now() + 24 * 60 * 60 * 1000, // 24h
    });

    const verifyUrl = `${process.env.CLIENT_URL}/verify-email/${verificationToken}`;
    await sendEmail({
      to: employee.email,
      subject: "Verify your Dayflow HRMS account",
      html: `<p>Hi ${employee.name},</p><p>Please verify your email by clicking the link below:</p><a href="${verifyUrl}">${verifyUrl}</a>`,
    });

    res.status(201).json({
      message: "Signup successful. Please check your email to verify your account.",
      employeeId: employee.employeeId,
    });
  } catch (err) {
    res.status(500).json({ message: "Signup failed", error: err.message });
  }
};

// @desc   Verify email
// @route  GET /api/auth/verify-email/:token
// @access Public
const verifyEmail = async (req, res) => {
  try {
    const hashedToken = crypto.createHash("sha256").update(req.params.token).digest("hex");

    const employee = await Employee.findOne({
      emailVerificationToken: hashedToken,
      emailVerificationExpires: { $gt: Date.now() },
    });

    if (!employee) {
      return res.status(400).json({ message: "Invalid or expired verification link" });
    }

    employee.isEmailVerified = true;
    employee.emailVerificationToken = undefined;
    employee.emailVerificationExpires = undefined;
    await employee.save();

    res.status(200).json({ message: "Email verified successfully. You can now sign in." });
  } catch (err) {
    res.status(500).json({ message: "Verification failed", error: err.message });
  }
};

// @desc   Login employee
// @route  POST /api/auth/signin
// @access Public
const signin = async (req, res) => {
  try {
    const { email, password } = req.body;

    if (!email || !password) {
      return res.status(400).json({ message: "Email and password are required" });
    }

    const employee = await Employee.findOne({ email }).select("+password");
    if (!employee) {
      return res.status(401).json({ message: "Invalid email or password" });
    }

    const isMatch = await bcrypt.compare(password, employee.password);
    if (!isMatch) {
      return res.status(401).json({ message: "Invalid email or password" });
    }

    if (!employee.isEmailVerified) {
      return res.status(403).json({ message: "Please verify your email before signing in" });
    }

    const token = generateToken(employee._id, employee.role);

    res.status(200).json({
      message: "Login successful",
      token,
      user: {
        id: employee._id,
        employeeId: employee.employeeId,
        name: employee.name,
        email: employee.email,
        role: employee.role,
        profilePicture: employee.profilePicture,
      },
    });
  } catch (err) {
    res.status(500).json({ message: "Login failed", error: err.message });
  }
};

module.exports = { signup, verifyEmail, signin };
