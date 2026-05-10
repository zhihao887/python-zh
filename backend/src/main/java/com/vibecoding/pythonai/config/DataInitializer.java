package com.vibecoding.pythonai.config;

import com.vibecoding.pythonai.learning.LearningSeedService;
import com.vibecoding.pythonai.user.AccountStatus;
import com.vibecoding.pythonai.user.User;
import com.vibecoding.pythonai.user.UserRepository;
import com.vibecoding.pythonai.user.UserRole;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;

@Configuration
public class DataInitializer {

    @Bean
    ApplicationRunner seedDefaultAdmin(
            UserRepository users,
            PasswordEncoder passwordEncoder,
            LearningSeedService learningSeedService,
            @Value("${app.default-admin.username}") String username,
            @Value("${app.default-admin.email}") String email,
            @Value("${app.default-admin.password}") String password
    ) {
        return args -> {
            if (!users.existsByUsername(username)) {
                User admin = new User();
                admin.setUsername(username);
                admin.setEmail(email);
                admin.setPasswordHash(passwordEncoder.encode(password));
                admin.setRole(UserRole.ADMIN);
                admin.setStatus(AccountStatus.ACTIVE);
                users.save(admin);
            }
            learningSeedService.seedDefaults();
        };
    }
}
