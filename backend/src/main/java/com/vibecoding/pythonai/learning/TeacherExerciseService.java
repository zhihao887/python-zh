package com.vibecoding.pythonai.learning;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.vibecoding.pythonai.agent.AgentClient;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseBatchDto;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseBatchSummaryDto;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseGenerationRequest;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseItemDto;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExerciseItemUpdateRequest;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExercisePublishRequest;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.ExercisePublishResponse;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.TeacherModuleOptionDto;
import com.vibecoding.pythonai.learning.TeacherExerciseDtos.TestCaseDto;
import com.vibecoding.pythonai.user.User;
import com.vibecoding.pythonai.user.UserRepository;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.ThreadLocalRandom;

@Service
public class TeacherExerciseService {
    private static final Set<String> SUPPORTED_TYPES = Set.of("选择题", "填空题", "代码改错题", "编程题");
    private static final String PROGRAMMING_TYPE = "编程题";

    private final UserRepository users;
    private final LearningModuleRepository modules;
    private final QuestRepository quests;
    private final TeacherExerciseBatchRepository batches;
    private final TeacherExerciseItemRepository items;
    private final AgentClient agentClient;
    private final ObjectMapper objectMapper;

    public TeacherExerciseService(
            UserRepository users,
            LearningModuleRepository modules,
            QuestRepository quests,
            TeacherExerciseBatchRepository batches,
            TeacherExerciseItemRepository items,
            AgentClient agentClient,
            ObjectMapper objectMapper
    ) {
        this.users = users;
        this.modules = modules;
        this.quests = quests;
        this.batches = batches;
        this.items = items;
        this.agentClient = agentClient;
        this.objectMapper = objectMapper;
    }

    @Transactional
    public ExerciseBatchDto generate(Long teacherId, ExerciseGenerationRequest request) {
        User teacher = requireUser(teacherId);
        List<String> questionTypes = sanitizeQuestionTypes(request.questionTypes());
        int quantity = Math.max(1, Math.min(10, request.quantity()));

        GenerationResult generated = generateWithAi(teacherId, request, questionTypes, quantity)
                .orElseGet(() -> new GenerationResult(
                        fallbackItems(request.knowledgePoint(), questionTypes, request.difficulty(), quantity, request.usageScenario()),
                        ExerciseGenerationSource.FALLBACK
                ));

        List<GeneratedExercise> generatedItems = new ArrayList<>(generated.items());
        if (generatedItems.size() < quantity) {
            generatedItems.addAll(fallbackItems(
                    request.knowledgePoint(),
                    questionTypes,
                    request.difficulty(),
                    quantity - generatedItems.size(),
                    request.usageScenario()
            ));
        }
        if (generatedItems.size() > quantity) {
            generatedItems = generatedItems.subList(0, quantity);
        }

        TeacherExerciseBatch batch = new TeacherExerciseBatch();
        batch.setTeacher(teacher);
        batch.setKnowledgePoint(request.knowledgePoint().trim());
        batch.setQuestionTypesJson(writeJson(questionTypes));
        batch.setDifficulty(request.difficulty().trim());
        batch.setQuantity(quantity);
        batch.setUsageScenario(request.usageScenario().trim());
        batch.setSource(generated.source());
        batches.save(batch);

        int displayOrder = 1;
        for (GeneratedExercise generatedItem : generatedItems) {
            TeacherExerciseItem item = new TeacherExerciseItem();
            item.setBatch(batch);
            item.setDisplayOrder(displayOrder++);
            applyGenerated(item, generatedItem);
            items.save(item);
        }
        batch.touch();
        batches.save(batch);

        return batchDto(batch);
    }

    @Transactional(readOnly = true)
    public List<ExerciseBatchSummaryDto> listBatches(Long teacherId) {
        User teacher = requireUser(teacherId);
        return batches.findTop20ByTeacherOrderByUpdatedAtDesc(teacher).stream()
                .map(this::summaryDto)
                .toList();
    }

    @Transactional(readOnly = true)
    public ExerciseBatchDto getBatch(Long teacherId, Long batchId) {
        TeacherExerciseBatch batch = requireOwnedBatch(teacherId, batchId);
        return batchDto(batch);
    }

