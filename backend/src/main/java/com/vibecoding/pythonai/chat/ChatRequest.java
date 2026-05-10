package com.vibecoding.pythonai.chat;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record ChatRequest(
        String sessionId,
        @NotNull ChatMode mode,
        @NotBlank @Size(max = 6000) String naturalLanguage,
        @Size(max = 20000) String code,
        @Size(max = 6000) String errorMessage
) {
}
