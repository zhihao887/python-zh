package com.vibecoding.pythonai.learning;

import com.vibecoding.pythonai.agent.AgentClient;
import com.vibecoding.pythonai.agent.AgentClientException;
import com.vibecoding.pythonai.chat.ChatMode;
import com.vibecoding.pythonai.chat.ChatRequest;
import com.vibecoding.pythonai.chat.ChatResponse;
import com.vibecoding.pythonai.learning.LearningDtos.AchievementDto;
import com.vibecoding.pythonai.learning.LearningDtos.AdminLearningOverviewResponse;
import com.vibecoding.pythonai.learning.LearningDtos.HintRequest;
import com.vibecoding.pythonai.learning.LearningDtos.HintResponse;
import com.vibecoding.pythonai.learning.LearningDtos.LearningHomeResponse;
import com.vibecoding.pythonai.learning.LearningDtos.ModuleDto;
import com.vibecoding.pythonai.learning.LearningDtos.QuestDetailDto;
import com.vibecoding.pythonai.learning.LearningDtos.QuestSummaryDto;
import com.vibecoding.pythonai.learning.LearningDtos.RecentSubmissionDto;
import com.vibecoding.pythonai.learning.LearningDtos.StudentLearningDetailResponse;
import com.vibecoding.pythonai.learning.LearningDtos.StudentLearningSummary;
import com.vibecoding.pythonai.learning.LearningDtos.SubmissionRequest;
import com.vibecoding.pythonai.learning.LearningDtos.SubmissionResponse;
import com.vibecoding.pythonai.user.User;
import com.vibecoding.pythonai.user.UserRepository;
import com.vibecoding.pythonai.user.UserRole;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.stream.Collectors;

@Service
public class LearningService {
    private static final ZoneId DEFAULT_ZONE = ZoneId.of("Asia/Shanghai");

    private final UserRepository users;
    private final LearningModuleRepository modules;
    private final QuestRepository quests;
    private final QuestProgressRepository progress;
    private final CodeSubmissionRepository submissions;
    private final AchievementRepository achievements;
    private final StudentAchievementRepository studentAchievements;
    private final AgentClient agentClient;

    public LearningService(
            UserRepository users,
            LearningModuleRepository modules,
            QuestRepository quests,
            QuestProgressRepository progress,
            CodeSubmissionRepository submissions,
            AchievementRepository achievements,
            StudentAchievementRepository studentAchievements,
            AgentClient agentClient
    ) {
        this.users = users;
        this.modules = modules;
        this.quests = quests;
        this.progress = progress;
        this.submissions = submissions;
        this.achievements = achievements;
        this.studentAchievements = studentAchievements;
        this.agentClient = agentClient;
    }

    @Transactional
    public LearningHomeResponse getHome(Long userId) {
        User user = requireUser(userId);
        List<Quest> orderedQuests = quests.findAllOrdered();
        Map<Long, QuestProgress> progressMap = ensureProgress(user, orderedQuests);
        List<ModuleDto> moduleDtos = buildModules(user, orderedQuests, progressMap);
        List<AchievementDto> badges = achievementDtos(user);
        QuestSummaryDto recommended = orderedQuests.stream()
                .map(quest -> questSummary(quest, progressMap.get(quest.getId())))
                .filter(quest -> quest.status() == QuestStatus.AVAILABLE || quest.status() == QuestStatus.IN_PROGRESS)
                .findFirst()
                .orElse(null);

        return new LearningHomeResponse(
                user.getUsername(),
                orderedQuests.size(),
                (int) progress.countByUserAndStatus(user, QuestStatus.COMPLETED),
                totalStars(progressMap),
                badges.size(),
                recommended,
                badges,
                moduleDtos
        );
    }

    @Transactional
    public List<ModuleDto> getModules(Long userId) {
        User user = requireUser(userId);
        List<Quest> orderedQuests = quests.findAllOrdered();
        return buildModules(user, orderedQuests, ensureProgress(user, orderedQuests));
    }

