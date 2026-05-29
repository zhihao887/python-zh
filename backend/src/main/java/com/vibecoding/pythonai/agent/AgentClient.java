package com.vibecoding.pythonai.agent;

import com.vibecoding.pythonai.chat.ChatRequest;
import com.vibecoding.pythonai.chat.ChatResponse;
import com.vibecoding.pythonai.chat.ChatSessionDetailDto;
import com.vibecoding.pythonai.chat.ChatSessionDto;
import com.vibecoding.pythonai.profile.LearningProfileDto;

import java.util.List;
///1234665
public interface AgentClient {
    ChatResponse chat(Long userId, ChatRequest request);

    String generateExercises(Long userId, String prompt);

    List<ChatSessionDto> getSessions(Long userId);

    ChatSessionDetailDto getSession(Long userId, String sessionId);

    LearningProfileDto getProfile(Long userId);
}
