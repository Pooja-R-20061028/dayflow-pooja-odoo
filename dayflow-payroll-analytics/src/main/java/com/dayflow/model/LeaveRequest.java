package com.dayflow.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;

/**
 * STUB source data for Analytics. The real Leave & Time-Off module (3.5)
 * owns the apply/approve workflow — this just holds enough rows so the
 * Analytics dashboard can chart leave-type breakdown and approval rates.
 */
@Entity
@Table(name = "leave_requests")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class LeaveRequest {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne
    @JoinColumn(name = "employee_id", nullable = false)
    private Employee employee;

    @Enumerated(EnumType.STRING)
    private LeaveType leaveType;

    private LocalDate startDate;
    private LocalDate endDate;

    @Enumerated(EnumType.STRING)
    private Status status;

    public enum LeaveType { PAID, SICK, UNPAID }
    public enum Status { PENDING, APPROVED, REJECTED }
}
