const Attendance = require("../models/Attendance");
const Leave = require("../models/Leave");
const Employee = require("../models/Employee");

// @desc   Get employee dashboard summary (quick-access cards + recent activity)
// @route  GET /api/dashboard
// @access Private (Employee)
const getEmployeeDashboard = async (req, res) => {
  try {
    const employee = await Employee.findById(req.user.id).select("-password");

    const startOfMonth = new Date();
    startOfMonth.setDate(1);
    startOfMonth.setHours(0, 0, 0, 0);

    const [presentCount, leaveRequests, recentAttendance] = await Promise.all([
      Attendance.countDocuments({
        employee: req.user.id,
        status: "present",
        date: { $gte: startOfMonth },
      }),
      Leave.find({ employee: req.user.id }).sort({ createdAt: -1 }).limit(5),
      Attendance.find({ employee: req.user.id }).sort({ date: -1 }).limit(5),
    ]);

    const pendingLeaves = leaveRequests.filter((l) => l.status === "pending").length;

    // Build a simple recent-activity feed by merging attendance + leave events
    const activity = [
      ...recentAttendance.map((a) => ({
        type: "attendance",
        message: `Marked ${a.status} on ${a.date.toDateString()}`,
        date: a.date,
      })),
      ...leaveRequests.map((l) => ({
        type: "leave",
        message: `${l.leaveType} leave request is ${l.status}`,
        date: l.createdAt,
      })),
    ]
      .sort((a, b) => new Date(b.date) - new Date(a.date))
      .slice(0, 5);

    res.status(200).json({
      profile: {
        name: employee.name,
        employeeId: employee.employeeId,
        designation: employee.designation,
        department: employee.department,
        profilePicture: employee.profilePicture,
      },
      cards: {
        profileComplete: Boolean(employee.phone && employee.address),
        attendanceThisMonth: presentCount,
        pendingLeaveRequests: pendingLeaves,
      },
      quickLinks: ["Profile", "Attendance", "Leave Requests", "Logout"],
      recentActivity: activity,
    });
  } catch (err) {
    res.status(500).json({ message: "Failed to load dashboard", error: err.message });
  }
};

module.exports = { getEmployeeDashboard };
