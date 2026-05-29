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
import com.vibecoding.pythonai.learning.LearningDtos.FrequentErrorDto;
import com.vibecoding.pythonai.learning.LearningDtos.BadgeGroupDto;
import com.vibecoding.pythonai.learning.LearningDtos.GrowthLevelDto;
import com.vibecoding.pythonai.learning.LearningDtos.GrowthProfileDto;
import com.vibecoding.pythonai.learning.LearningDtos.QuestionAccuracyDto;
import com.vibecoding.pythonai.learning.LearningDtos.TeacherDashboardResponse;
import com.vibecoding.pythonai.learning.LearningDtos.TeachingSuggestionDto;
import com.vibecoding.pythonai.learning.LearningDtos.LearningActivityDto;
import com.vibecoding.pythonai.learning.LearningDtos.LearningDayDto;
import com.vibecoding.pythonai.learning.LearningDtos.LearningRecommendationDto;
import com.vibecoding.pythonai.learning.LearningDtos.MilestoneDto;
import com.vibecoding.pythonai.learning.LearningDtos.MistakeBucketDto;
import com.vibecoding.pythonai.learning.LearningDtos.MistakeBookDto;
import com.vibecoding.pythonai.learning.LearningDtos.MistakeItemDto;
import com.vibecoding.pythonai.learning.LearningDtos.MistakeSummaryDto;
import com.vibecoding.pythonai.learning.LearningDtos.RetryMistakeResponse;
import com.vibecoding.pythonai.learning.LearningDtos.StudentDashboardResponse;
import com.vibecoding.pythonai.learning.LearningDtos.StudentTaskDto;
import com.vibecoding.pythonai.learning.LearningDtos.WeakConceptDto;
import com.vibecoding.pythonai.learning.LearningDtos.WeeklyGoalDto;
import com.vibecoding.pythonai.learning.LearningDtos.XpBreakdownDto;
import com.vibecoding.pythonai.user.User;
import com.vibecoding.pythonai.user.UserRepository;
import com.vibecoding.pythonai.user.UserRole;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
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
import java.util.Set;
import java.util.stream.Collectors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