    @Transactional
    public QuestDetailDto getQuest(Long userId, Long questId) {
        User user = requireUser(userId);
        Quest quest = quests.findById(questId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Quest not found"));
        Map<Long, QuestProgress> progressMap = ensureProgress(user, quests.findAllOrdered());
        QuestProgress current = progressMap.get(quest.getId());
        if (current.getStatus() == QuestStatus.LOCKED) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Quest is locked");
        }
        return questDetail(quest, current);
    }

    @Transactional
    public SubmissionResponse submit(Long userId, Long questId, SubmissionRequest request) {
        User user = requireUser(userId);
        List<Quest> orderedQuests = quests.findAllOrdered();
        Quest quest = orderedQuests.stream()
                .filter(item -> item.getId().equals(questId))
                .findFirst()
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Quest not found"));
        Map<Long, QuestProgress> progressMap = ensureProgress(user, orderedQuests);
        QuestProgress current = progressMap.get(quest.getId());
        if (current.getStatus() == QuestStatus.LOCKED) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Quest is locked");
        }

        current.setAttempts(current.getAttempts() + 1);
        ValidationResult validation = validate(quest, request);
        if (validation.passed()) {
            int earnedStars = calculateStars(current.getAttempts(), current.getHintsUsed());
            current.setStatus(QuestStatus.COMPLETED);
            current.setStars(Math.max(current.getStars(), earnedStars));
            current.setBestOutput(request.output());
            if (current.getCompletedAt() == null) {
                current.setCompletedAt(Instant.now());
            }
        } else if (current.getStatus() == QuestStatus.AVAILABLE) {
            current.setStatus(QuestStatus.IN_PROGRESS);
        }
        progress.save(current);

        CodeSubmission submission = new CodeSubmission();
        submission.setUser(user);
        submission.setQuest(quest);
        submission.setCode(request.code());
        submission.setOutput(request.output());
        submission.setErrorMessage(request.errorMessage());
        submission.setPassed(validation.passed());
        submission.setDurationMs(request.durationMs() == null ? 0 : Math.max(0, request.durationMs()));
        submission.setValidationMessage(validation.message());
        submission.setHintsUsed(current.getHintsUsed());
        submissions.save(submission);

        List<Long> unlockedQuestIds = validation.passed() ? unlockNextQuest(user, orderedQuests, quest) : List.of();
        List<AchievementDto> awarded = validation.passed() ? awardAchievements(user) : List.of();

