package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.user.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface StudentAchievementRepository extends JpaRepository<StudentAchievement, Long> {
    boolean existsByUserAndAchievement(User user, Achievement achievement);

    List<StudentAchievement> findByUserOrderByAwardedAtDesc(User user);
}
