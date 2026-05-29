package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.learning.LearningDtos.TeacherDashboardResponse;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseBatchDto;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseBatchSummaryDto;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseGenerationRequest;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseItemDto;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseItemUpdateRequest;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExercisePublishRequest;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExercisePublishResponse;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.TeacherModuleOptionDto;
import com.vibecoding.pythonai.security.AuthenticatedUser;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/teacher")
public class TeacherLearningController {
    private final LearningService learningService;
    private final TeacherExerciseService teacherExerciseService;

    public TeacherLearningController(LearningService learningService, TeacherExerciseService teacherExerciseService) {
        this.learningService = learningService;
        this.teacherExerciseService = teacherExerciseService;
    }

    @GetMapping("/dashboard")
    TeacherDashboardResponse dashboard() {
        return learningService.teacherDashboard();
    }

    @GetMapping("/exercise-generations")
    List<ExerciseBatchSummaryDto> exerciseGenerations(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return teacherExerciseService.listBatches(currentUser.id());
    }

    @PostMapping("/exercise-generations")
    ExerciseBatchDto generateExercises(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @Valid @RequestBody ExerciseGenerationRequest request
    ) {
        return teacherExerciseService.generate(currentUser.id(), request);
    }

    @GetMapping("/exercise-generations/{batchId}")
    ExerciseBatchDto exerciseGeneration(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long batchId
    ) {
        return teacherExerciseService.getBatch(currentUser.id(), batchId);
    }

    @PatchMapping("/exercise-items/{itemId}")
    ExerciseItemDto updateExerciseItem(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long itemId,
            @Valid @RequestBody ExerciseItemUpdateRequest request
    ) {
        return teacherExerciseService.updateItem(currentUser.id(), itemId, request);
    }

    @PostMapping("/exercise-items/{itemId}/publish")
    ExercisePublishResponse publishExerciseItem(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long itemId,
            @Valid @RequestBody ExercisePublishRequest request
    ) {
        return teacherExerciseService.publish(currentUser.id(), itemId, request);
    }

    @GetMapping("/learning-modules")
    List<TeacherModuleOptionDto> learningModules() {
        return teacherExerciseService.moduleOptions();
    }
}
