package com.dayflow.service;

import com.dayflow.dto.AnalyticsSummaryDTO;
import com.dayflow.model.AttendanceRecord;
import com.dayflow.model.Employee;
import com.dayflow.model.LeaveRequest;
import com.dayflow.model.Payslip;
import com.dayflow.repository.AttendanceRepository;
import com.dayflow.repository.EmployeeRepository;
import com.dayflow.repository.LeaveRequestRepository;
import com.dayflow.repository.PayslipRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.format.TextStyle;
import java.util.*;
import java.util.stream.Collectors;

/**
 * Reports & analytics dashboard (3.7): headcount, attendance rate, leave
 * breakdown, payroll cost trend. Pulls from Employee/Attendance/Leave/Payslip
 * repositories and pre-aggregates everything into one DTO for the view.
 */
@Service
@RequiredArgsConstructor
public class AnalyticsService {

    private final EmployeeRepository employeeRepository;
    private final AttendanceRepository attendanceRepository;
    private final LeaveRequestRepository leaveRequestRepository;
    private final PayslipRepository payslipRepository;

    public AnalyticsSummaryDTO buildSummary() {
        List<Employee> employees = employeeRepository.findAll();

        Map<String, Long> headcountByDept = employees.stream()
                .collect(Collectors.groupingBy(
                        e -> Optional.ofNullable(e.getDepartment()).orElse("Unassigned"),
                        Collectors.counting()));

        Map<String, Double> attendanceRateByDept = attendanceRateByDepartment(employees);
        Map<String, Long> leaveBreakdown = leaveTypeBreakdown();
        double approvalRate = leaveApprovalRate();
        Map<String, Double> monthlyPayrollCost = monthlyPayrollCost();
        List<String> topAbsentDepartments = attendanceRateByDept.entrySet().stream()
                .sorted(Map.Entry.comparingByValue())
                .limit(3)
                .map(Map.Entry::getKey)
                .collect(Collectors.toList());

        return new AnalyticsSummaryDTO(
                employees.size(),
                headcountByDept,
                attendanceRateByDept,
                leaveBreakdown,
                approvalRate,
                monthlyPayrollCost,
                topAbsentDepartments
        );
    }

    private Map<String, Double> attendanceRateByDepartment(List<Employee> employees) {
        LocalDate start = LocalDate.now().minusDays(30);
        LocalDate end = LocalDate.now();
        List<AttendanceRecord> records = attendanceRepository.findByDateBetween(start, end);

        Map<Long, Employee> byId = employees.stream()
                .collect(Collectors.toMap(Employee::getId, e -> e));

        Map<String, long[]> presentTotal = new HashMap<>(); // dept -> [presentCount, totalCount]
        for (AttendanceRecord r : records) {
            Employee emp = byId.get(r.getEmployee().getId());
            if (emp == null) continue;
            String dept = Optional.ofNullable(emp.getDepartment()).orElse("Unassigned");
            long[] tally = presentTotal.computeIfAbsent(dept, d -> new long[2]);
            tally[1]++;
            if (r.getStatus() == AttendanceRecord.Status.PRESENT) tally[0]++;
        }

        Map<String, Double> rates = new LinkedHashMap<>();
        for (Map.Entry<String, long[]> entry : presentTotal.entrySet()) {
            long present = entry.getValue()[0];
            long total = entry.getValue()[1];
            rates.put(entry.getKey(), total == 0 ? 0.0 : Math.round((present * 1000.0 / total)) / 10.0);
        }
        return rates;
    }

    private Map<String, Long> leaveTypeBreakdown() {
        return leaveRequestRepository.findAll().stream()
                .collect(Collectors.groupingBy(lr -> lr.getLeaveType().name(), Collectors.counting()));
    }

    private double leaveApprovalRate() {
        List<LeaveRequest> all = leaveRequestRepository.findAll();
        long decided = all.stream().filter(lr -> lr.getStatus() != LeaveRequest.Status.PENDING).count();
        long approved = all.stream().filter(lr -> lr.getStatus() == LeaveRequest.Status.APPROVED).count();
        if (decided == 0) return 0.0;
        return Math.round((approved * 1000.0 / decided)) / 10.0;
    }

    private Map<String, Double> monthlyPayrollCost() {
        List<Payslip> payslips = payslipRepository.findAll();
        Map<String, Double> byMonth = new LinkedHashMap<>();

        LocalDate cursor = LocalDate.now().minusMonths(5).withDayOfMonth(1);
        for (int i = 0; i < 6; i++) {
            String label = cursor.getMonth().getDisplayName(TextStyle.SHORT, Locale.ENGLISH) + " " + cursor.getYear();
            int month = cursor.getMonthValue();
            int year = cursor.getYear();
            double total = payslips.stream()
                    .filter(p -> p.getMonth() == month && p.getYear() == year)
                    .mapToDouble(p -> p.getNetPay() == null ? 0.0 : p.getNetPay().doubleValue())
                    .sum();
            byMonth.put(label, total);
            cursor = cursor.plusMonths(1);
        }
        return byMonth;
    }
}
