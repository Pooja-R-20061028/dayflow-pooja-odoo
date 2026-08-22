package com.dayflow.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

/**
 * Everything the Analytics dashboard view needs, pre-aggregated so the
 * Thymeleaf/Chart.js layer stays dumb and just renders the numbers.
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class AnalyticsSummaryDTO {
    private long totalEmployees;
    private Map<String, Long> headcountByDepartment;
    private Map<String, Double> attendanceRateByDepartment; // % present, last 30 days
    private Map<String, Long> leaveTypeBreakdown;            // PAID / SICK / UNPAID counts
    private double leaveApprovalRate;                        // % approved of total decided
    private Map<String, Double> monthlyPayrollCost;           // last 6 months, "MMM yyyy" -> total net pay
    private List<String> topAbsentDepartments;
}
