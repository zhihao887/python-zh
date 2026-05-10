package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.learning.LearningDtos.HintRequest;
import com.vibecoding.pythonai.learning.LearningDtos.HintResponse;
import com.vibecoding.pythonai.learning.LearningDtos.LearningHomeResponse;
import com.vibecoding.pythonai.learning.LearningDtos.ModuleDto;
import com.vibecoding.pythonai.learning.LearningDtos.QuestDetailDto;
import com.vibecoding.pythonai.learning.LearningDtos.SubmissionRequest;
import com.vibecoding.pythonai.learning.LearningDtos.SubmissionResponse;
import com.vibecoding.pythonai.security.AuthenticatedUser;
import jakarta.validation.Valid;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/learning")
public class LearningController {
    private final LearningService learningService;

    public LearningController(LearningService learningService) {
        this.learningService = learningService;
    }

    @GetMapping("/home")
    LearningHomeResponse home(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return learningService.getHome(currentUser.id());
    }

    @GetMapping("/modules")
    List<ModuleDto> modules(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return learningService.getModules(currentUser.id());
    }

    @GetMapping("/quests/{questId}")
    QuestDetailDto quest(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long questId
    ) {
        return learningService.getQuest(currentUser.id(), questId);
    }

    @PostMapping("/quests/{questId}/submissions")
    SubmissionResponse submit(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long questId,
            @Valid @RequestBody SubmissionRequest request
    ) {
        return learningService.submit(currentUser.id(), questId, request);
    }

    @PostMapping("/quests/{questId}/hint")
    HintResponse hint(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long questId,
            @Valid @RequestBody HintRequest request
    ) {
        return learningService.hint(currentUser.id(), questId, request);
    }
}
