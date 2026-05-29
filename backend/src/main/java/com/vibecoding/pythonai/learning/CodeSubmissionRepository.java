package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.user.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface CodeSubmissionRepository extends JpaRepository<CodeSubmission, Long> {
    List<CodeSubmission> findTop10ByOrderByCreatedAtDesc();

    List<CodeSubmission> findTop12ByUserOrderByCreatedAtDesc(User user);

    List<CodeSubmission> findByUserOrderByCreatedAtDesc(User user);

    Optional<CodeSubmission> findByIdAndUser(Long id, User user);

    long countByUser(User user);
}
