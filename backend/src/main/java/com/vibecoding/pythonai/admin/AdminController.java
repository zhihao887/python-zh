package com.vibecoding.pythonai.admin;

import com.vibecoding.pythonai.security.AuthenticatedUser;
import com.vibecoding.pythonai.user.AccountStatus;
import com.vibecoding.pythonai.user.UserDto;
import com.vibecoding.pythonai.user.UserRepository;
import com.vibecoding.pythonai.user.UserRole;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

import java.util.Comparator;
import java.util.List;

@RestController
@RequestMapping("/api/admin/users")
public class AdminController {
    private final UserRepository users;

    //志浩
    public AdminController(UserRepository users) {
        this.users = users;
    }

    @GetMapping
    List<UserDto> listUsers() {
        return users.findAll().stream()
                .map(UserDto::from)
                .sorted(Comparator.comparing(UserDto::createdAt).reversed())
                .toList();
    }

    @PatchMapping("/{userId}/status")
    UserDto updateStatus(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long userId,
            @Valid @RequestBody AdminUserStatusRequest request
    ) {
        if (currentUser.id().equals(userId) && request.status() == AccountStatus.DISABLED) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Admin cannot disable the current account");
        }

        return users.findById(userId)
                .map(user -> {
                    user.setStatus(request.status());
                    return UserDto.from(users.save(user));
                })
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found"));
    }

    @PatchMapping("/{userId}/role")
    UserDto updateRole(
            @AuthenticationPrincipal AuthenticatedUser currentUser,
            @PathVariable Long userId,
            @Valid @RequestBody AdminUserRoleRequest request
    ) {
        if (currentUser.id().equals(userId)) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Admin cannot change the current account role");
        }
        if (request.role() == UserRole.ADMIN) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Admin role cannot be assigned here");
        }

        return users.findById(userId)
                .map(user -> {
                    user.setRole(request.role());
                    return UserDto.from(users.save(user));
                })
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found"));
    }
}
