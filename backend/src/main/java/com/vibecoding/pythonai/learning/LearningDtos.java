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

    public record QuestionAccuracyDto(
            Long questId,
            String questCode,
            String questTitle,
            String moduleTitle,
            String concept,
            int submittedStudents,
            int passedStudents,
            long totalSubmissions,
            long failedSubmissions,
            int notSubmittedStudents,
            double accuracyRate
    ) {
    }

    public record FrequentErrorDto(
            String errorType,
            String message,
            String concept,
            String questTitle,
            long count,
            Instant latestAt
    ) {
    }

    public record TeachingSuggestionDto(
            String priority,
            String title,
            String reason,
            String nextStep,
            Long questId,
            String concept
    ) {
    }

    public record TeacherDashboardResponse(
            long studentCount,
            int totalQuests,
            long activeToday,
            double averageAccuracy,
            List<QuestionAccuracyDto> questionAccuracy,
            List<FrequentErrorDto> frequentErrors,
            List<TeachingSuggestionDto> teachingSuggestions
    ) {
    }

    public record GrowthLevelDto(
            int level,
            String title,
            int currentXp,
            int currentLevelXp,
            int nextLevelXp,
            int progressPercent
    ) {
    }

    public record StudentTaskDto(
            String type,
            String title,
            String description,
            String actionText,
            String targetPath,
            String priority,
            int estimatedMinutes
    ) {
    }

    public record WeakConceptDto(
            String concept,
            long mistakeCount,
            long masteredCount,
            int masteryRate,
            Instant latestAt,
            String reason,
            String nextStep,
            String targetPath
    ) {
    }

    public record LearningActivityDto(
            Long id,
            Long questId,
            String questTitle,
            String concept,
            boolean passed,
            long durationMs,
            String message,
            Instant createdAt
    ) {
    }

    public record LearningDayDto(
            String date,
            int completedQuests,
            int submissions,
            boolean goalMet,
            String summary
    ) {
    }

    public record LearningRecommendationDto(
            String type,
            String title,
            String reason,
            String targetPath,
            int estimatedMinutes,
            String priority
    ) {
    }

    public record StudentDashboardResponse(
            String username,
            GrowthLevelDto growth,
            int totalQuests,
            int completedQuests,
            int totalStars,
            int earnedBadges,
            int streakDays,
            int todaySubmissions,
            int todayCompletedQuests,
            int progressPercent,
            StudentTaskDto todayTask,
            List<LearningRecommendationDto> recommendations,
            List<WeakConceptDto> weakConcepts,
            List<LearningActivityDto> recentActivities,
            List<AchievementDto> badgePreview
    ) {
    }

    public record GrowthProfileDto(
            String username,
            GrowthLevelDto growth,
            int totalStars,
            int completedQuests,
            int totalQuests,
            int streakDays,
            XpBreakdownDto xpBreakdown,
            List<MilestoneDto> nextMilestones,
            List<BadgeGroupDto> badgeGroups,
            WeeklyGoalDto weeklyGoal,
            List<AchievementDto> achievements,
            List<ModuleDto> modules,
            List<LearningDayDto> learningDays
    ) {
    }

    public record MistakeBookDto(
            MistakeSummaryDto summary,
            List<MistakeBucketDto> reviewBuckets,
            List<WeakConceptDto> weakConcepts,
            List<MistakeItemDto> mistakes
    ) {
    }

    public record MistakeItemDto(
            Long submissionId,
            Long questId,
            String questTitle,
            String concept,
            String errorType,
            String message,
            String reviewStatus,
            int retryCount,
            Instant lastRetryAt,
            Instant masteredAt,
            String code,
            String output,
            String errorMessage,
            String diagnosis,
            String nextStep,
            boolean canMarkMastered,
            String retryPath,
            Instant createdAt
    ) {
    }

    public record RetryMistakeResponse(
            Long questId,
            String questTitle,
            String retryPath,
            String errorSummary,
            MistakeItemDto mistake
    ) {
    }

    public record XpBreakdownDto(
            int questXp,
            int starXp,
            int badgeXp,
            int streakXp,
            int totalXp
    ) {
    }

    public record MilestoneDto(
            String type,
            String title,
            String description,
            String targetPath,
            int rewardXp,
            int progressPercent
    ) {
    }

    public record BadgeGroupDto(
            String status,
            String title,
            List<AchievementDto> badges
    ) {
    }

    public record WeeklyGoalDto(
            int targetCompletedQuests,
            int completedThisWeek,
            int progressPercent,
            String status,
            String message
    ) {
    }

    public record MistakeSummaryDto(
            long pendingCount,
            long retriedCount,
            long masteredCount,
            long todaySuggestedCount,
            String topConcept,
            int masteryRate
    ) {
    }

    public record MistakeBucketDto(
            String status,
            String title,
            String description,
            List<MistakeItemDto> items
    ) {
    }
}
