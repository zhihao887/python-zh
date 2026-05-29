package com.vibecoding.pythonai.admin;

import com.vibecoding.pythonai.user.UserRole;
import jakarta.validation.constraints.NotNull;

public record AdminUserRoleRequest(
        @NotNull UserRole role
) {
}
