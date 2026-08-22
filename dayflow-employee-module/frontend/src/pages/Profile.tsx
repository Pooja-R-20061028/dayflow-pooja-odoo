import React, { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import { getMyProfileApi, updateMyProfileApi } from "../api/profileApi";

interface ProfileData {
  employeeId: string;
  name: string;
  email: string;
  phone: string;
  address: string;
  department: string;
  designation: string;
  profilePicture: string;
  salary: {
    basic: number;
    hra: number;
    allowances: number;
    deductions: number;
  };
  documents: { name: string; url: string }[];
}

const Profile: React.FC = () => {
  const [profile, setProfile] = useState<ProfileData | null>(null);
  const [editMode, setEditMode] = useState(false);
  const [form, setForm] = useState({ phone: "", address: "" });
  const [file, setFile] = useState<File | null>(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const loadProfile = async () => {
    try {
      const res = await getMyProfileApi();
      setProfile(res.data);
      setForm({ phone: res.data.phone || "", address: res.data.address || "" });
    } catch (err: any) {
      setError(err.response?.data?.message || "Failed to load profile");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProfile();
  }, []);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files?.[0]) setFile(e.target.files[0]);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setMessage("");
    setError("");
    try {
      const formData = new FormData();
      formData.append("phone", form.phone);
      formData.append("address", form.address);
      if (file) formData.append("profilePicture", file);

      await updateMyProfileApi(formData);
      setMessage("Profile updated successfully");
      setEditMode(false);
      await loadProfile();
    } catch (err: any) {
      setError(err.response?.data?.message || "Failed to update profile");
    }
  };

  return (
    <>
      <Navbar />
      <div className="page-container">
        <h1>My Profile</h1>
        {loading && <p>Loading profile...</p>}
        {error && <div className="alert alert-error">{error}</div>}
        {message && <div className="alert alert-success">{message}</div>}

        {profile && !editMode && (
          <div className="profile-view">
            <img
              className="profile-avatar"
              src={
                profile.profilePicture
                  ? `${import.meta.env.VITE_API_BASE_URL?.replace("/api", "")}${profile.profilePicture}`
                  : "https://via.placeholder.com/120?text=Photo"
              }
              alt="Profile"
            />
            <div className="profile-grid">
              <div>
                <label>Employee ID</label>
                <p>{profile.employeeId}</p>
              </div>
              <div>
                <label>Name</label>
                <p>{profile.name}</p>
              </div>
              <div>
                <label>Email</label>
                <p>{profile.email}</p>
              </div>
              <div>
                <label>Phone</label>
                <p>{profile.phone || "—"}</p>
              </div>
              <div>
                <label>Address</label>
                <p>{profile.address || "—"}</p>
              </div>
              <div>
                <label>Department</label>
                <p>{profile.department || "—"}</p>
              </div>
              <div>
                <label>Designation</label>
                <p>{profile.designation || "—"}</p>
              </div>
            </div>

            <h2>Salary Structure (read-only)</h2>
            <div className="profile-grid">
              <div>
                <label>Basic</label>
                <p>₹{profile.salary?.basic ?? 0}</p>
              </div>
              <div>
                <label>HRA</label>
                <p>₹{profile.salary?.hra ?? 0}</p>
              </div>
              <div>
                <label>Allowances</label>
                <p>₹{profile.salary?.allowances ?? 0}</p>
              </div>
              <div>
                <label>Deductions</label>
                <p>₹{profile.salary?.deductions ?? 0}</p>
              </div>
            </div>

            <button onClick={() => setEditMode(true)}>Edit Profile</button>
          </div>
        )}

        {profile && editMode && (
          <form className="profile-edit" onSubmit={handleSave}>
            <label>Phone</label>
            <input name="phone" value={form.phone} onChange={handleChange} />

            <label>Address</label>
            <input name="address" value={form.address} onChange={handleChange} />

            <label>Profile Picture</label>
            <input type="file" accept="image/*" onChange={handleFileChange} />

            <div className="form-actions">
              <button type="submit">Save Changes</button>
              <button type="button" className="btn-secondary" onClick={() => setEditMode(false)}>
                Cancel
              </button>
            </div>
          </form>
        )}
      </div>
    </>
  );
};

export default Profile;
