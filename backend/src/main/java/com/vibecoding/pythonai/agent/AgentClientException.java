package com.vibecoding.pythonai.agent;

public class AgentClientException extends RuntimeException {
    public AgentClientException(String message, Throwable cause) {
        super(message, cause);
    }

    public AgentClientException(String message) {
        super(message);
    }
}
