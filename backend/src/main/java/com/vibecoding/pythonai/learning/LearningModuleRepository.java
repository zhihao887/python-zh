package com.vibecoding.pythonai.learning;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface LearningModuleRepository extends JpaRepository<LearningModule, Long> {
    boolean existsByCode(String code);

    Optional<LearningModule> findByCode(String code);

    List<LearningModule> findAllByOrderByDisplayOrderAsc();
}
