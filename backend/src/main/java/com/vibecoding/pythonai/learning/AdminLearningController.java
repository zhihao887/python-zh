package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.learning.LearningDtos.AdminLearningOverviewResponse;
import com.vibecoding.pythonai.learning.LearningDtos.StudentLearningDetailResponse;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/admin/learning")
public class AdminLearningController {
    private final LearningService learningService;

    public AdminLearningController(LearningService learningService) {
        this.learningService = learningService;
    }

    @GetMapping("/overview")
    AdminLearningOverviewResponse overview() {
        return learningService.adminOverview();
    }

    @GetMapping("/students/{userId}")
    StudentLearningDetailResponse student(@PathVariable Long userId) {
        return learningService.adminStudentDetail(userId);
    }
}
