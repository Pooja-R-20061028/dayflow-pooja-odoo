package com.dayflow.repository;

import com.dayflow.model.AttendanceRecord;
import org.springframework.data.jpa.repository.JpaRepository;

import java.time.LocalDate;
import java.util.List;

public interface AttendanceRepository extends JpaRepository<AttendanceRecord, Long> {
    List<AttendanceRecord> findByDateBetween(LocalDate start, LocalDate end);
    List<AttendanceRecord> findByEmployeeIdAndDateBetween(Long employeeId, LocalDate start, LocalDate end);
}
