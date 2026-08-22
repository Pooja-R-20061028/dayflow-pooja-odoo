package com.dayflow.controller;

import com.dayflow.model.Employee;
import com.dayflow.model.Payslip;
import com.dayflow.model.SalaryStructure;
import com.dayflow.repository.EmployeeRepository;
import com.dayflow.service.PayrollService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

@Controller
@RequestMapping("/payroll")
@RequiredArgsConstructor
public class PayrollController {

    private final PayrollService payrollService;
    private final EmployeeRepository employeeRepository;

    // ---- 3.6.1 Employee Payroll View (read-only) ----

    @GetMapping
    public String myPayroll(Authentication auth, Model model) {
        Employee employee = currentEmployee(auth);
        model.addAttribute("employee", employee);
        model.addAttribute("structure", payrollService.getSalaryStructure(employee.getId()).orElse(null));
        model.addAttribute("payslips", payrollService.getPayslips(employee.getId()));
        return "payroll/view-payslip";
    }

    // ---- 3.6.2 Admin Payroll Control ----

    @GetMapping("/admin")
    public String adminOverview(Model model) {
        List<Employee> employees = employeeRepository.findAll();
        model.addAttribute("employees", employees);
        model.addAttribute("currentYear", LocalDate.now().getYear());
        return "payroll/salary-structure";
    }

    @PostMapping("/admin/structure/{employeeId}")
    public String updateStructure(@PathVariable Long employeeId,
                                   @RequestParam BigDecimal basic,
                                   @RequestParam BigDecimal hra,
                                   @RequestParam BigDecimal allowances,
                                   @RequestParam BigDecimal deductions) {
        payrollService.updateSalaryStructure(employeeId, basic, hra, allowances, deductions);
        return "redirect:/payroll/admin?updated=" + employeeId;
    }

    @GetMapping("/admin/generate")
    public String generateForm(Model model) {
        model.addAttribute("currentMonth", LocalDate.now().getMonthValue());
        model.addAttribute("currentYear", LocalDate.now().getYear());
        return "payroll/generate-payslip";
    }

    @PostMapping("/admin/generate")
    public String generate(@RequestParam int month, @RequestParam int year, Model model) {
        int count = payrollService.generatePayslipsForAll(month, year);
        List<Payslip> generated = payrollService.getAllPayslipsForMonth(month, year);
        model.addAttribute("count", count);
        model.addAttribute("month", month);
        model.addAttribute("year", year);
        model.addAttribute("payslips", generated);
        return "payroll/generate-payslip";
    }

    private Employee currentEmployee(Authentication auth) {
        return employeeRepository.findByEmail(auth.getName())
                .orElseThrow(() -> new IllegalStateException("Logged-in user has no linked employee record"));
    }
}
