package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.user.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface TeacherExerciseBatchRepository extends JpaRepository<TeacherExerciseBatch, Long> {
    List<TeacherExerciseBatch> findTop20ByTeacherOrderByUpdatedAtDesc(User teacher);
}