@Service
public class LearningService {
    private static final ZoneId DEFAULT_ZONE = ZoneId.of("Asia/Shanghai");
    private static final Pattern PYTHON_ERROR_PATTERN = Pattern.compile("([A-Za-z]+Error):\\s*(.*)");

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
                    ChatMode.CHAT,
                    buildHintPrompt(quest, current, request),
                    request.code(),
                    request.errorMessage()
            ));
            String hint = compact(response.answer(), 520);
            if (hint.isBlank()) {
                return fallback;
            }
            return new HintResponse("一点点提示", hint, fallback.nextStep(), current.getHintsUsed(), true, current.getHintsUsed());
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

    @Transactional(readOnly = true)
    public TeacherDashboardResponse teacherDashboard() {
        List<User> students = users.findAll().stream()
                .filter(user -> user.getRole() == UserRole.STUDENT)
                .toList();
        Set<Long> studentIds = students.stream().map(User::getId).collect(Collectors.toSet());
        List<Quest> orderedQuests = quests.findAllOrdered();
        List<CodeSubmission> classSubmissions = submissions.findAll().stream()
                .filter(item -> studentIds.contains(item.getUser().getId()))
                .toList();

        Instant todayStart = LocalDate.now(DEFAULT_ZONE).atStartOfDay(DEFAULT_ZONE).toInstant();
        long activeToday = classSubmissions.stream()
                .filter(item -> item.getCreatedAt() != null && !item.getCreatedAt().isBefore(todayStart))
                .map(item -> item.getUser().getId())
                .distinct()
                .count();

        List<QuestionAccuracyDto> questionAccuracy = questionAccuracy(students.size(), orderedQuests, classSubmissions);
        double averageAccuracy = questionAccuracy.stream()
                .filter(item -> item.submittedStudents() > 0)
                .mapToDouble(QuestionAccuracyDto::accuracyRate)
                .average()
                .orElse(0);
        List<FrequentErrorDto> frequentErrors = frequentErrors(classSubmissions);

        return new TeacherDashboardResponse(
                students.size(),
                orderedQuests.size(),
                activeToday,
                roundRate(averageAccuracy),
                questionAccuracy,
                frequentErrors,
                teachingSuggestions(questionAccuracy, frequentErrors)
        );
    }

    @Transactional
    public StudentDashboardResponse studentDashboard(Long userId) {
        User user = requireUser(userId);
        List<Quest> orderedQuests = quests.findAllOrdered();
        Map<Long, QuestProgress> progressMap = ensureProgress(user, orderedQuests);
        List<CodeSubmission> userSubmissions = submissions.findByUserOrderByCreatedAtDesc(user);
        List<AchievementDto> badges = achievementDtos(user);
        GrowthLevelDto growth = growthLevel(progressMap, badges.size());
        int completed = (int) progressMap.values().stream()
                .filter(item -> item.getStatus() == QuestStatus.COMPLETED)
                .count();
        int progressPercent = orderedQuests.isEmpty() ? 0 : (int) Math.round(completed * 100.0 / orderedQuests.size());
        Instant todayStart = LocalDate.now(DEFAULT_ZONE).atStartOfDay(DEFAULT_ZONE).toInstant();
        int todaySubmissions = (int) userSubmissions.stream()
                .filter(item -> item.getCreatedAt() != null && !item.getCreatedAt().isBefore(todayStart))
                .count();
        int todayCompleted = (int) progressMap.values().stream()
                .filter(item -> item.getCompletedAt() != null && !item.getCompletedAt().isBefore(todayStart))
                .count();
        List<WeakConceptDto> weakConcepts = weakConceptsForUser(userSubmissions, 3);
        List<LearningRecommendationDto> recommendations = studentRecommendations(orderedQuests, progressMap, weakConcepts);

        return new StudentDashboardResponse(
                user.getUsername(),
                growth,
                orderedQuests.size(),
                completed,
                totalStars(progressMap),
                badges.size(),
                streakDays(userSubmissions),
                todaySubmissions,
                todayCompleted,
                progressPercent,
                todayTask(recommendations, completed, orderedQuests.size()),
                recommendations,
                weakConcepts,
                userSubmissions.stream().limit(6).map(this::learningActivity).toList(),
                badges.stream().limit(5).toList()
        );
    }

    @Transactional
    public GrowthProfileDto studentGrowth(Long userId) {
        User user = requireUser(userId);
        List<Quest> orderedQuests = quests.findAllOrdered();
        Map<Long, QuestProgress> progressMap = ensureProgress(user, orderedQuests);
        List<CodeSubmission> userSubmissions = submissions.findByUserOrderByCreatedAtDesc(user);
        List<AchievementDto> badges = achievementDtos(user);
        XpBreakdownDto xpBreakdown = xpBreakdown(progressMap, badges.size(), streakDays(userSubmissions));
        int completed = (int) progressMap.values().stream()
                .filter(item -> item.getStatus() == QuestStatus.COMPLETED)
                .count();

        return new GrowthProfileDto(
                user.getUsername(),
                growthLevel(xpBreakdown),
                totalStars(progressMap),
                completed,
                orderedQuests.size(),
                streakDays(userSubmissions),
                xpBreakdown,
                nextMilestones(orderedQuests, progressMap, badges, xpBreakdown),
                badgeGroups(user, badges),
                weeklyGoal(progressMap),
                badges,
                buildModules(user, orderedQuests, progressMap),
                learningDays(userSubmissions, progressMap)
        );
    }

    @Transactional(readOnly = true)
    public MistakeBookDto studentMistakes(Long userId) {
        User user = requireUser(userId);
        List<CodeSubmission> userSubmissions = submissions.findByUserOrderByCreatedAtDesc(user);
        List<CodeSubmission> failed = userSubmissions.stream()
                .filter(item -> !item.isPassed())
                .toList();
        List<MistakeItemDto> items = failed.stream()
                .limit(80)
                .map(item -> mistakeItem(item, userSubmissions))
                .toList();
        return new MistakeBookDto(
                mistakeSummary(items),
                mistakeBuckets(items),
                weakConceptsForUser(userSubmissions, 8),
                items
        );
    }

    @Transactional(readOnly = true)
    public MistakeItemDto studentMistakeDetail(Long userId, Long submissionId) {
        User user = requireUser(userId);
        CodeSubmission submission = submissions.findByIdAndUser(submissionId, user)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Mistake not found"));
        return mistakeItem(submission, submissions.findByUserOrderByCreatedAtDesc(user));
    }

    @Transactional(readOnly = true)
    public MistakeItemDto masterMistake(Long userId, Long submissionId) {
        MistakeItemDto detail = studentMistakeDetail(userId, submissionId);
        if (!detail.canMarkMastered()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Mistake can be mastered after the related quest is passed");
        }
        return detail;
    }

    @Transactional
    public List<LearningRecommendationDto> studentRecommendations(Long userId) {
        User user = requireUser(userId);
        List<Quest> orderedQuests = quests.findAllOrdered();
        Map<Long, QuestProgress> progressMap = ensureProgress(user, orderedQuests);
        List<WeakConceptDto> weakConcepts = weakConceptsForUser(submissions.findByUserOrderByCreatedAtDesc(user), 3);
        return studentRecommendations(orderedQuests, progressMap, weakConcepts);
    }

    @Transactional(readOnly = true)
    public RetryMistakeResponse retryMistake(Long userId, Long submissionId) {
        User user = requireUser(userId);
        CodeSubmission submission = submissions.findByIdAndUser(submissionId, user)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Mistake not found"));
        ErrorSignature signature = errorSignature(submission);
        MistakeItemDto mistake = mistakeItem(submission, submissions.findByUserOrderByCreatedAtDesc(user));
        return new RetryMistakeResponse(
                submission.getQuest().getId(),
                submission.getQuest().getTitle(),
                "/learn?questId=" + submission.getQuest().getId() + "&fromMistake=" + submission.getId(),
                signature.errorType() + ": " + signature.message(),
                mistake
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
        return achievementPreview(achievement, studentAchievement.getAwardedAt());
    }

    private AchievementDto achievementPreview(Achievement achievement, Instant awardedAt) {
        return new AchievementDto(
                achievement.getId(),
                achievement.getCode(),
                achievement.getTitle(),
                achievement.getDescription(),
                achievement.getIconName(),
                achievement.getColor(),
                awardedAt
        );
    }

    private int totalStars(Map<Long, QuestProgress> progressMap) {
        return progressMap.values().stream().mapToInt(QuestProgress::getStars).sum();
    }

    private GrowthLevelDto growthLevel(Map<Long, QuestProgress> progressMap, int badgeCount) {
        return growthLevel(xpBreakdown(progressMap, badgeCount, 0));
    }

    private GrowthLevelDto growthLevel(XpBreakdownDto breakdown) {
        int xp = breakdown.totalXp();
        int levelSize = 320;
        int level = Math.max(1, xp / levelSize + 1);
        int currentLevelXp = (level - 1) * levelSize;
        int nextLevelXp = level * levelSize;
        int progressPercent = (int) Math.round((xp - currentLevelXp) * 100.0 / levelSize);
        return new GrowthLevelDto(
                level,
                levelTitle(level),
                xp,
                currentLevelXp,
                nextLevelXp,
                Math.max(0, Math.min(100, progressPercent))
        );
    }

    private XpBreakdownDto xpBreakdown(Map<Long, QuestProgress> progressMap, int badgeCount, int streakDays) {
        int questXp = progressMap.values().stream()
                .filter(item -> item.getStatus() == QuestStatus.COMPLETED)
                .mapToInt(item -> item.getQuest().getXpReward())
                .sum();
        int starXp = progressMap.values().stream()
                .filter(item -> item.getStatus() == QuestStatus.COMPLETED)
                .mapToInt(item -> item.getStars() * 35)
                .sum();
        int badgeXp = badgeCount * 80;
        int streakXp = Math.min(7, Math.max(0, streakDays)) * 20;
        return new XpBreakdownDto(questXp, starXp, badgeXp, streakXp, questXp + starXp + badgeXp + streakXp);
    }

    private GrowthLevelDto legacyGrowthLevel(Map<Long, QuestProgress> progressMap, int badgeCount) {
        int xp = progressMap.values().stream()
                .filter(item -> item.getStatus() == QuestStatus.COMPLETED)
                .mapToInt(item -> item.getQuest().getXpReward() + item.getStars() * 35)
                .sum() + badgeCount * 80;
        int levelSize = 320;
        int level = Math.max(1, xp / levelSize + 1);
        int currentLevelXp = (level - 1) * levelSize;
        int nextLevelXp = level * levelSize;
        int progressPercent = (int) Math.round((xp - currentLevelXp) * 100.0 / levelSize);
        return new GrowthLevelDto(
                level,
                levelTitle(level),
                xp,
                currentLevelXp,
                nextLevelXp,
                Math.max(0, Math.min(100, progressPercent))
        );
    }

    private String levelTitle(int level) {
        if (level >= 12) {
            return "Python 探险家";
        }
        if (level >= 8) {
            return "代码修复师";
        }
        if (level >= 5) {
            return "闯关进阶者";
        }
        if (level >= 3) {
            return "语法练习生";
        }
        return "Python 新手";
    }

    private List<MilestoneDto> nextMilestones(
            List<Quest> orderedQuests,
            Map<Long, QuestProgress> progressMap,
            List<AchievementDto> earnedBadges,
            XpBreakdownDto breakdown
    ) {
        List<MilestoneDto> milestones = new ArrayList<>();
        GrowthLevelDto growth = growthLevel(breakdown);
        int xpToNext = Math.max(0, growth.nextLevelXp() - growth.currentXp());
        milestones.add(new MilestoneDto(
                "LEVEL",
                "冲刺 Lv." + (growth.level() + 1),
                xpToNext == 0 ? "已经达到下一等级门槛，继续完成关卡会刷新称号。" : "还差 " + xpToNext + " XP 升级。",
                "/learn",
                xpToNext,
                growth.progressPercent()
        ));

        orderedQuests.stream()
                .filter(quest -> {
                    QuestProgress item = progressMap.get(quest.getId());
                    return item != null && (item.getStatus() == QuestStatus.AVAILABLE || item.getStatus() == QuestStatus.IN_PROGRESS);
                })
                .findFirst()
                .ifPresent(quest -> milestones.add(new MilestoneDto(
                        "QUEST",
                        "完成下一关：" + quest.getTitle(),
                        "通过后可获得基础 XP，并继续推进学习地图。",
                        "/learn?questId=" + quest.getId(),
                        quest.getXpReward(),
                        0
                )));

        Set<String> earnedCodes = earnedBadges.stream().map(AchievementDto::code).collect(Collectors.toSet());
        achievements.findAll().stream()
                .filter(item -> !earnedCodes.contains(item.getCode()))
                .sorted(Comparator.comparingInt(Achievement::getThresholdValue))
                .findFirst()
                .ifPresent(badge -> milestones.add(new MilestoneDto(
                        "BADGE",
                        "解锁徽章：" + badge.getTitle(),
                        badge.getDescription(),
                        "/student/growth",
                        80,
                        badgeProgress(badge, progressMap)
                )));

        return milestones.stream().limit(3).toList();
    }

    private List<BadgeGroupDto> badgeGroups(User user, List<AchievementDto> earnedBadges) {
        Set<String> earnedCodes = earnedBadges.stream().map(AchievementDto::code).collect(Collectors.toSet());
        List<AchievementDto> locked = achievements.findAll().stream()
                .filter(item -> !earnedCodes.contains(item.getCode()))
                .sorted(Comparator.comparingInt(Achievement::getThresholdValue))
                .map(item -> achievementPreview(item, null))
                .toList();
        List<AchievementDto> upcoming = locked.stream().limit(3).toList();
        List<AchievementDto> unavailable = locked.stream().skip(3).toList();
        return List.of(
                new BadgeGroupDto("EARNED", "已获得", earnedBadges),
                new BadgeGroupDto("UPCOMING", "即将获得", upcoming),
                new BadgeGroupDto("LOCKED", "未解锁", unavailable)
        );
    }

    private WeeklyGoalDto weeklyGoal(Map<Long, QuestProgress> progressMap) {
        Instant weekStart = LocalDate.now(DEFAULT_ZONE).minusDays(6).atStartOfDay(DEFAULT_ZONE).toInstant();
        int completedThisWeek = (int) progressMap.values().stream()
                .map(QuestProgress::getCompletedAt)
                .filter(Objects::nonNull)
                .filter(item -> !item.isBefore(weekStart))
                .count();
        int target = 3;
        int progressPercent = Math.min(100, (int) Math.round(completedThisWeek * 100.0 / target));
        String status = completedThisWeek >= target ? "DONE" : completedThisWeek > 0 ? "ACTIVE" : "START";
        String message = completedThisWeek >= target
                ? "本周目标已经完成，可以挑战三星或复盘错题。"
                : "本周再完成 " + Math.max(0, target - completedThisWeek) + " 个关卡，就能达成阶段目标。";
        return new WeeklyGoalDto(target, completedThisWeek, progressPercent, status, message);
    }

    private int badgeProgress(Achievement achievement, Map<Long, QuestProgress> progressMap) {
        long value = switch (achievement.getType()) {
            case FIRST_COMPLETION, COMPLETED_QUESTS -> progressMap.values().stream()
                    .filter(item -> item.getStatus() == QuestStatus.COMPLETED)
                    .count();
            case THREE_STAR_QUESTS -> progressMap.values().stream()
                    .filter(item -> item.getStars() >= 3)
                    .count();
            case MODULE_COMPLETION -> progressMap.values().stream()
                    .filter(item -> item.getStatus() == QuestStatus.COMPLETED)
                    .map(item -> item.getQuest().getModule().getId())
                    .distinct()
                    .count();
        };
        int threshold = Math.max(1, achievement.getThresholdValue());
        return (int) Math.min(100, Math.round(value * 100.0 / threshold));
    }

    private StudentTaskDto todayTask(List<LearningRecommendationDto> recommendations, int completed, int total) {
        LearningRecommendationDto first = recommendations.isEmpty()
                ? new LearningRecommendationDto(
                "EXPLORE",
                "打开练习空间",
                "先用几行代码热身，再回到闯关学习。",
                "/practice",
                8,
                "LOW"
        )
                : recommendations.get(0);
        return new StudentTaskDto(
                first.type(),
                first.title(),
                completed >= total && total > 0 ? "今天可以挑战复盘和拓展练习。" : first.reason(),
                "开始学习",
                first.targetPath(),
                first.priority(),
                first.estimatedMinutes()
        );
    }

    private List<LearningRecommendationDto> studentRecommendations(
            List<Quest> orderedQuests,
            Map<Long, QuestProgress> progressMap,
            List<WeakConceptDto> weakConcepts
    ) {
        List<LearningRecommendationDto> result = new ArrayList<>();

        orderedQuests.stream()
                .map(quest -> Map.entry(quest, progressMap.get(quest.getId())))
                .filter(entry -> entry.getValue() != null)
                .filter(entry -> entry.getValue().getStatus() == QuestStatus.IN_PROGRESS
                        || entry.getValue().getStatus() == QuestStatus.AVAILABLE)
                .findFirst()
                .ifPresent(entry -> result.add(new LearningRecommendationDto(
                        "NEXT_QUEST",
                        entry.getKey().getTitle(),
                        "这是当前最适合推进的关卡，完成后会解锁下一段学习路径。",
                        "/learn?questId=" + entry.getKey().getId(),
                        15,
                        "HIGH"
                )));

        weakConcepts.stream().findFirst().ifPresent(weak -> result.add(new LearningRecommendationDto(
                "REVIEW_WEAK_CONCEPT",
                "复盘 " + weak.concept(),
                "这个知识点最近出错较多，适合用错题本重新练一次。",
                weak.targetPath(),
                10,
                result.isEmpty() ? "HIGH" : "MEDIUM"
        )));

        if (result.size() < 3) {
            orderedQuests.stream()
                    .filter(quest -> {
                        QuestProgress current = progressMap.get(quest.getId());
                        return current != null && current.getStatus() == QuestStatus.COMPLETED && current.getStars() < 3;
                    })
                    .findFirst()
                    .ifPresent(quest -> result.add(new LearningRecommendationDto(
                            "STAR_UP",
                            "冲击三星：" + quest.getTitle(),
                            "这关已经通过，可以尝试少用提示、减少尝试次数来拿更高星级。",
                            "/learn?questId=" + quest.getId(),
                            12,
                            "MEDIUM"
                    )));
        }

        if (result.isEmpty()) {
            result.add(new LearningRecommendationDto(
                    "RESOURCE",
                    "浏览 Python 资源",
                    "所有关卡都很稳，可以看看资料区扩展知识面。",
                    "/resources",
                    8,
                    "LOW"
            ));
        }

        return result.stream().limit(3).toList();
    }

    private List<WeakConceptDto> weakConceptsForUser(List<CodeSubmission> userSubmissions, int limit) {
        List<CodeSubmission> failedSubmissions = userSubmissions.stream()
                .filter(item -> !item.isPassed())
                .toList();

        return failedSubmissions.stream()
                .collect(Collectors.groupingBy(item -> safeConcept(item.getQuest()), LinkedHashMap::new, Collectors.toList()))
                .entrySet()
                .stream()
                .map(entry -> {
                    Instant latest = entry.getValue().stream()
                            .map(CodeSubmission::getCreatedAt)
                            .filter(Objects::nonNull)
                            .max(Instant::compareTo)
                            .orElse(null);
                    CodeSubmission latestSubmission = entry.getValue().stream()
                            .filter(item -> Objects.equals(item.getCreatedAt(), latest))
                            .findFirst()
                            .orElse(entry.getValue().get(0));
                    ErrorSignature signature = errorSignature(latestSubmission);
                    long masteredCount = entry.getValue().stream()
                            .filter(item -> masteredAt(item, userSubmissions) != null)
                            .count();
                    int masteryRate = entry.getValue().isEmpty()
                            ? 0
                            : (int) Math.round(masteredCount * 100.0 / entry.getValue().size());
                    return new WeakConceptDto(
                            entry.getKey(),
                            entry.getValue().size(),
                            masteredCount,
                            masteryRate,
                            latest,
                            signature.errorType() + " · " + signature.message(),
                            masteredCount == entry.getValue().size()
                                    ? "这个知识点的错题都已经通过重练，可以冲击三星。"
                                    : "先重练最近的一道错题，再回到同类关卡验证。",
                            "/student/mistakes?concept=" + urlEncode(entry.getKey())
                    );
                })
                .sorted(Comparator
                        .comparingLong(WeakConceptDto::mistakeCount)
                        .reversed()
                        .thenComparing(WeakConceptDto::latestAt, Comparator.nullsLast(Comparator.reverseOrder())))
                .limit(limit)
                .toList();
    }

    private MistakeSummaryDto mistakeSummary(List<MistakeItemDto> items) {
        long masteredCount = items.stream().filter(item -> "MASTERED".equals(item.reviewStatus())).count();
        long retriedCount = items.stream().filter(item -> "RETRIED".equals(item.reviewStatus())).count();
        long pendingCount = items.size() - masteredCount - retriedCount;
        Instant todayStart = LocalDate.now(DEFAULT_ZONE).atStartOfDay(DEFAULT_ZONE).toInstant();
        long todaySuggestedCount = items.stream()
                .filter(item -> item.masteredAt() == null)
                .filter(item -> item.createdAt() != null && !item.createdAt().isBefore(todayStart))
                .count();
        String topConcept = items.stream()
                .collect(Collectors.groupingBy(MistakeItemDto::concept, LinkedHashMap::new, Collectors.counting()))
                .entrySet()
                .stream()
                .max(Map.Entry.comparingByValue())
                .map(Map.Entry::getKey)
                .orElse("");
        int masteryRate = items.isEmpty() ? 0 : (int) Math.round(masteredCount * 100.0 / items.size());
        return new MistakeSummaryDto(pendingCount, retriedCount, masteredCount, todaySuggestedCount, topConcept, masteryRate);
    }

    private List<MistakeBucketDto> mistakeBuckets(List<MistakeItemDto> items) {
        return List.of(
                new MistakeBucketDto(
                        "PENDING",
                        "待复盘",
                        "还没有重新尝试的错题，优先从这里开始。",
                        items.stream().filter(item -> "PENDING".equals(item.reviewStatus())).toList()
                ),
                new MistakeBucketDto(
                        "RETRIED",
                        "已重练",
                        "已经重新尝试过，但还没有通过对应关卡。",
                        items.stream().filter(item -> "RETRIED".equals(item.reviewStatus())).toList()
                ),
                new MistakeBucketDto(
                        "MASTERED",
                        "已掌握",
                        "错题对应关卡已经通过，可以作为复盘成果保留。",
                        items.stream().filter(item -> "MASTERED".equals(item.reviewStatus())).toList()
                )
        );
    }

    private int streakDays(List<CodeSubmission> userSubmissions) {
        Set<LocalDate> activeDays = userSubmissions.stream()
                .map(CodeSubmission::getCreatedAt)
                .filter(Objects::nonNull)
                .map(item -> LocalDate.ofInstant(item, DEFAULT_ZONE))
                .collect(Collectors.toSet());
        LocalDate cursor = LocalDate.now(DEFAULT_ZONE);
        if (!activeDays.contains(cursor)) {
            cursor = cursor.minusDays(1);
        }
        int streak = 0;
        while (activeDays.contains(cursor)) {
            streak++;
            cursor = cursor.minusDays(1);
        }
        return streak;
    }

    private LearningActivityDto learningActivity(CodeSubmission submission) {
        return new LearningActivityDto(
                submission.getId(),
                submission.getQuest().getId(),
                submission.getQuest().getTitle(),
                submission.getQuest().getConcept(),
                submission.isPassed(),
                submission.getDurationMs(),
                submission.isPassed() ? "闯关通过" : compact(submission.getValidationMessage(), 120),
                submission.getCreatedAt()
        );
    }

    private MistakeItemDto mistakeItem(CodeSubmission submission, List<CodeSubmission> userSubmissions) {
        ErrorSignature signature = errorSignature(submission);
        Instant masteredAt = masteredAt(submission, userSubmissions);
        List<CodeSubmission> retries = userSubmissions.stream()
                .filter(item -> Objects.equals(item.getQuest().getId(), submission.getQuest().getId()))
                .filter(item -> item.getCreatedAt() != null && submission.getCreatedAt() != null)
                .filter(item -> item.getCreatedAt().isAfter(submission.getCreatedAt()))
                .sorted(Comparator.comparing(CodeSubmission::getCreatedAt))
                .toList();
        Instant lastRetryAt = retries.stream()
                .map(CodeSubmission::getCreatedAt)
                .filter(Objects::nonNull)
                .max(Instant::compareTo)
                .orElse(null);
        String reviewStatus = masteredAt != null ? "MASTERED" : retries.isEmpty() ? "PENDING" : "RETRIED";
        return new MistakeItemDto(
                submission.getId(),
                submission.getQuest().getId(),
                safeQuestTitle(submission.getQuest()),
                safeConcept(submission.getQuest()),
                signature.errorType(),
                signature.message(),
                reviewStatus,
                retries.size(),
                lastRetryAt,
                masteredAt,
                submission.getCode(),
                submission.getOutput(),
                submission.getErrorMessage(),
                signature.errorType() + "：" + signature.message(),
                masteredAt != null
                        ? "这道错题已经通过后续练习掌握，可以用同类题冲击更高星级。"
                        : "回到关卡重练，重点检查：" + signature.message(),
                masteredAt != null,
                "/learn?questId=" + submission.getQuest().getId(),
                submission.getCreatedAt()
        );
    }

    private Instant masteredAt(CodeSubmission mistake, List<CodeSubmission> userSubmissions) {
        if (mistake.isPassed() || mistake.getCreatedAt() == null) {
            return null;
        }
        return userSubmissions.stream()
                .filter(CodeSubmission::isPassed)
                .filter(item -> Objects.equals(item.getQuest().getId(), mistake.getQuest().getId()))
                .map(CodeSubmission::getCreatedAt)
                .filter(Objects::nonNull)
                .filter(item -> item.isAfter(mistake.getCreatedAt()))
                .min(Instant::compareTo)
                .orElse(null);
    }

    private List<LearningDayDto> learningDays(
            List<CodeSubmission> userSubmissions,
            Map<Long, QuestProgress> progressMap
    ) {
        Map<LocalDate, Long> submissionsByDate = userSubmissions.stream()
                .map(CodeSubmission::getCreatedAt)
                .filter(Objects::nonNull)
                .collect(Collectors.groupingBy(item -> LocalDate.ofInstant(item, DEFAULT_ZONE), Collectors.counting()));
        Map<LocalDate, Long> completedByDate = progressMap.values().stream()
                .map(QuestProgress::getCompletedAt)
                .filter(Objects::nonNull)
                .collect(Collectors.groupingBy(item -> LocalDate.ofInstant(item, DEFAULT_ZONE), Collectors.counting()));

        LocalDate today = LocalDate.now(DEFAULT_ZONE);
        List<LearningDayDto> days = new ArrayList<>();
        for (int offset = 13; offset >= 0; offset--) {
            LocalDate date = today.minusDays(offset);
            days.add(new LearningDayDto(
                    date.toString(),
                    completedByDate.getOrDefault(date, 0L).intValue(),
                    submissionsByDate.getOrDefault(date, 0L).intValue(),
                    completedByDate.getOrDefault(date, 0L) > 0,
                    learningDaySummary(
                            submissionsByDate.getOrDefault(date, 0L).intValue(),
                            completedByDate.getOrDefault(date, 0L).intValue()
                    )
            ));
        }
        return days;
    }

    private String learningDaySummary(int submissions, int completedQuests) {
        if (completedQuests > 0) {
            return "通过 " + completedQuests + " 个关卡";
        }
        if (submissions > 0) {
            return "提交 " + submissions + " 次";
        }
        return "暂无学习记录";
    }

    private String safeQuestTitle(Quest quest) {
        return quest.getTitle() == null || quest.getTitle().isBlank() ? "未命名关卡" : quest.getTitle();
    }

    private String safeConcept(Quest quest) {
        return quest.getConcept() == null || quest.getConcept().isBlank() ? "综合练习" : quest.getConcept();
    }

    private String urlEncode(String value) {
        return URLEncoder.encode(value == null ? "" : value, StandardCharsets.UTF_8);
    }

    private List<QuestionAccuracyDto> questionAccuracy(
            int studentCount,
            List<Quest> orderedQuests,
            List<CodeSubmission> classSubmissions
    ) {
        Map<Long, List<CodeSubmission>> submissionsByQuest = classSubmissions.stream()
                .collect(Collectors.groupingBy(item -> item.getQuest().getId()));

        return orderedQuests.stream()
                .map(quest -> {
                    List<CodeSubmission> questSubmissions = submissionsByQuest.getOrDefault(quest.getId(), List.of());
                    Set<Long> submittedStudents = questSubmissions.stream()
                            .map(item -> item.getUser().getId())
                            .collect(Collectors.toSet());
                    Set<Long> passedStudents = questSubmissions.stream()
                            .filter(CodeSubmission::isPassed)
                            .map(item -> item.getUser().getId())
                            .collect(Collectors.toSet());
                    long failedSubmissions = questSubmissions.stream().filter(item -> !item.isPassed()).count();
                    double rate = submittedStudents.isEmpty()
                            ? 0
                            : passedStudents.size() * 100.0 / submittedStudents.size();

                    return new QuestionAccuracyDto(
                            quest.getId(),
                            quest.getCode(),
                            quest.getTitle(),
                            quest.getModule().getTitle(),
                            quest.getConcept(),
                            submittedStudents.size(),
                            passedStudents.size(),
                            questSubmissions.size(),
                            failedSubmissions,
                            Math.max(0, studentCount - submittedStudents.size()),
                            roundRate(rate)
                    );
                })
                .toList();
    }

    private List<FrequentErrorDto> frequentErrors(List<CodeSubmission> classSubmissions) {
        return classSubmissions.stream()
                .filter(item -> !item.isPassed())
                .collect(Collectors.groupingBy(this::errorSignature))
                .entrySet()
                .stream()
                .map(entry -> new FrequentErrorDto(
                        entry.getKey().errorType(),
                        entry.getKey().message(),
                        entry.getKey().concept(),
                        entry.getKey().questTitle(),
                        entry.getValue().size(),
                        entry.getValue().stream()
                                .map(CodeSubmission::getCreatedAt)
                                .filter(Objects::nonNull)
                                .max(Instant::compareTo)
                                .orElse(null)
                ))
                .sorted(Comparator
                        .comparingLong(FrequentErrorDto::count)
                        .reversed()
                        .thenComparing(FrequentErrorDto::latestAt, Comparator.nullsLast(Comparator.reverseOrder())))
                .limit(8)
                .toList();
    }

    private ErrorSignature errorSignature(CodeSubmission submission) {
        Quest quest = submission.getQuest();
        String errorMessage = submission.getErrorMessage();
        if (errorMessage != null && !errorMessage.isBlank()) {
            for (String line : errorMessage.replace("\r\n", "\n").replace('\r', '\n').split("\n")) {
                String trimmed = line.trim();
                if (trimmed.isBlank()) {
                    continue;
                }
                Matcher matcher = PYTHON_ERROR_PATTERN.matcher(trimmed);
                if (matcher.find()) {
                    String detail = matcher.group(2) == null || matcher.group(2).isBlank()
                            ? matcher.group(1)
                            : matcher.group(2).trim();
                    return new ErrorSignature(
                            matcher.group(1),
                            compact(detail, 120),
                            quest.getConcept(),
                            quest.getTitle()
                    );
                }
            }

            return new ErrorSignature(
                    "运行错误",
                    compact(firstMeaningfulLine(errorMessage), 120),
                    quest.getConcept(),
                    quest.getTitle()
            );
        }

        String validationMessage = submission.getValidationMessage();
        return new ErrorSignature(
                "答案未达标",
                compact(validationMessage == null || validationMessage.isBlank() ? "输出与任务目标不一致" : validationMessage, 120),
                quest.getConcept(),
                quest.getTitle()
        );
    }

    private String firstMeaningfulLine(String value) {
        if (value == null) {
            return "";
        }
        for (String line : value.replace("\r\n", "\n").replace('\r', '\n').split("\n")) {
            if (!line.trim().isBlank()) {
                return line.trim();
            }
        }
        return "";
    }

    private List<TeachingSuggestionDto> teachingSuggestions(
            List<QuestionAccuracyDto> questionAccuracy,
            List<FrequentErrorDto> frequentErrors
    ) {
        List<TeachingSuggestionDto> suggestions = new ArrayList<>();

        questionAccuracy.stream()
                .filter(item -> item.submittedStudents() > 0)
                .sorted(Comparator
                        .comparingDouble(QuestionAccuracyDto::accuracyRate)
                        .thenComparing(QuestionAccuracyDto::failedSubmissions, Comparator.reverseOrder()))
                .limit(3)
                .forEach(item -> suggestions.add(new TeachingSuggestionDto(
                        item.accuracyRate() < 50 ? "HIGH" : "MEDIUM",
                        "优先讲解「" + item.questTitle() + "」",
                        "这道题当前正确率 " + item.accuracyRate() + "%，还有 " + item.failedSubmissions() + " 次未通过提交。",
                        "先复盘题目目标和期望输出，再请学生对照自己的输出逐行检查。",
                        item.questId(),
                        item.concept()
                )));

        frequentErrors.stream()
                .limit(3)
                .forEach(item -> suggestions.add(new TeachingSuggestionDto(
                        item.count() >= 3 ? "HIGH" : "MEDIUM",
                        "集中处理「" + item.errorType() + "」",
                        item.questTitle() + " 中出现 " + item.count() + " 次同类错误：" + item.message(),
                        errorNextStep(item.errorType()),
                        null,
                        item.concept()
                )));

        if (suggestions.isEmpty()) {
            suggestions.add(new TeachingSuggestionDto(
                    "LOW",
                    "保持当前节奏",
                    "暂时没有明显高频错误或低正确率题目。",
                    "可以安排 5 分钟让学生分享解题思路，再进入下一组挑战。",
                    null,
                    null
            ));
        }

        return suggestions.stream().limit(6).toList();
    }

    private String errorNextStep(String errorType) {
        return switch (errorType) {
            case "SyntaxError", "IndentationError" -> "用一段有问题的示例带学生检查冒号、括号、引号和缩进。";
            case "NameError" -> "强调变量要先定义再使用，并对照变量名大小写逐字检查。";
            case "TypeError" -> "让学生说出每个值的数据类型，再演示类型转换或参数用法。";
            case "答案未达标" -> "把任务目标、实际输出、期望输出并排展示，训练逐行比对。";
            default -> "先定位第一条错误信息，再回到相关知识点做一个最小示例。";
        };
    }

    private double roundRate(double value) {
        return Math.round(value * 10.0) / 10.0;
    }

    private HintResponse fallbackHint(Quest quest, HintRequest request, int hintsUsed) {
        if (request.errorMessage() != null && !request.errorMessage().isBlank()) {
            String firstError = firstMeaningfulLine(request.errorMessage());
            String errorType = extractErrorType(firstError);
            String hint = "先看第一条报错：" + compact(firstError, 140) + "。"
                    + errorTypeHint(errorType);
            return new HintResponse("先修报错", hint, errorNextStep(errorType), Math.min(3, hintsUsed), false, hintsUsed);
        }

        String actual = normalizeOutput(request.output());
        String expected = normalizeOutput(quest.getExpectedOutput());
        if (!actual.isBlank()) {
            if (actual.equals(expected)) {
                return new HintResponse(
                        "可以提交了",
                        "你的运行输出已经和任务目标一致。现在不需要再改代码。",
                        "点击“提交闯关”，把这次结果记录下来。",
                        Math.min(3, hintsUsed),
                        false,
                        hintsUsed
                );
            }
            return outputMismatchHint(quest, actual, expected, hintsUsed);
        }

        String hint = hintsUsed <= 1
                ? conceptHint(quest.getConcept())
                : hintsUsed == 2
                ? "这关的关键是「" + quest.getConcept() + "」。先别整段重写，只找一个最小位置改：变量值、判断条件、循环范围或 print 内容。"
                : "从起始代码重新看一遍，每次只改一行，然后立刻点“运行”确认变化。";
        return new HintResponse("先跑出结果", hint, "让程序先产生一次输出，再和任务目标对照。", Math.min(3, hintsUsed), false, hintsUsed);
    }

    private HintResponse outputMismatchHint(Quest quest, String actual, String expected, int hintsUsed) {
        List<String> actualLines = outputLines(actual);
        List<String> expectedLines = outputLines(expected);
        if (actualLines.size() != expectedLines.size()) {
            String direction = actualLines.size() < expectedLines.size() ? "少了" : "多了";
            return new HintResponse(
                    "先看输出行数",
                    "你现在输出了 " + actualLines.size() + " 行，任务需要 " + expectedLines.size()
                            + " 行。先处理行数问题，通常是 print 写少、写多，或者循环次数不对。",
                    "调整一个 print 或循环范围后，再点一次“运行”。",
                    Math.min(3, hintsUsed),
                    false,
                    hintsUsed
            );
        }

        for (int index = 0; index < actualLines.size(); index++) {
            if (!actualLines.get(index).equals(expectedLines.get(index))) {
                return new HintResponse(
                        "对照第 " + (index + 1) + " 行",
                        "第 " + (index + 1) + " 行输出还没对上。先检查大小写、空格、标点，以及变量算出来的值。"
                                + "不要急着改很多行，先盯住这一行。",
                        "只改影响第 " + (index + 1) + " 行输出的那一小处，然后运行。",
                        Math.min(3, hintsUsed),
                        false,
                        hintsUsed
                );
            }
        }

        return new HintResponse(
                "检查细节",
                "输出看起来很接近了。重点检查行尾空格、换行、标点符号和中英文字符。",
                "复制运行结果逐行对照任务目标，再改一个最小细节。",
                Math.min(3, hintsUsed),
                false,
                hintsUsed
        );
    }

    private List<String> outputLines(String value) {
        if (value == null || value.isBlank()) {
            return List.of();
        }
        return List.of(value.replace("\r\n", "\n").replace('\r', '\n').split("\n"));
    }

    private String conceptHint(String concept) {
        if (concept.contains("print")) {
            return "先确认需要输出几行，再给每一行写一个 print。括号里要放字符串时，记得加引号。";
        }
        if (concept.contains("变量")) {
            return "先把变量盒子里的值放对，再检查 print 里是不是用了这个变量名。变量名要前后一模一样。";
        }
        if (concept.contains("字符串")) {
            return "先看要拼出的文字由哪几段组成，再检查连接符、数字和字符串有没有放在正确位置。";
        }
        if (concept.contains("if") || concept.contains("条件") || concept.contains("elif")) {
            return "先用当前给定的值走一遍判断：它应该进入哪一个分支？再检查这个分支里的 print。";
        }
        if (concept.contains("for") || concept.contains("循环")) {
            return "先想清楚循环要重复几次、每次的值是什么，再检查 range 的起点、终点和步长。";
        }
        if (concept.contains("列表")) {
            return "先确认循环变量代表列表里的一个元素，再检查 print 输出的是不是这个元素。";
        }
        if (concept.contains("函数") || concept.contains("返回值")) {
            return "先看函数应该接收什么、交回什么。函数里面负责计算，函数外面再 print 结果。";
        }
        return "先把任务目标拆成一小步：需要什么值、经过什么判断或计算、最后输出什么。";
    }

    private String extractErrorType(String errorLine) {
        if (errorLine == null || errorLine.isBlank()) {
            return "运行错误";
        }
        Matcher matcher = PYTHON_ERROR_PATTERN.matcher(errorLine);
        return matcher.find() ? matcher.group(1) : "运行错误";
    }

    private String errorTypeHint(String errorType) {
        return switch (errorType) {
            case "SyntaxError" -> " 这通常是语法结构没写完整，比如冒号、括号、引号或逗号。";
            case "IndentationError" -> " 这通常是缩进层级不一致。Python 很在意每一行前面的空格。";
            case "NameError" -> " 这通常是变量名还没定义，或者前后拼写、大小写不一样。";
            case "TypeError" -> " 这通常是把不合适的类型放在一起用了，比如数字和文字直接相加。";
            default -> " 先不用看后面很多行，第一条报错最有价值。";
        };
    }

    private String buildHintPrompt(Quest quest, QuestProgress current, HintRequest request) {
        return """
                学生正在做 Python 闯关练习，需要一个“只推进一步”的提示。

                你的规则：
                1. 不要写完整答案，不要给出可直接复制通关的完整代码。
                2. 不要复述大段概念，只指出最值得检查的一处。
                3. 如果有报错，优先解释第一条报错和下一步检查点。
                4. 如果有输出，优先提示如何对照任务目标，不要直接公布标准答案。
                5. 用学生能听懂的中文，最多 90 字。

                关卡：%s
                目标：%s
                知识点：%s
                当前运行输出：%s
                当前尝试次数：%d
                已用提示次数：%d
                请按这个格式回答：
                观察：...
                提示：...
                下一步：...
                """.formatted(
                quest.getTitle(),
                quest.getObjective(),
                quest.getConcept(),
                request.output() == null || request.output().isBlank() ? "（还没有输出）" : compact(request.output(), 500),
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

    private record ErrorSignature(String errorType, String message, String concept, String questTitle) {
    }

    private record ValidationResult(boolean passed, String message) {
    }
}
