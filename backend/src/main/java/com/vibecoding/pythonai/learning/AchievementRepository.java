package com.vibecoding.pythonai.learning;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface AchievementRepository extends JpaRepository<Achievement, Long> {
    boolean existsByCode(String code);

    Optional<Achievement> findByCode(String code);
}
