package com.vibecoding.pythonai.admin;

import com.vibecoding.pythonai.user.AccountStatus;
import jakarta.validation.constraints.NotNull;

public record AdminUserStatusRequest(
        @NotNull AccountStatus status
) {
}
