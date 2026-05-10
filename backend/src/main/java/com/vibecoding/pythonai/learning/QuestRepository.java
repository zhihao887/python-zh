package com.vibecoding.pythonai.learning;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;
import java.util.Optional;

public interface QuestRepository extends JpaRepository<Quest, Long> {
    boolean existsByCode(String code);

    Optional<Quest> findByCode(String code);

    @Query("select q from Quest q join fetch q.module m order by m.displayOrder asc, q.displayOrder asc")
    List<Quest> findAllOrdered();

    List<Quest> findByModuleOrderByDisplayOrderAsc(LearningModule module);
}
