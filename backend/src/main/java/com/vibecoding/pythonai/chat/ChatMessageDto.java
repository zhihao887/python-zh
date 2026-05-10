package com.vibecoding.pythonai.chat;

import java.time.Instant;
import java.util.Map;

public record ChatMessageDto(
        String id,
        String role,
        String content,
        String code,
        String errorMessage,
        Instant createdAt,
        String agentType,
        String intent,
        Map<String, Object> detail
) {
}
