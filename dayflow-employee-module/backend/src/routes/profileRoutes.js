const express = require("express");
const router = express.Router();
const { protect, authorize } = require("../middleware/authMiddleware");
const upload = require("../middleware/uploadMiddleware");
const {
  getMyProfile,
  updateMyProfile,
  updateEmployeeByAdmin,
  getAllEmployees,
} = require("../controllers/profileController");

router.get("/me", protect, getMyProfile);
router.put("/me", protect, upload.single("profilePicture"), updateMyProfile);

router.get("/", protect, authorize("admin"), getAllEmployees);
router.put("/:employeeId", protect, authorize("admin"), updateEmployeeByAdmin);

module.exports = router;
