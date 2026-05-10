package com.vibecoding.pythonai.security;

import com.vibecoding.pythonai.user.UserRole;

public record JwtClaims(
        Long userId,
        String username,
        UserRole role
) {
}
