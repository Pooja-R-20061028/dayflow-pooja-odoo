package com.dayflow.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;

/**
 * Minimal Employee record needed by Payroll + Analytics.
 * Full profile fields (documents, profile picture, etc.) belong to the
 * Employee Profile Management module owned by a teammate — this class only
 * carries what Payroll/Analytics need to function.
 */
@Entity
@Table(name = "employees")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Employee {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true, nullable = false)
    private String employeeCode; // e.g. EMP1001

    @Column(nullable = false)
    private String fullName;

    @Column(unique = true, nullable = false)
    private String email;

    private String department;

    private String designation;

    private LocalDate joiningDate;

    @Enumerated(EnumType.STRING)
    private Role role = Role.EMPLOYEE;

    public enum Role {
        EMPLOYEE, ADMIN
    }
}
