import axiosClient from "./axiosClient";

export const getMyProfileApi = () => axiosClient.get("/profile/me");

export const updateMyProfileApi = (formData: FormData) =>
  axiosClient.put("/profile/me", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

export const getDashboardApi = () => axiosClient.get("/dashboard");
