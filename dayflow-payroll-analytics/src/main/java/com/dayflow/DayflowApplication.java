package com.dayflow;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Entry point for the Payroll + Analytics + UI module of Dayflow HRMS.
 *
 * NOTE: This module is built to run STANDALONE for development/demo purposes.
 * The User/Auth model here is a lightweight stub so Payroll & Analytics can be
 * built and tested independently. When merging with the team's full HRMS repo,
 * swap the `model.User` / `AuthController` / `SecurityConfig` pieces for
 * whatever the Sign Up / Sign In (Auth) module owner builds, and keep the
 * `payroll` and `analytics` packages as-is.
 */
@SpringBootApplication
public class DayflowApplication {
    public static void main(String[] args) {
        SpringApplication.run(DayflowApplication.class, args);
    }
}
