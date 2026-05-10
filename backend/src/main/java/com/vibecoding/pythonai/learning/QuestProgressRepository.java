package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.user.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface QuestProgressRepository extends JpaRepository<QuestProgress, Long> {
    Optional<QuestProgress> findByUserAndQuest(User user, Quest quest);

    List<QuestProgress> findByUser(User user);

    long countByUserAndStatus(User user, QuestStatus status);

    long countByUserAndStarsGreaterThanEqual(User user, int stars);
}
