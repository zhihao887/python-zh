package com.vibecoding.pythonai.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "agent")
public class AgentProperties {
    private String baseUrl;
    private final Endpoints endpoints = new Endpoints();

    public String getBaseUrl() {
        return baseUrl;
    }

    public void setBaseUrl(String baseUrl) {
        this.baseUrl = baseUrl;
    }

    public Endpoints getEndpoints() {
        return endpoints;
    }

    public static class Endpoints {
        private String chat;
        private String sessions;
        private String sessionDetail;
        private String profile;
        private String exerciseGeneration = "/agent/exercise-generation";

        public String getChat() {
            return chat;
        }

        public void setChat(String chat) {
            this.chat = chat;
        }

        public String getSessions() {
            return sessions;
        }

        public void setSessions(String sessions) {
            this.sessions = sessions;
        }

        public String getSessionDetail() {
            return sessionDetail;
        }

        public void setSessionDetail(String sessionDetail) {
            this.sessionDetail = sessionDetail;
        }

        public String getProfile() {
            return profile;
        }

        public void setProfile(String profile) {
            this.profile = profile;
        }

        public String getExerciseGeneration() {
            return exerciseGeneration;
        }

        public void setExerciseGeneration(String exerciseGeneration) {
            this.exerciseGeneration = exerciseGeneration;
        }
    }
}