    @Transactional
    public ExerciseItemDto updateItem(Long teacherId, Long itemId, ExerciseItemUpdateRequest request) {
        TeacherExerciseItem item = requireOwnedItem(teacherId, itemId);
        item.setQuestionType(normalizeQuestionType(request.questionType()));
        item.setTitle(request.title().trim());
        item.setPrompt(request.prompt().trim());
        item.setOptionsJson(writeJson(nullToList(request.options())));
        item.setAnswer(request.answer().trim());
        item.setAnalysis(request.analysis().trim());
        item.setHint(request.hint().trim());
        item.setCommonMistakesJson(writeJson(nullToList(request.commonMistakes())));
        item.setStarterCode(blankToNull(request.starterCode()));
        item.setReferenceCode(blankToNull(request.referenceCode()));
        item.setTestCasesJson(writeJson(nullToList(request.testCases())));
        item.setExpectedOutput(blankToNull(request.expectedOutput()));
        items.save(item);
        item.getBatch().touch();
        batches.save(item.getBatch());
        return itemDto(item);
    }

    @Transactional
    public ExercisePublishResponse publish(Long teacherId, Long itemId, ExercisePublishRequest request) {
        TeacherExerciseItem item = requireOwnedItem(teacherId, itemId);
        if (!PROGRAMMING_TYPE.equals(item.getQuestionType())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Only programming exercises can be published as quests");
        }

        LearningModule module = modules.findById(request.moduleId())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Learning module not found"));
        String questCode = "ai-" + item.getBatch().getId() + "-" + item.getId();

        if (item.getPublishedQuest() != null) {
            Quest published = item.getPublishedQuest();
            return new ExercisePublishResponse(published.getId(), published.getCode(), published.getTitle(), true);
        }

        Optional<Quest> existing = quests.findByCode(questCode);
        if (existing.isPresent()) {
            Quest published = existing.get();
            item.setPublishedQuest(published);
            item.setPublishedAt(Instant.now());
            items.save(item);
            return new ExercisePublishResponse(published.getId(), published.getCode(), published.getTitle(), true);
        }

        Quest quest = new Quest();
        quest.setModule(module);
        quest.setCode(questCode);
        quest.setTitle(compact(item.getTitle(), 120));
        quest.setStory(compact(item.getPrompt(), 600));
        quest.setObjective("完成这道由教师生成的编程练习，并输出标准结果。");
        quest.setConcept(compact(item.getBatch().getKnowledgePoint(), 80));
        quest.setStarterCode(nullToDefault(item.getStarterCode(), "# 在这里完成代码\n"));
        quest.setExpectedOutput(nullToDefault(item.getExpectedOutput(), item.getAnswer()).trim());
        quest.setValidationType(ValidationType.OUTPUT_EQUALS);
        quest.setAssertScript(null);
        quest.setSuccessMessage("这道教师发布的练习已经通过。");
        quest.setDisplayOrder(nextDisplayOrder(module));
        quest.setXpReward(xpReward(item.getBatch().getDifficulty()));
        quests.save(quest);

        item.setPublishedQuest(quest);
        item.setPublishedAt(Instant.now());
        items.save(item);
        item.getBatch().touch();
        batches.save(item.getBatch());

        return new ExercisePublishResponse(quest.getId(), quest.getCode(), quest.getTitle(), false);
    }

    @Transactional(readOnly = true)
    public List<TeacherModuleOptionDto> moduleOptions() {
        return modules.findAllByOrderByDisplayOrderAsc().stream()
                .map(module -> new TeacherModuleOptionDto(module.getId(), module.getCode(), module.getTitle()))
                .toList();
    }

    private Optional<GenerationResult> generateWithAi(
            Long teacherId,
            ExerciseGenerationRequest request,
            List<String> questionTypes,
            int quantity
    ) {
        try {
            String answer = agentClient.generateExercises(teacherId, buildGenerationPrompt(request, questionTypes, quantity));
            List<GeneratedExercise> parsed = parseGeneratedExercises(answer, questionTypes);
            if (parsed.isEmpty()) {
                return Optional.empty();
            }
            return Optional.of(new GenerationResult(parsed, ExerciseGenerationSource.AI));
        } catch (RuntimeException ex) {
            return Optional.empty();
        }
    }

