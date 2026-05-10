package com.vibecoding.pythonai.profile;

import java.time.Instant;
import java.util.List;

public record LearningProfileDto(
        String levelSummary,
        List<String> strengths,
        List<String> weaknesses,
        List<String> recentTopics,
        List<String> suggestedNextSteps,
        Instant updatedAt
) {
}
