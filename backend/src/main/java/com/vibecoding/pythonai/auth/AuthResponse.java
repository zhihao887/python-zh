package com.vibecoding.pythonai.auth;

import com.vibecoding.pythonai.user.UserDto;

public record AuthResponse(
        String token,
        UserDto user
) {
}
