import axiosClient from "./axiosClient";

export interface SignupPayload {
  employeeId: string;
  name: string;
  email: string;
  password: string;
  role?: "employee" | "admin";
}

export interface SigninPayload {
  email: string;
  password: string;
}

export const signupApi = (data: SignupPayload) =>
  axiosClient.post("/auth/signup", data);

export const signinApi = (data: SigninPayload) =>
  axiosClient.post("/auth/signin", data);

export const verifyEmailApi = (token: string) =>
  axiosClient.get(`/auth/verify-email/${token}`);
