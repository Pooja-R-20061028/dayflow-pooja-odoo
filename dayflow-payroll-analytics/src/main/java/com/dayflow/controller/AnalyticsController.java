package com.dayflow.controller;

import com.dayflow.service.AnalyticsService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

/**
 * Analytics & reports dashboard (3.7) — department headcount, attendance
 * rate, leave breakdown, payroll cost trend. Available to any authenticated
 * user; charts render via Chart.js in analytics/dashboard.html.
 */
@Controller
@RequestMapping("/analytics")
@RequiredArgsConstructor
public class AnalyticsController {

    private final AnalyticsService analyticsService;

    @GetMapping
    public String dashboard(Model model) {
        model.addAttribute("summary", analyticsService.buildSummary());
        return "analytics/dashboard";
    }
}
