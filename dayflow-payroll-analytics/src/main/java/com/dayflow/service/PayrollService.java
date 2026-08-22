package com.dayflow.service;

import com.dayflow.dto.PayslipDTO;
import com.dayflow.model.Employee;
import com.dayflow.model.Payslip;
import com.dayflow.model.SalaryStructure;
import com.dayflow.repository.EmployeeRepository;
import com.dayflow.repository.PayslipRepository;
import com.dayflow.repository.SalaryStructureRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class PayrollService {

    private final EmployeeRepository employeeRepository;
    private final SalaryStructureRepository salaryStructureRepository;
    private final PayslipRepository payslipRepository;

    // ---- 3.6.1 Employee Payroll View (read-only) ----

    public Optional<SalaryStructure> getSalaryStructure(Long employeeId) {
        return salaryStructureRepository.findByEmployeeId(employeeId);
    }

    public List<Payslip> getPayslips(Long employeeId) {
        return payslipRepository.findByEmployeeIdOrderByYearDescMonthDesc(employeeId);
    }

    // ---- 3.6.2 Admin Payroll Control ----

    @Transactional
    public SalaryStructure updateSalaryStructure(Long employeeId, BigDecimal basic, BigDecimal hra,
                                                   BigDecimal allowances, BigDecimal deductions) {
        Employee employee = employeeRepository.findById(employeeId)
                .orElseThrow(() -> new IllegalArgumentException("Employee not found: " + employeeId));

        SalaryStructure structure = salaryStructureRepository.findByEmployeeId(employeeId)
                .orElseGet(() -> {
                    SalaryStructure s = new SalaryStructure();
                    s.setEmployee(employee);
                    return s;
                });

        structure.setBasic(basic);
        structure.setHra(hra);
        structure.setAllowances(allowances);
        structure.setDeductions(deductions);

        return salaryStructureRepository.save(structure);
    }

    /**
     * Generates (or regenerates) a payslip for one employee for a given month/year
     * from their current salary structure. Ensures payroll accuracy by always
     * snapshotting from the latest structure at generation time.
     */
    @Transactional
    public Payslip generatePayslip(Long employeeId, int month, int year) {
        Employee employee = employeeRepository.findById(employeeId)
                .orElseThrow(() -> new IllegalArgumentException("Employee not found: " + employeeId));

        SalaryStructure structure = salaryStructureRepository.findByEmployeeId(employeeId)
                .orElseThrow(() -> new IllegalStateException("No salary structure set for employee " + employeeId));

        Payslip payslip = payslipRepository.findByEmployeeIdAndMonthAndYear(employeeId, month, year)
                .orElseGet(Payslip::new);

        payslip.setEmployee(employee);
        payslip.setMonth(month);
        payslip.setYear(year);
        payslip.setBasic(structure.getBasic());
        payslip.setHra(structure.getHra());
        payslip.setAllowances(structure.getAllowances());
        payslip.setDeductions(structure.getDeductions());
        payslip.setNetPay(structure.getNet());

        return payslipRepository.save(payslip);
    }

    /** Bulk-generate payslips for every employee that has a salary structure. */
    @Transactional
    public int generatePayslipsForAll(int month, int year) {
        List<Employee> employees = employeeRepository.findAll();
        int count = 0;
        for (Employee e : employees) {
            if (salaryStructureRepository.findByEmployeeId(e.getId()).isPresent()) {
                generatePayslip(e.getId(), month, year);
                count++;
            }
        }
        return count;
    }

    public List<Payslip> getAllPayslipsForMonth(int month, int year) {
        return payslipRepository.findByMonthAndYear(month, year);
    }

    public PayslipDTO toDTO(Payslip p) {
        return new PayslipDTO(
                p.getEmployee().getFullName(),
                p.getEmployee().getEmployeeCode(),
                p.getMonth(),
                p.getYear(),
                p.getBasic(),
                p.getHra(),
                p.getAllowances(),
                p.getDeductions(),
                p.getNetPay()
        );
    }
}
