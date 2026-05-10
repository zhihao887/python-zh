package com.vibecoding.pythonai.chat;

import com.vibecoding.pythonai.agent.AgentClient;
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
@RequestMapping("/api/chat")
public class ChatController {
    private final AgentClient agentClient;

    public ChatController(AgentClient agentClient) {
        this.agentClient = agentClient;
    }

    @PostMapping
    ChatResponse chat(@AuthenticationPrincipal AuthenticatedUser currentUser, @Valid @RequestBody ChatRequest request) {
        return agentClient.chat(currentUser.id(), request);
    }

    @GetMapping("/sessions")
    List<ChatSessionDto> sessions(@AuthenticationPrincipal AuthenticatedUser currentUser) {
        return agentClient.getSessions(currentUser.id());
    }

    @GetMapping("/sessions/{sessionId}")
    ChatSessionDetailDto session(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable String sessionId
    ) {
        return agentClient.getSession(currentUser.id(), sessionId);
    }
}