        return new SubmissionResponse(
                submission.getId(),
                validation.passed(),
                current.getStatus(),
                current.getStars(),
                current.getAttempts(),
                current.getHintsUsed(),
                validation.message(),
                unlockedQuestIds,
                awarded
        );
    }

    @Transactional
    public HintResponse hint(Long userId, Long questId, HintRequest request) {
        User user = requireUser(userId);
        Quest quest = quests.findById(questId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Quest not found"));
        Map<Long, QuestProgress> progressMap = ensureProgress(user, quests.findAllOrdered());
        QuestProgress current = progressMap.get(quest.getId());
        if (current.getStatus() == QuestStatus.LOCKED) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Quest is locked");
        }

        current.setHintsUsed(current.getHintsUsed() + 1);
        if (current.getStatus() == QuestStatus.AVAILABLE) {
            current.setStatus(QuestStatus.IN_PROGRESS);
        }
        progress.save(current);

        HintResponse fallback = fallbackHint(quest, request, current.getHintsUsed());
        try {
            ChatResponse response = agentClient.chat(user.getId(), new ChatRequest(
                    null,
                    ChatMode.CODE_REVIEW,
                    buildHintPrompt(quest, current),
                    request.code(),
                    request.errorMessage()
            ));
            String hint = compact(response.answer(), 520);
            if (hint.isBlank()) {
                return fallback;
            }
            return new HintResponse("AI 提示教练", hint, fallback.nextStep(), current.getHintsUsed(), true, current.getHintsUsed());
        } catch (AgentClientException ex) {
            return fallback;
        }
    }

    @Transactional(readOnly = true)
    public AdminLearningOverviewResponse adminOverview() {
        List<User> students = users.findAll().stream()
                .filter(user -> user.getRole() == UserRole.STUDENT)
                .toList();
        int totalQuests = (int) quests.count();
        List<StudentLearningSummary> summaries = students.stream()
                .map(user -> studentSummary(user, totalQuests))
                .sorted(Comparator.comparing(StudentLearningSummary::lastActivityAt, Comparator.nullsLast(Comparator.reverseOrder())))
                .toList();
        Instant todayStart = LocalDate.now(DEFAULT_ZONE).atStartOfDay(DEFAULT_ZONE).toInstant();
        List<CodeSubmission> allSubmissions = submissions.findAll();
        long activeToday = allSubmissions.stream()
                .filter(item -> item.getCreatedAt() != null && !item.getCreatedAt().isBefore(todayStart))
                .map(item -> item.getUser().getId())
                .distinct()
                .count();
        double averageCompleted = summaries.stream()
                .mapToInt(StudentLearningSummary::completedQuests)
                .average()
                .orElse(0);

        return new AdminLearningOverviewResponse(
                students.size(),
                totalQuests,
                activeToday,
                Math.round(averageCompleted * 10.0) / 10.0,
                weakConcepts(allSubmissions),
                summaries,
                submissions.findTop10ByOrderByCreatedAtDesc().stream().map(this::recentSubmission).toList()
        );
    }

    @Transactional
    public StudentLearningDetailResponse adminStudentDetail(Long userId) {
        User user = requireUser(userId);
        List<Quest> orderedQuests = quests.findAllOrdered();
        Map<Long, QuestProgress> progressMap = ensureProgress(user, orderedQuests);
        return new StudentLearningDetailResponse(
                studentSummary(user, orderedQuests.size()),
                buildModules(user, orderedQuests, progressMap),
                achievementDtos(user),
                submissions.findTop12ByUserOrderByCreatedAtDesc(user).stream().map(this::recentSubmission).toList()
        );
    }

    private User requireUser(Long userId) {
        return users.findById(userId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found"));
    }

    private Map<Long, QuestProgress> ensureProgress(User user, List<Quest> orderedQuests) {
        Map<Long, QuestProgress> existing = progress.findByUser(user).stream()
                .collect(Collectors.toMap(item -> item.getQuest().getId(), item -> item));

        for (Quest quest : orderedQuests) {
            if (!existing.containsKey(quest.getId())) {
                QuestProgress item = new QuestProgress();
                item.setUser(user);
                item.setQuest(quest);
                item.setStatus(QuestStatus.LOCKED);
                existing.put(quest.getId(), progress.save(item));
            }
        }

        if (!orderedQuests.isEmpty()) {
            QuestProgress first = existing.get(orderedQuests.get(0).getId());
            if (first.getStatus() == QuestStatus.LOCKED) {
                first.setStatus(QuestStatus.AVAILABLE);
                progress.save(first);
            }
        }

        for (int index = 1; index < orderedQuests.size(); index++) {
            QuestProgress previous = existing.get(orderedQuests.get(index - 1).getId());
            QuestProgress current = existing.get(orderedQuests.get(index).getId());
            if (previous.getStatus() == QuestStatus.COMPLETED && current.getStatus() == QuestStatus.LOCKED) {
                current.setStatus(QuestStatus.AVAILABLE);
                progress.save(current);
            }
        }
        return existing;
    }

    private List<ModuleDto> buildModules(User user, List<Quest> orderedQuests, Map<Long, QuestProgress> progressMap) {
        Map<Long, List<Quest>> questsByModule = orderedQuests.stream()
                .collect(Collectors.groupingBy(quest -> quest.getModule().getId(), LinkedHashMap::new, Collectors.toList()));
        return modules.findAllByOrderByDisplayOrderAsc().stream()
                .map(module -> {
                    List<QuestSummaryDto> questDtos = questsByModule.getOrDefault(module.getId(), List.of()).stream()
                            .map(quest -> questSummary(quest, progressMap.get(quest.getId())))
                            .toList();
                    int completed = (int) questDtos.stream().filter(quest -> quest.status() == QuestStatus.COMPLETED).count();
                    return new ModuleDto(
                            module.getId(),
                            module.getCode(),
                            module.getTitle(),
                            module.getSummary(),
                            module.getAccentColor(),
                            completed,
                            questDtos.size(),
                            questDtos
                    );
                })
                .toList();
    }

    private QuestSummaryDto questSummary(Quest quest, QuestProgress current) {
        return new QuestSummaryDto(
                quest.getId(),
                quest.getCode(),
                quest.getTitle(),
                quest.getConcept(),
                current == null ? QuestStatus.LOCKED : current.getStatus(),
                current == null ? 0 : current.getStars(),
                current == null ? 0 : current.getAttempts(),
                current == null ? 0 : current.getHintsUsed(),
                quest.getXpReward()
        );
    }

    private QuestDetailDto questDetail(Quest quest, QuestProgress current) {
        return new QuestDetailDto(
                quest.getId(),
                quest.getModule().getCode(),
                quest.getModule().getTitle(),
                quest.getCode(),
                quest.getTitle(),
                quest.getStory(),
                quest.getObjective(),
                quest.getConcept(),
                quest.getStarterCode(),
                quest.getExpectedOutput(),
                quest.getValidationType(),
                quest.getAssertScript(),
                current.getStatus(),
                current.getStars(),
                current.getAttempts(),
                current.getHintsUsed(),
                quest.getXpReward(),
                quest.getSuccessMessage()
        );
    }

    private ValidationResult validate(Quest quest, SubmissionRequest request) {
        if (request.errorMessage() != null && !request.errorMessage().isBlank()) {
            return new ValidationResult(false, "代码还在报错，先根据错误提示修正后再提交。");
        }

        String actual = normalizeOutput(request.output());
        String expected = normalizeOutput(quest.getExpectedOutput());
        boolean passed = switch (quest.getValidationType()) {
            case OUTPUT_EQUALS -> actual.equals(expected);
            case OUTPUT_CONTAINS -> actual.contains(expected);
            case PYTHON_ASSERTS -> Boolean.TRUE.equals(request.clientPassed());
        };
        String message = passed
                ? quest.getSuccessMessage()
                : "输出还没有达到目标。请对照任务要求和实际输出，再运行一次。";
        return new ValidationResult(passed, message);
    }

    private String normalizeOutput(String output) {
        return Optional.ofNullable(output)
                .orElse("")
                .replace("\r\n", "\n")
                .replace('\r', '\n')
                .trim();
    }

    private int calculateStars(int attempts, int hintsUsed) {
        if (attempts <= 2 && hintsUsed <= 1) {
            return 3;
        }
        if (attempts <= 4 && hintsUsed <= 3) {
            return 2;
        }
        return 1;
    }

    private List<Long> unlockNextQuest(User user, List<Quest> orderedQuests, Quest completedQuest) {
        for (int index = 0; index < orderedQuests.size() - 1; index++) {
            if (!orderedQuests.get(index).getId().equals(completedQuest.getId())) {
                continue;
            }
            Quest next = orderedQuests.get(index + 1);
            QuestProgress nextProgress = progress.findByUserAndQuest(user, next).orElseThrow();
            if (nextProgress.getStatus() == QuestStatus.LOCKED) {
                nextProgress.setStatus(QuestStatus.AVAILABLE);
                progress.save(nextProgress);
                return List.of(next.getId());
            }
        }
        return List.of();
    }

    private List<AchievementDto> awardAchievements(User user) {
        long completed = progress.countByUserAndStatus(user, QuestStatus.COMPLETED);
        long threeStars = progress.countByUserAndStarsGreaterThanEqual(user, 3);
        List<AchievementDto> awarded = new ArrayList<>();

        for (Achievement achievement : achievements.findAll()) {
            boolean eligible = switch (achievement.getType()) {
                case FIRST_COMPLETION -> completed >= 1;
                case COMPLETED_QUESTS -> completed >= achievement.getThresholdValue();
                case THREE_STAR_QUESTS -> threeStars >= achievement.getThresholdValue();
                case MODULE_COMPLETION -> false;
            };
            if (eligible && !studentAchievements.existsByUserAndAchievement(user, achievement)) {
                StudentAchievement studentAchievement = new StudentAchievement();
                studentAchievement.setUser(user);
                studentAchievement.setAchievement(achievement);
                studentAchievements.save(studentAchievement);
                awarded.add(achievementDto(studentAchievement));
            }
        }
        return awarded;
    }

    private List<AchievementDto> achievementDtos(User user) {
        return studentAchievements.findByUserOrderByAwardedAtDesc(user).stream()
                .map(this::achievementDto)
                .toList();
    }

    private AchievementDto achievementDto(StudentAchievement studentAchievement) {
        Achievement achievement = studentAchievement.getAchievement();
        return new AchievementDto(
                achievement.getId(),
                achievement.getCode(),
                achievement.getTitle(),
                achievement.getDescription(),
                achievement.getIconName(),
                achievement.getColor(),
                studentAchievement.getAwardedAt()
        );
    }

    private int totalStars(Map<Long, QuestProgress> progressMap) {
        return progressMap.values().stream().mapToInt(QuestProgress::getStars).sum();
    }

    private HintResponse fallbackHint(Quest quest, HintRequest request, int hintsUsed) {
        String hint = hintsUsed <= 1
                ? "先观察任务目标里的关键词，再检查你的 print 输出是否和目标完全一致。"
                : hintsUsed == 2
                ? "这关练习的是「" + quest.getConcept() + "」。把程序运行结果和目标输出逐行比较，通常能找到差异。"
                : "可以从起始代码重新开始，只改和「" + quest.getConcept() + "」相关的一小步，运行确认后再继续。";
        if (request.errorMessage() != null && !request.errorMessage().isBlank()) {
            hint = "报错通常会指出行号或语法位置。先看第一条错误，再检查冒号、引号、括号和缩进。";
        }
        return new HintResponse("提示教练", hint, "修一小步后先点运行，不急着提交。", Math.min(3, hintsUsed), false, hintsUsed);
    }

    private String buildHintPrompt(Quest quest, QuestProgress current) {
        return """
                你是小学 5-6 年级学生的 Python 提示教练。请只给分层提示，不要直接写完整答案。
                关卡：%s
                目标：%s
                知识点：%s
                当前尝试次数：%d
                已用提示次数：%d
                请用简短中文回答：1 个观察点、1 个小提示、1 个下一步动作。
                """.formatted(
                quest.getTitle(),
                quest.getObjective(),
                quest.getConcept(),
                current.getAttempts(),
                current.getHintsUsed()
        );
    }

    private String compact(String value, int limit) {
        if (value == null) {
            return "";
        }
        String compact = value.trim();
        return compact.length() <= limit ? compact : compact.substring(0, limit) + "...";
    }

    private StudentLearningSummary studentSummary(User user, int totalQuests) {
        List<QuestProgress> items = progress.findByUser(user);
        int completed = (int) items.stream().filter(item -> item.getStatus() == QuestStatus.COMPLETED).count();
        int stars = items.stream().mapToInt(QuestProgress::getStars).sum();
        Instant lastActivity = items.stream()
                .map(QuestProgress::getUpdatedAt)
                .filter(Objects::nonNull)
                .max(Instant::compareTo)
                .orElse(null);
        return new StudentLearningSummary(
                user.getId(),
                user.getUsername(),
                completed,
                totalQuests,
                stars,
                studentAchievements.findByUserOrderByAwardedAtDesc(user).size(),
                lastActivity
        );
    }

    private List<String> weakConcepts(List<CodeSubmission> allSubmissions) {
        Map<String, Long> counts = allSubmissions.stream()
                .filter(item -> !item.isPassed())
                .collect(Collectors.groupingBy(item -> item.getQuest().getConcept(), HashMap::new, Collectors.counting()));
        return counts.entrySet().stream()
                .sorted(Map.Entry.<String, Long>comparingByValue().reversed())
                .limit(5)
                .map(Map.Entry::getKey)
                .toList();
    }

    private RecentSubmissionDto recentSubmission(CodeSubmission submission) {
        return new RecentSubmissionDto(
                submission.getId(),
                submission.getUser().getId(),
                submission.getUser().getUsername(),
                submission.getQuest().getId(),
                submission.getQuest().getTitle(),
                submission.isPassed(),
                submission.getDurationMs(),
                submission.getValidationMessage(),
                submission.getCreatedAt()
        );
    }

    private record ValidationResult(boolean passed, String message) {
    }
}
