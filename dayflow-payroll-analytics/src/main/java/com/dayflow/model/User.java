package com.dayflow.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * STUB login account, one-to-one with an Employee.
 *
 * This exists only so the Payroll/Analytics module has something to log in
 * as (role-based access control needs a principal). Replace with the real
 * Auth module's User entity (Sign Up / Sign In, email verification, password
 * rules) when integrating with the team repo — just keep the `employee` and
 * `role` linkage the same.
 */
@Entity
@Table(name = "app_users")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true, nullable = false)
    private String username; // email

    @Column(nullable = false)
    private String password; // BCrypt encoded

    @Enumerated(EnumType.STRING)
    private Employee.Role role;

    @OneToOne
    @JoinColumn(name = "employee_id")
    private Employee employee;
}