    private String buildGenerationPrompt(ExerciseGenerationRequest request, List<String> questionTypes, int quantity) {
        return """
                你是 Python 初学者课程的教师助教。请严格返回 JSON，不要返回解释文字。

                生成 %d 道课堂练习，面向 Python 初学者。
                知识点：%s
                题型范围：%s
                难度：%s
                使用场景：%s

                返回格式必须是：
                {
                  "items": [
                    {
                      "questionType": "选择题/填空题/代码改错题/编程题",
                      "title": "...",
                      "prompt": "...",
                      "options": ["A. ...", "B. ..."],
                      "answer": "...",
                      "analysis": "...",
                      "hint": "...",
                      "commonMistakes": ["..."],
                      "starterCode": "...",
                      "referenceCode": "...",
                      "testCases": [{"input": "", "expectedOutput": "...", "description": "..."}],
                      "expectedOutput": "..."
                    }
                  ]
                }
                非编程题的代码字段可以为空数组或空字符串。所有字段都要适合课堂直接预览和编辑。
                """.formatted(quantity, request.knowledgePoint(), questionTypes, request.difficulty(), request.usageScenario());
    }

    private List<GeneratedExercise> parseGeneratedExercises(String answer, List<String> fallbackTypes) {
        String payload = extractJsonPayload(answer);
        if (payload == null || payload.isBlank()) {
            return List.of();
        }

        try {
            JsonNode root = objectMapper.readTree(payload);
            JsonNode array = root.isArray() ? root : firstArray(root, "items", "exercises", "questions");
            if (array == null || !array.isArray()) {
                return List.of();
            }

            List<GeneratedExercise> parsed = new ArrayList<>();
            for (JsonNode node : array) {
                String questionType = normalizeQuestionType(text(node, "questionType", "type"));
                if (questionType.isBlank()) {
                    questionType = fallbackTypes.get(parsed.size() % fallbackTypes.size());
                }
                parsed.add(new GeneratedExercise(
                        questionType,
                        nullToDefault(text(node, "title"), questionType + "练习"),
                        nullToDefault(text(node, "prompt", "question", "description"), "请完成这道练习。"),
                        stringList(node.get("options")),
                        nullToDefault(text(node, "answer"), "参考答案待补充"),
                        nullToDefault(text(node, "analysis", "explanation"), "先观察题目要求，再对照知识点分析。"),
                        nullToDefault(text(node, "hint"), "先拆成最小一步，再写代码或作答。"),
                        stringList(first(node, "commonMistakes", "common_mistakes")),
                        blankToNull(text(node, "starterCode", "starter_code")),
                        blankToNull(text(node, "referenceCode", "reference_code")),
                        testCases(first(node, "testCases", "test_cases")),
                        blankToNull(text(node, "expectedOutput", "expected_output"))
                ));
            }
            return parsed;
        } catch (JsonProcessingException ex) {
            return List.of();
        }
    }

    private String extractJsonPayload(String answer) {
        if (answer == null || answer.isBlank()) {
            return null;
        }

        String text = answer.trim();
        int fenceStart = text.indexOf("```");
        if (fenceStart >= 0) {
            int contentStart = text.indexOf('\n', fenceStart + 3);
            int fenceEnd = text.indexOf("```", contentStart > 0 ? contentStart : fenceStart + 3);
            if (contentStart > 0 && fenceEnd > contentStart) {
                return text.substring(contentStart + 1, fenceEnd).trim();
            }
        }

        if (text.startsWith("{") || text.startsWith("[")) {
            return text;
        }

        int objectStart = firstJsonStart(text);
        if (objectStart < 0) {
            return null;
        }
        int objectEnd = matchingJsonEnd(text, objectStart);
        return objectEnd < 0 ? null : text.substring(objectStart, objectEnd + 1);
    }

    private int firstJsonStart(String text) {
        int object = text.indexOf('{');
        int array = text.indexOf('[');
        if (object < 0) {
            return array;
        }
        if (array < 0) {
            return object;
        }
        return Math.min(object, array);
    }

