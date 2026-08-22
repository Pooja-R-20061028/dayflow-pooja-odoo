import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import { getDashboardApi } from "../api/profileApi";

interface DashboardData {
  profile: {
    name: string;
    employeeId: string;
    designation: string;
    department: string;
    profilePicture?: string;
  };
  cards: {
    profileComplete: boolean;
    attendanceThisMonth: number;
    pendingLeaveRequests: number;
  };
  quickLinks: string[];
  recentActivity: { type: string; message: string; date: string }[];
}

const Dashboard: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const res = await getDashboardApi();
        setData(res.data);
      } catch (err: any) {
        setError(err.response?.data?.message || "Failed to load dashboard");
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  return (
    <>
      <Navbar />
      <div className="page-container">
        {loading && <p>Loading dashboard...</p>}
        {error && <div className="alert alert-error">{error}</div>}

        {data && (
          <>
            <h1>Welcome, {data.profile.name} 👋</h1>
            <p className="subtitle">
              {data.profile.designation || "Employee"} · {data.profile.department || "Dayflow"}
            </p>

            <div className="card-grid">
              <Link to="/profile" className="quick-card">
                <h3>Profile</h3>
                <p>{data.cards.profileComplete ? "Complete" : "Incomplete — update now"}</p>
              </Link>
              <Link to="/attendance" className="quick-card">
                <h3>Attendance</h3>
                <p>{data.cards.attendanceThisMonth} present days this month</p>
              </Link>
              <Link to="/leave" className="quick-card">
                <h3>Leave Requests</h3>
                <p>{data.cards.pendingLeaveRequests} pending</p>
              </Link>
              <button className="quick-card quick-card-logout">
                <h3>Logout</h3>
                <p>End your session</p>
              </button>
            </div>

            <h2>Recent Activity</h2>
            <ul className="activity-list">
              {data.recentActivity.length === 0 && <li>No recent activity yet.</li>}
              {data.recentActivity.map((item, idx) => (
                <li key={idx}>
                  <span className={`badge badge-${item.type}`}>{item.type}</span>
                  {item.message}
                  <span className="activity-date">
                    {new Date(item.date).toLocaleDateString()}
                  </span>
                </li>
              ))}
            </ul>
          </>
        )}
      </div>
    </>
  );
};

export default Dashboard;
