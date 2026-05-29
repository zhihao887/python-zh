package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.learning.LearningDtos.GrowthProfileDto;
import com.vibecoding.pythonai.learning.LearningDtos.LearningRecommendationDto;
import com.vibecoding.pythonai.learning.LearningDtos.MistakeBookDto;
import com.vibecoding.pythonai.learning.LearningDtos.RetryMistakeResponse;
import com.vibecoding.pythonai.learning.LearningDtos.StudentDashboardResponse;
import com.vibecoding.pythonai.security.AuthenticatedUser;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/student")
public class StudentExperienceController {
    private final LearningService learningService;

    public StudentExperienceController(LearningService learningService) {
        this.learningService = learningService;
    }

    @GetMapping("/dashboard")
    StudentDashboardResponse dashboard(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return learningService.studentDashboard(currentUser.id());
    }

    @GetMapping("/growth")
    GrowthProfileDto growth(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return learningService.studentGrowth(currentUser.id());
    }

    @GetMapping("/mistakes")
    MistakeBookDto mistakes(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return learningService.studentMistakes(currentUser.id());
    }

    @PostMapping("/mistakes/{submissionId}/retry")
    RetryMistakeResponse retryMistake(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long submissionId
    ) {
        return learningService.retryMistake(currentUser.id(), submissionId);
    }

    @GetMapping("/recommendations")
    List<LearningRecommendationDto> recommendations(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return learningService.studentRecommendations(currentUser.id());
    }
}
