package com.vibecoding.pythonai.learning;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

import java.time.Instant;
import java.util.List;

public final class LearningDtos {
    private LearningDtos() {
    }

    public record AchievementDto(
            Long id,
            String code,
            String title,
            String description,
            String iconName,
            String color,
            Instant awardedAt
    ) {
    }

    public record QuestSummaryDto(
            Long id,
            String code,
            String title,
            String concept,
            QuestStatus status,
            int stars,
            int attempts,
            int hintsUsed,
            int xpReward
    ) {
    }

    public record ModuleDto(
            Long id,
            String code,
            String title,
            String summary,
            String accentColor,
            int completedQuests,
            int totalQuests,
            List<QuestSummaryDto> quests
    ) {
    }

    public record LearningHomeResponse(
            String username,
            int totalQuests,
            int completedQuests,
            int totalStars,
            int earnedBadges,
            QuestSummaryDto recommendedQuest,
            List<AchievementDto> achievements,
            List<ModuleDto> modules
    ) {
    }

    public record QuestDetailDto(
            Long id,
            String moduleCode,
            String moduleTitle,
            String code,
            String title,
            String story,
            String objective,
            String concept,
            String starterCode,
            String expectedOutput,
            ValidationType validationType,
            String assertScript,
            QuestStatus status,
            int stars,
            int attempts,
            int hintsUsed,
            int xpReward,
            String successMessage
    ) {
    }

    public record SubmissionRequest(
            @NotBlank @Size(max = 20000) String code,
            @Size(max = 12000) String output,
            @Size(max = 12000) String errorMessage,
            Long durationMs,
            Boolean clientPassed
    ) {
    }

    public record SubmissionResponse(
            Long submissionId,
            boolean passed,
            QuestStatus status,
            int stars,
            int attempts,
            int hintsUsed,
            String validationMessage,
            List<Long> unlockedQuestIds,
            List<AchievementDto> awardedAchievements
    ) {
    }

    public record HintRequest(
            @Size(max = 20000) String code,
            @Size(max = 12000) String output,
            @Size(max = 12000) String errorMessage
    ) {
    }

    public record HintResponse(
            String title,
            String hint,
            String nextStep,
            int level,
            boolean aiGenerated,
            int hintsUsed
    ) {
    }

    public record RecentSubmissionDto(
            Long id,
            Long userId,
            String username,
            Long questId,
            String questTitle,
            boolean passed,
            long durationMs,
            String validationMessage,
            Instant createdAt
    ) {
    }

    public record StudentLearningSummary(
            Long userId,
            String username,
            int completedQuests,
            int totalQuests,
            int totalStars,
            int earnedBadges,
            Instant lastActivityAt
    ) {
    }

    public record AdminLearningOverviewResponse(
            long studentCount,
            int totalQuests,
            long activeToday,
            double averageCompletedQuests,
            List<String> weakConcepts,
            List<StudentLearningSummary> students,
            List<RecentSubmissionDto> recentSubmissions
    ) {
    }

    public record StudentLearningDetailResponse(
            StudentLearningSummary summary,
            List<ModuleDto> modules,
            List<AchievementDto> achievements,
            List<RecentSubmissionDto> recentSubmissions
    ) {
    }
}
