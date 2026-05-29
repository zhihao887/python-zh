package com.vibecoding.pythonai.learning;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.time.Instant;
import java.util.List;

public final class TeacherExerciseDtos {
    private TeacherExerciseDtos() {
    }

    public record ExerciseGenerationRequest(
            @NotBlank @Size(max = 120) String knowledgePoint,
            @NotEmpty List<@Size(max = 40) String> questionTypes,
            @NotBlank @Size(max = 40) String difficulty,
            @Min(1) @Max(10) int quantity,
            @NotBlank @Size(max = 120) String usageScenario
    ) {
    }

    public record ExerciseBatchSummaryDto(
            Long id,
            String knowledgePoint,
            List<String> questionTypes,
            String difficulty,
            int quantity,
            String usageScenario,
            String source,
            long itemCount,
            long publishedCount,
            Instant createdAt,
            Instant updatedAt
    ) {
    }

    public record ExerciseBatchDto(
            Long id,
            String teacherName,
            String knowledgePoint,
            List<String> questionTypes,
            String difficulty,
            int quantity,
            String usageScenario,
            String source,
            List<ExerciseItemDto> items,
            Instant createdAt,
            Instant updatedAt
    ) {
    }

    public record ExerciseItemDto(
            Long id,
            Long batchId,
            int displayOrder,
            String questionType,
            String title,
            String prompt,
            List<String> options,
            String answer,
            String analysis,
            String hint,
            List<String> commonMistakes,
            String starterCode,
            String referenceCode,
            List<TestCaseDto> testCases,
            String expectedOutput,
            boolean publishable,
            Long publishedQuestId,
            Instant publishedAt,
            Instant createdAt,
            Instant updatedAt
    ) {
    }

    public record ExerciseItemUpdateRequest(
            @NotBlank @Size(max = 40) String questionType,
            @NotBlank @Size(max = 160) String title,
            @NotBlank @Size(max = 6000) String prompt,
            List<@Size(max = 600) String> options,
            @NotBlank @Size(max = 6000) String answer,
            @NotBlank @Size(max = 6000) String analysis,
            @NotBlank @Size(max = 2000) String hint,
            List<@Size(max = 600) String> commonMistakes,
            @Size(max = 20000) String starterCode,
            @Size(max = 20000) String referenceCode,
            List<TestCaseDto> testCases,
            @Size(max = 12000) String expectedOutput
    ) {
    }

    public record ExercisePublishRequest(
            @NotNull Long moduleId
    ) {
    }

    public record ExercisePublishResponse(
            Long questId,
            String questCode,
            String questTitle,
            boolean alreadyPublished
    ) {
    }

    public record TeacherModuleOptionDto(
            Long id,
            String code,
            String title
    ) {
    }

    public record TestCaseDto(
            @Size(max = 1000) String input,
            @Size(max = 1000) String expectedOutput,
            @Size(max = 1000) String description
    ) {
    }
}
