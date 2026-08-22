const Employee = require("../models/Employee");

// @desc   Get logged-in employee's profile
// @route  GET /api/profile/me
// @access Private
const getMyProfile = async (req, res) => {
  try {
    const employee = await Employee.findById(req.user.id);
    if (!employee) {
      return res.status(404).json({ message: "Employee not found" });
    }
    res.status(200).json(employee);
  } catch (err) {
    res.status(500).json({ message: "Failed to fetch profile", error: err.message });
  }
};

// @desc   Update own profile (limited fields: phone, address, profilePicture)
// @route  PUT /api/profile/me
// @access Private (Employee)
const updateMyProfile = async (req, res) => {
  try {
    const allowedFields = ["phone", "address"];
    const updates = {};

    allowedFields.forEach((field) => {
      if (req.body[field] !== undefined) updates[field] = req.body[field];
    });

    if (req.file) {
      updates.profilePicture = `/uploads/${req.file.filename}`;
    }

    const employee = await Employee.findByIdAndUpdate(req.user.id, updates, {
      new: true,
      runValidators: true,
    });

    res.status(200).json({ message: "Profile updated successfully", employee });
  } catch (err) {
    res.status(500).json({ message: "Failed to update profile", error: err.message });
  }
};

// @desc   Admin: update any employee's full profile (including job/salary)
// @route  PUT /api/profile/:employeeId
// @access Private (Admin)
const updateEmployeeByAdmin = async (req, res) => {
  try {
    const employee = await Employee.findOneAndUpdate(
      { employeeId: req.params.employeeId },
      req.body,
      { new: true, runValidators: true }
    );

    if (!employee) {
      return res.status(404).json({ message: "Employee not found" });
    }

    res.status(200).json({ message: "Employee profile updated by admin", employee });
  } catch (err) {
    res.status(500).json({ message: "Failed to update employee", error: err.message });
  }
};

// @desc   Admin: get all employees / Employee: get list for switching (admin only in practice)
// @route  GET /api/profile
// @access Private (Admin)
const getAllEmployees = async (req, res) => {
  try {
    const employees = await Employee.find().select("-password");
    res.status(200).json(employees);
  } catch (err) {
    res.status(500).json({ message: "Failed to fetch employees", error: err.message });
  }
};

module.exports = { getMyProfile, updateMyProfile, updateEmployeeByAdmin, getAllEmployees };
