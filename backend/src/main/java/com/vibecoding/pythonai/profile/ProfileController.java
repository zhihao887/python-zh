package com.vibecoding.pythonai.profile;

import com.vibecoding.pythonai.agent.AgentClient;
import com.vibecoding.pythonai.security.AuthenticatedUser;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/profile")
public class ProfileController {
    private final AgentClient agentClient;

    public ProfileController(AgentClient agentClient) {
        this.agentClient = agentClient;
    }

    @GetMapping("/me")
    LearningProfileDto me(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return agentClient.getProfile(currentUser.id());
    }
}
