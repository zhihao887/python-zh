package com.vibecoding.pythonai.agent;

import com.fasterxml.jackson.annotation.JsonProperty;
import com.vibecoding.pythonai.chat.ChatMessageDto;
import com.vibecoding.pythonai.chat.ChatRequest;
import com.vibecoding.pythonai.chat.ChatResponse;
import com.vibecoding.pythonai.chat.ChatSessionDetailDto;
import com.vibecoding.pythonai.chat.ChatSessionDto;
import com.vibecoding.pythonai.config.AgentProperties;
import com.vibecoding.pythonai.profile.LearningProfileDto;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import java.time.Instant;
import java.time.LocalDateTime;
import java.time.OffsetDateTime;
import java.time.ZoneId;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
public class HttpAgentClient implements AgentClient {
    private static final ZoneId DEFAULT_ZONE = ZoneId.of("Asia/Shanghai");

    private final RestClient restClient;
    private final AgentProperties properties;

    public HttpAgentClient(RestClient.Builder restClientBuilder, AgentProperties properties) {
        this.restClient = restClientBuilder.baseUrl(properties.getBaseUrl()).build();
        this.properties = properties;
    }

    @Override
    public ChatResponse chat(Long userId, ChatRequest request) {
        try {
            AgentChatResponse response = restClient.post()
                    .uri(properties.getEndpoints().getChat())
                    .body(AgentChatEnvelope.from(userId, request))
                    .retrieve()
                    .body(AgentChatResponse.class);
            if (response == null) {
                throw new AgentClientException("Agent returned an empty chat response");
            }

            Map<String, Object> detail = normalizeDetail(response.detail());
            Instant createdAt = Instant.now();
            List<ChatMessageDto> messages = List.of(
                    new ChatMessageDto(
                            "user-" + createdAt.toEpochMilli(),
                            "user",
                            request.naturalLanguage(),
                            blankToNull(request.code()),
                            blankToNull(request.errorMessage()),
                            createdAt,
                            null,
                            null,
                            null
                    ),
                    new ChatMessageDto(
                            response.rawId() == null ? "assistant-" + createdAt.toEpochMilli() : response.rawId(),
                            "assistant",
                            nullToDefault(response.answer(), "Agent returned no answer"),
                            null,
                            null,
                            createdAt,
                            response.agentType(),
                            response.intent(),
                            detail
                    )
            );

            return new ChatResponse(
                    response.sessionId(),
                    buildTitle(request.naturalLanguage()),
                    response.answer(),
                    messages,
                    response.agentType(),
                    response.intent(),
                    detail
            );
        } catch (RestClientException ex) {
            throw new AgentClientException("Agent chat request failed", ex);
        }
    }

    @Override
    public String generateExercises(Long userId, String prompt) {
        try {
            AgentExerciseGenerationResponse response = restClient.post()
                    .uri(properties.getEndpoints().getExerciseGeneration())
                    .body(new AgentExerciseGenerationEnvelope(String.valueOf(userId), prompt))
                    .retrieve()
                    .body(AgentExerciseGenerationResponse.class);
            if (response == null || response.answer() == null || response.answer().isBlank()) {
                throw new AgentClientException("Agent returned an empty exercise generation response");
            }
            return response.answer();
        } catch (RestClientException ex) {
            throw new AgentClientException("Agent exercise generation request failed", ex);
        }
    }

    @Override
    public List<ChatSessionDto> getSessions(Long userId) {
        try {
            AgentSessionListResponse response = restClient.get()
                    .uri(properties.getEndpoints().getSessions(), userId)
                    .retrieve()
                    .body(AgentSessionListResponse.class);
            if (response == null || response.sessions() == null) {
                return List.of();
            }

            return response.sessions().stream()
                    .map(session -> new ChatSessionDto(
                            session.sessionId(),
                            nullToDefault(session.title(), buildTitle(session.lastMessage())),
                            parseInstant(session.updatedAt()),
                            session.currentTurn()
                    ))
                    .toList();
        } catch (RestClientException ex) {
            throw new AgentClientException("Agent session list request failed", ex);
        }
    }

    @Override
    public ChatSessionDetailDto getSession(Long userId, String sessionId) {
        try {
            AgentSessionHistoryResponse detail = restClient.get()
                    .uri(properties.getEndpoints().getSessionDetail(), userId, sessionId)
                    .retrieve()
                    .body(AgentSessionHistoryResponse.class);
            if (detail == null) {
                throw new AgentClientException("Agent returned an empty session response");
            }

            List<ChatMessageDto> messages = new ArrayList<>();
            List<AgentInteraction> interactions = detail.interactions() == null ? List.of() : detail.interactions();
            for (AgentInteraction interaction : interactions) {
                Instant createdAt = parseInstant(interaction.createdAt());
                messages.add(new ChatMessageDto(
                        interaction.rawId() + "-user",
                        "user",
                        interaction.userQuery(),
                        blankToNull(interaction.codeInput()),
                        blankToNull(interaction.errorInput()),
                        createdAt,
                        null,
                        null,
                        null
                ));
                messages.add(new ChatMessageDto(
                        interaction.rawId() + "-assistant",
                        "assistant",
                        interaction.agentAnswer(),
                        null,
                        null,
                        createdAt,
                        interaction.agentType(),
                        null,
                        null
                ));
            }

            String title = interactions.isEmpty()
                    ? "New learning session"
                    : buildTitle(interactions.get(0).userQuery());
            return new ChatSessionDetailDto(detail.sessionId(), title, messages);
        } catch (RestClientException ex) {
            throw new AgentClientException("Agent session detail request failed", ex);
        }
    }

