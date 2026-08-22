const express = require("express");
const router = express.Router();
const { signup, verifyEmail, signin } = require("../controllers/authController");

router.post("/signup", signup);
router.get("/verify-email/:token", verifyEmail);
router.post("/signin", signin);

module.exports = router;
