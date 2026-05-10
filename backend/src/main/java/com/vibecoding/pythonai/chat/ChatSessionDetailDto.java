package com.vibecoding.pythonai.chat;

import java.util.List;

public record ChatSessionDetailDto(
        String sessionId,
        String title,
        List<ChatMessageDto> messages
) {
}