    @Override
    public LearningProfileDto getProfile(Long userId) {
        try {
            AgentProfileResponse response = restClient.get()
                    .uri(properties.getEndpoints().getProfile(), userId)
                    .retrieve()
                    .body(AgentProfileResponse.class);
            if (response == null) {
                return emptyProfile();
            }

            return new LearningProfileDto(
                    nullToDefault(response.levelSummary(), ""),
                    nullToList(response.strengths()),
                    nullToList(response.weaknesses()),
                    nullToList(response.recentTopics()),
                    nullToList(response.suggestedNextSteps()),
                    parseInstant(response.updatedAt())
            );
        } catch (RestClientException ex) {
            throw new AgentClientException("Agent profile request failed", ex);
        }
    }

    private static LearningProfileDto emptyProfile() {
        return new LearningProfileDto("", List.of(), List.of(), List.of(), List.of(), null);
    }

    private static List<String> nullToList(List<String> values) {
        return values == null ? List.of() : values;
    }

    private static String blankToNull(String value) {
        return value == null || value.isBlank() ? null : value;
    }

    private static String nullToDefault(String value, String defaultValue) {
        return value == null || value.isBlank() ? defaultValue : value;
    }

    private static String buildTitle(String text) {
        if (text == null || text.isBlank()) {
            return "New learning session";
        }
        String compact = String.join(" ", text.trim().split("\\s+"));
        return compact.length() <= 30 ? compact : compact.substring(0, 30) + "...";
    }

    private static Instant parseInstant(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        try {
            return Instant.parse(value);
        } catch (DateTimeParseException ignored) {
        }
        try {
            return OffsetDateTime.parse(value).toInstant();
        } catch (DateTimeParseException ignored) {
        }
        try {
            return LocalDateTime.parse(value).atZone(DEFAULT_ZONE).toInstant();
        } catch (DateTimeParseException ignored) {
        }
        return null;
    }

    private static Map<String, Object> normalizeDetail(Map<String, Object> detail) {
        if (detail == null || detail.isEmpty()) {
            return Map.of();
        }

        Map<String, Object> normalized = new LinkedHashMap<>(detail);
        copyIfPresent(detail, normalized, "key_points", "keyPoints");
        copyIfPresent(detail, normalized, "next_steps", "nextSteps");
        return normalized;
    }

    private static void copyIfPresent(
            Map<String, Object> source,
            Map<String, Object> target,
            String sourceKey,
            String targetKey
    ) {
        if (source.containsKey(sourceKey) && !target.containsKey(targetKey)) {
            target.put(targetKey, source.get(sourceKey));
        }
    }

    private record AgentChatEnvelope(
            @JsonProperty("user_id") String userId,
            @JsonProperty("session_id") String sessionId,
            String message,
            String code,
            @JsonProperty("error_message") String errorMessage
    ) {
        static AgentChatEnvelope from(Long userId, ChatRequest request) {
            return new AgentChatEnvelope(
                    String.valueOf(userId),
                    request.sessionId(),
                    request.naturalLanguage(),
                    request.code(),
                    request.errorMessage()
            );
        }
    }

    private record AgentChatResponse(
            String status,
            @JsonProperty("agent_type") String agentType,
            String intent,
            String answer,
            Map<String, Object> detail,
            Map<String, Object> trace,
            @JsonProperty("session_id") String sessionId,
            @JsonProperty("raw_id") String rawId,
            @JsonProperty("memory_id") String memoryId
    ) {
    }

    private record AgentExerciseGenerationEnvelope(
            @JsonProperty("user_id") String userId,
            String prompt
    ) {
    }

    private record AgentExerciseGenerationResponse(
            String status,
            String answer
    ) {
    }

    private record AgentSessionListResponse(
            @JsonProperty("user_id") String userId,
            List<AgentSessionSummary> sessions
    ) {
    }

    private record AgentSessionSummary(
            @JsonProperty("session_id") String sessionId,
            @JsonProperty("user_id") String userId,
            @JsonProperty("current_turn") Integer currentTurn,
            @JsonProperty("created_at") String createdAt,
            @JsonProperty("updated_at") String updatedAt,
            String title,
            @JsonProperty("last_message") String lastMessage,
            @JsonProperty("last_agent_type") String lastAgentType
    ) {
    }

    private record AgentSessionHistoryResponse(
            @JsonProperty("user_id") String userId,
            @JsonProperty("session_id") String sessionId,
            @JsonProperty("current_turn") Integer currentTurn,
            @JsonProperty("created_at") String createdAt,
            @JsonProperty("updated_at") String updatedAt,
            List<AgentInteraction> interactions
    ) {
    }

    private record AgentInteraction(
            @JsonProperty("raw_id") String rawId,
            @JsonProperty("turn_id") Integer turnId,
            @JsonProperty("user_query") String userQuery,
            @JsonProperty("code_input") String codeInput,
            @JsonProperty("error_input") String errorInput,
            @JsonProperty("agent_type") String agentType,
            @JsonProperty("agent_answer") String agentAnswer,
            @JsonProperty("created_at") String createdAt
    ) {
    }

    private record AgentProfileResponse(
            String levelSummary,
            List<String> strengths,
            List<String> weaknesses,
            List<String> recentTopics,
            List<String> suggestedNextSteps,
            String updatedAt
    ) {
    }
}