    private int matchingJsonEnd(String text, int start) {
        char open = text.charAt(start);
        char close = open == '{' ? '}' : ']';
        int depth = 0;
        boolean inString = false;
        boolean escaped = false;
        for (int index = start; index < text.length(); index++) {
            char ch = text.charAt(index);
            if (escaped) {
                escaped = false;
                continue;
            }
            if (ch == '\\') {
                escaped = true;
                continue;
            }
            if (ch == '"') {
                inString = !inString;
                continue;
            }
            if (inString) {
                continue;
            }
            if (ch == open) {
                depth++;
            } else if (ch == close) {
                depth--;
                if (depth == 0) {
                    return index;
                }
            }
        }
        return -1;
    }

    private List<GeneratedExercise> fallbackItems(
            String knowledgePoint,
            List<String> questionTypes,
            String difficulty,
            int quantity,
            String usageScenario
    ) {
        List<GeneratedExercise> generated = new ArrayList<>();
        int variantStart = ThreadLocalRandom.current().nextInt(1000);
        for (int index = 0; index < quantity; index++) {
            String type = questionTypes.get(index % questionTypes.size());
            generated.add(fallbackItem(type, knowledgePoint, difficulty, usageScenario, index + 1, variantStart + index));
        }
        return generated;
    }

    private GeneratedExercise fallbackItem(
            String questionType,
            String knowledgePoint,
            String difficulty,
            String usageScenario,
            int index,
            int variant
    ) {
        String scene = pick(List.of("学习舱", "补给站", "成绩板", "任务清单"), variant);
        String action = pick(List.of("点亮", "记录", "检查", "整理"), variant + 1);
        String sampleText = knowledgePoint + " " + pick(List.of("ready", "start", "ok", "done"), variant + 2);
        String levelText = pick(List.of("Level 1", "Mission A", difficulty + " practice", usageScenario), variant + 3);
        String prefix = knowledgePoint + " " + questionType + " " + index + "-" + Math.floorMod(variant, 97);
        return switch (questionType) {
            case "选择题" -> new GeneratedExercise(
                    questionType,
                    prefix,
                    "在" + usageScenario + "中，下面哪一项能正确让 Python " + action + "「" + sampleText + "」？",
                    List.of(
                            "A. print(\"" + sampleText + "\")",
                            "B. print " + sampleText,
                            "C. echo(\"" + sampleText + "\")",
                            "D. console.log(\"" + sampleText + "\")"
                    ),
                    "A",
                    "Python 调用函数需要函数名和括号，字符串要写在引号中。",
                    "先找出符合 Python 语法的一项。",
                    List.of("忘记括号", "把 JavaScript 或命令行写法混进 Python"),
                    null,
                    null,
                    List.of(),
                    null
            );
            case "填空题" -> new GeneratedExercise(
                    questionType,
                    prefix,
                    "补全代码，让程序输出「" + sampleText + "」。\nprint(____)",
                    List.of(),
                    "\"" + sampleText + "\"",
                    "print 的括号里可以放字符串，字符串要用引号包起来。",
                    "空格和引号也算答案的一部分。",
                    List.of("漏写引号", "把中文标点写进代码"),
                    null,
                    null,
                    List.of(),
                    null
            );
            case "代码改错题" -> new GeneratedExercise(
                    questionType,
                    prefix,
                    "找出并修正这段代码的错误，让它输出「" + sampleText + "」：\nprint(" + scene + ")",
                    List.of(),
                    "print(\"" + sampleText + "\")",
                    "要输出固定文字时，文字必须用引号括起来，否则 Python 会当作变量名。",
                    "先判断括号里的内容是文字还是变量。",
                    List.of("把文字当变量", "只看输出目标不检查语法"),
                    "print(" + scene + ")\n",
                    "print(\"" + sampleText + "\")\n",
                    List.of(new TestCaseDto("", sampleText, difficulty + "改错检查")),
                    sampleText
            );
            default -> new GeneratedExercise(
                    "编程题",
                    prefix,
                    "编写程序，输出两行内容：第一行是「" + sampleText + "」，第二行是「" + levelText + "」。",
                    List.of(),
                    sampleText + "\n" + levelText,
                    "这道题练习连续输出多行文本，每一行使用一个 print 更清晰。",
                    "先写出第一行 print，再复制一行修改输出内容。",
                    List.of("只输出一行", "大小写或空格和期望输出不一致"),
                    "# 输出任务文本\nprint(\"...\")\n# 输出关卡文本\nprint(\"...\")\n",
                    "print(\"" + sampleText + "\")\nprint(\"" + levelText + "\")\n",
                    List.of(new TestCaseDto("", sampleText + "\n" + levelText, usageScenario)),
                    sampleText + "\n" + levelText
            );
        };
    }

