package com.vibecoding.pythonai.chat;

import java.util.List;
import java.util.Map;

public record ChatResponse(
        String sessionId,
        String title,
        String answer,
        List<ChatMessageDto> messages,
        String agentType,
        String intent,
        Map<String, Object> detail
) {
}
