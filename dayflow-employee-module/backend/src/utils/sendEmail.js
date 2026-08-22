const nodemailer = require("nodemailer");

const sendEmail = async ({ to, subject, html }) => {
  // In local dev without SMTP creds, just log to console instead of failing signup.
  if (!process.env.SMTP_USER || !process.env.SMTP_PASS) {
    console.log("---- EMAIL (dev mode, not actually sent) ----");
    console.log(`To: ${to}\nSubject: ${subject}\n${html}`);
    console.log("----------------------------------------------");
    return;
  }

  const transporter = nodemailer.createTransport({
    host: process.env.SMTP_HOST,
    port: process.env.SMTP_PORT,
    secure: false,
    auth: {
      user: process.env.SMTP_USER,
      pass: process.env.SMTP_PASS,
    },
  });

  await transporter.sendMail({
    from: `"Dayflow HRMS" <${process.env.SMTP_USER}>`,
    to,
    subject,
    html,
  });
};

module.exports = sendEmail;
