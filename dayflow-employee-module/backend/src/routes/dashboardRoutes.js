const express = require("express");
const router = express.Router();
const { protect } = require("../middleware/authMiddleware");
const { getEmployeeDashboard } = require("../controllers/dashboardController");

router.get("/", protect, getEmployeeDashboard);

module.exports = router;