    private void applyGenerated(TeacherExerciseItem item, GeneratedExercise generated) {
        item.setQuestionType(normalizeQuestionType(generated.questionType()));
        item.setTitle(compact(nullToDefault(generated.title(), item.getQuestionType() + "练习"), 160));
        item.setPrompt(nullToDefault(generated.prompt(), "请完成这道练习。"));
        item.setOptionsJson(writeJson(nullToList(generated.options())));
        item.setAnswer(nullToDefault(generated.answer(), "参考答案待补充"));
        item.setAnalysis(nullToDefault(generated.analysis(), "先观察题目要求，再对照知识点分析。"));
        item.setHint(nullToDefault(generated.hint(), "先拆成最小一步。"));
        item.setCommonMistakesJson(writeJson(nullToList(generated.commonMistakes())));
        item.setStarterCode(blankToNull(generated.starterCode()));
        item.setReferenceCode(blankToNull(generated.referenceCode()));
        item.setTestCasesJson(writeJson(nullToList(generated.testCases())));
        item.setExpectedOutput(blankToNull(generated.expectedOutput()));
    }

    private User requireUser(Long userId) {
        return users.findById(userId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found"));
    }

    private TeacherExerciseBatch requireOwnedBatch(Long teacherId, Long batchId) {
        TeacherExerciseBatch batch = batches.findById(batchId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Exercise batch not found"));
        if (!batch.getTeacher().getId().equals(teacherId)) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Exercise batch not found");
        }
        return batch;
    }

    private TeacherExerciseItem requireOwnedItem(Long teacherId, Long itemId) {
        TeacherExerciseItem item = items.findById(itemId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Exercise item not found"));
        if (!item.getBatch().getTeacher().getId().equals(teacherId)) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Exercise item not found");
        }
        return item;
    }

    private ExerciseBatchDto batchDto(TeacherExerciseBatch batch) {
        return new ExerciseBatchDto(
                batch.getId(),
                batch.getTeacher().getUsername(),
                batch.getKnowledgePoint(),
                readStringList(batch.getQuestionTypesJson()),
                batch.getDifficulty(),
                batch.getQuantity(),
                batch.getUsageScenario(),
                batch.getSource().name(),
                items.findByBatchOrderByDisplayOrderAsc(batch).stream().map(this::itemDto).toList(),
                batch.getCreatedAt(),
                batch.getUpdatedAt()
        );
    }

    private ExerciseBatchSummaryDto summaryDto(TeacherExerciseBatch batch) {
        return new ExerciseBatchSummaryDto(
                batch.getId(),
                batch.getKnowledgePoint(),
                readStringList(batch.getQuestionTypesJson()),
                batch.getDifficulty(),
                batch.getQuantity(),
                batch.getUsageScenario(),
                batch.getSource().name(),
                items.countByBatch(batch),
                items.countByBatchAndPublishedQuestIsNotNull(batch),
                batch.getCreatedAt(),
                batch.getUpdatedAt()
        );
    }

    private ExerciseItemDto itemDto(TeacherExerciseItem item) {
        Quest published = item.getPublishedQuest();
        return new ExerciseItemDto(
                item.getId(),
                item.getBatch().getId(),
                item.getDisplayOrder(),
                item.getQuestionType(),
                item.getTitle(),
                item.getPrompt(),
                readStringList(item.getOptionsJson()),
                item.getAnswer(),
                item.getAnalysis(),
                item.getHint(),
                readStringList(item.getCommonMistakesJson()),
                item.getStarterCode(),
                item.getReferenceCode(),
                readTestCases(item.getTestCasesJson()),
                item.getExpectedOutput(),
                PROGRAMMING_TYPE.equals(item.getQuestionType()),
                published == null ? null : published.getId(),
                item.getPublishedAt(),
                item.getCreatedAt(),
                item.getUpdatedAt()
        );
    }

    private int nextDisplayOrder(LearningModule module) {
        return quests.findByModuleOrderByDisplayOrderAsc(module).stream()
                .mapToInt(Quest::getDisplayOrder)
                .max()
                .orElse(0) + 1;
    }

    private int xpReward(String difficulty) {
        return switch (difficulty) {
            case "提升" -> 45;
            case "基础" -> 35;
            default -> 25;
        };
    }

    private List<String> sanitizeQuestionTypes(List<String> values) {
        LinkedHashSet<String> result = new LinkedHashSet<>();
        if (values != null) {
            for (String value : values) {
                String normalized = normalizeQuestionType(value);
                if (!normalized.isBlank()) {
                    result.add(normalized);
                }
            }
        }
        if (result.isEmpty()) {
            result.add(PROGRAMMING_TYPE);
        }
        return List.copyOf(result);
    }

    private String normalizeQuestionType(String value) {
        if (value == null || value.isBlank()) {
            return "";
        }
        String trimmed = value.trim();
        return SUPPORTED_TYPES.contains(trimmed) ? trimmed : PROGRAMMING_TYPE;
    }

    private String writeJson(Object value) {
        try {
            return objectMapper.writeValueAsString(value == null ? List.of() : value);
        } catch (JsonProcessingException ex) {
            return "[]";
        }
    }

    private List<String> readStringList(String json) {
        if (json == null || json.isBlank()) {
            return List.of();
        }
        try {
            return objectMapper.readValue(json, new TypeReference<>() {
            });
        } catch (JsonProcessingException ex) {
            return List.of();
        }
    }

    private List<TestCaseDto> readTestCases(String json) {
        if (json == null || json.isBlank()) {
            return List.of();
        }
        try {
            return objectMapper.readValue(json, new TypeReference<>() {
            });
        } catch (JsonProcessingException ex) {
            return List.of();
        }
    }

    private JsonNode firstArray(JsonNode root, String... names) {
        for (String name : names) {
            JsonNode value = root.get(name);
            if (value != null && value.isArray()) {
                return value;
            }
        }
        return null;
    }

    private JsonNode first(JsonNode root, String... names) {
        for (String name : names) {
            JsonNode value = root.get(name);
            if (value != null && !value.isNull()) {
                return value;
            }
        }
        return null;
    }

    private String text(JsonNode root, String... names) {
        JsonNode node = first(root, names);
        return node == null ? "" : node.asText("");
    }

    private List<String> stringList(JsonNode node) {
        if (node == null || !node.isArray()) {
            return List.of();
        }
        List<String> values = new ArrayList<>();
        for (JsonNode item : node) {
            String value = item.asText("");
            if (!value.isBlank()) {
                values.add(value.trim());
            }
        }
        return values;
    }

    private List<TestCaseDto> testCases(JsonNode node) {
        if (node == null || !node.isArray()) {
            return List.of();
        }
        List<TestCaseDto> values = new ArrayList<>();
        for (JsonNode item : node) {
            values.add(new TestCaseDto(
                    text(item, "input"),
                    text(item, "expectedOutput", "expected_output"),
                    text(item, "description")
            ));
        }
        return values;
    }

    private static <T> List<T> nullToList(List<T> values) {
        return values == null ? List.of() : values;
    }

    private static String nullToDefault(String value, String defaultValue) {
        return value == null || value.isBlank() ? defaultValue : value;
    }

    private static String blankToNull(String value) {
        return value == null || value.isBlank() ? null : value;
    }

    private static String compact(String value, int limit) {
        if (value == null) {
            return "";
        }
        String compact = value.trim();
        return compact.length() <= limit ? compact : compact.substring(0, limit);
    }

    private static String pick(List<String> values, int index) {
        if (values == null || values.isEmpty()) {
            return "";
        }
        return values.get(Math.floorMod(index, values.size()));
    }

    private record GenerationResult(List<GeneratedExercise> items, ExerciseGenerationSource source) {
    }

    private record GeneratedExercise(
            String questionType,
            String title,
            String prompt,
            List<String> options,
            String answer,
            String analysis,
            String hint,
            List<String> commonMistakes,
            String starterCode,
            String referenceCode,
            List<TestCaseDto> testCases,
            String expectedOutput
    ) {
    }
}
