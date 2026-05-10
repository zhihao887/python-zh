package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.user.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface CodeSubmissionRepository extends JpaRepository<CodeSubmission, Long> {
    List<CodeSubmission> findTop10ByOrderByCreatedAtDesc();

    List<CodeSubmission> findTop12ByUserOrderByCreatedAtDesc(User user);

    long countByUser(User user);
}
