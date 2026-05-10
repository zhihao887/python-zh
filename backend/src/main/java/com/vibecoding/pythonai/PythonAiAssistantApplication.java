package com.vibecoding.pythonai;

import com.vibecoding.pythonai.config.AgentProperties;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;

@SpringBootApplication
@EnableConfigurationProperties(AgentProperties.class)
public class PythonAiAssistantApplication {

    public static void main(String[] args) {
        SpringApplication.run(PythonAiAssistantApplication.class, args);
    }
}
