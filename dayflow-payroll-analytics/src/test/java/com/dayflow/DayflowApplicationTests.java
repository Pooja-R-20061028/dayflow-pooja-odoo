package com.dayflow;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class DayflowApplicationTests {

    @Test
    void contextLoads() {
        // Verifies the Spring context (controllers, services, security config)
        // wires up correctly. Requires a reachable MySQL instance per
        // application.properties.
    }
}
