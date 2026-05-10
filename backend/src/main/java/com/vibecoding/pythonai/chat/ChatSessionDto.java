package com.vibecoding.pythonai.chat;

import java.time.Instant;

public record ChatSessionDto(
        String sessionId,
        String title,
        Instant updatedAt,
        Integer messageCount
) {
}
