package com.dayflow.controller;

import com.dayflow.model.Employee;
import com.dayflow.repository.EmployeeRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

@Controller
@RequiredArgsConstructor
public class DashboardController {

    private final EmployeeRepository employeeRepository;

    @GetMapping("/login")
    public String login() {
        return "login";
    }

    @GetMapping({"/", "/dashboard"})
    public String dashboard(Authentication auth, Model model) {
        boolean isAdmin = auth.getAuthorities().stream()
                .map(GrantedAuthority::getAuthority)
                .anyMatch("ROLE_ADMIN"::equals);

        Employee employee = employeeRepository.findByEmail(auth.getName()).orElse(null);
        model.addAttribute("employee", employee);
        model.addAttribute("isAdmin", isAdmin);

        return isAdmin ? "dashboard-admin" : "dashboard-employee";
    }
}
