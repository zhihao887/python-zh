package com.vibecoding.pythonai.learning;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface TeacherExerciseItemRepository extends JpaRepository<TeacherExerciseItem, Long> {
    List<TeacherExerciseItem> findByBatchOrderByDisplayOrderAsc(TeacherExerciseBatch batch);

    long countByBatch(TeacherExerciseBatch batch);

    long countByBatchAndPublishedQuestIsNotNull(TeacherExerciseBatch batch);
}
