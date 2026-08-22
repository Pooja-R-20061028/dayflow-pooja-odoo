import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { verifyEmailApi } from "../api/authApi";

const VerifyEmail: React.FC = () => {
  const { token } = useParams<{ token: string }>();
  const [message, setMessage] = useState("Verifying your email...");
  const [isError, setIsError] = useState(false);

  useEffect(() => {
    const run = async () => {
      if (!token) return;
      try {
        const res = await verifyEmailApi(token);
        setMessage(res.data.message);
      } catch (err: any) {
        setIsError(true);
        setMessage(err.response?.data?.message || "Verification failed");
      }
    };
    run();
  }, [token]);

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h1>Email Verification</h1>
        <div className={`alert ${isError ? "alert-error" : "alert-success"}`}>{message}</div>
        <Link to="/login">Go to Sign In</Link>
      </div>
    </div>
  );
};

export default VerifyEmail;
