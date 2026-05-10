package com.vibecoding.pythonai.learning;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
public class LearningSeedService {
    private final LearningModuleRepository modules;
    private final QuestRepository quests;
    private final AchievementRepository achievements;

    public LearningSeedService(
            LearningModuleRepository modules,
            QuestRepository quests,
            AchievementRepository achievements
    ) {
        this.modules = modules;
        this.quests = quests;
        this.achievements = achievements;
    }

    @Transactional
    public void seedDefaults() {
        List<ModuleSeed> moduleSeeds = List.of(
                new ModuleSeed("basics", "变量能量站", "用 print、变量和输入输出完成第一批 Python 小任务。", "#16a3a3", 1),
                new ModuleSeed("conditions", "判断守门员", "让程序学会根据条件做选择。", "#f9735b", 2),
                new ModuleSeed("loops", "循环星球", "用重复执行解决有规律的问题。", "#f5b73f", 3),
                new ModuleSeed("functions", "函数工坊", "把常用步骤封装成可以反复使用的小工具。", "#4f6bed", 4)
        );

        for (ModuleSeed seed : moduleSeeds) {
            if (!modules.existsByCode(seed.code())) {
                LearningModule module = new LearningModule();
                module.setCode(seed.code());
                module.setTitle(seed.title());
                module.setSummary(seed.summary());
                module.setAccentColor(seed.accentColor());
                module.setDisplayOrder(seed.displayOrder());
                modules.save(module);
            }
        }

        seedQuests();
        seedAchievements();
    }

    private void seedQuests() {
        addQuest("basics-name-badge", "basics", 1, "名字徽章", "学习舱需要给每位学员制作一枚名字徽章。", "输出两行文字：第一行是 Python Explorer，第二行是 Ready to code!", "print 输出", "print(\"Python Explorer\")\nprint(\"Ready to code!\")\n", "Python Explorer\nReady to code!", ValidationType.OUTPUT_EQUALS, "徽章亮起来了，第一段 Python 输出完成。", 20);
        addQuest("basics-variable-box", "basics", 2, "变量魔法盒", "把数字放进变量盒子，再让程序告诉大家结果。", "创建变量 stars = 7，并输出 I collected 7 stars", "变量", "stars = 7\nprint(f\"I collected {stars} stars\")\n", "I collected 7 stars", ValidationType.OUTPUT_EQUALS, "你已经会用变量保存信息了。", 25);
        addQuest("basics-string-combine", "basics", 3, "口令拼接机", "学习舱入口需要组合一个安全口令。", "把 word = Python 和 level = 1 拼成 Python-1", "字符串拼接", "word = \"Python\"\nlevel = 1\nprint(f\"{word}-{level}\")\n", "Python-1", ValidationType.OUTPUT_EQUALS, "口令组合成功，字符串和数字已经能一起工作。", 25);

        addQuest("conditions-score-gate", "conditions", 1, "分数守门员", "训练场会根据分数判断是否过关。", "当 score = 86 时输出 Pass", "if 判断", "score = 86\nif score >= 60:\n    print(\"Pass\")\nelse:\n    print(\"Try again\")\n", "Pass", ValidationType.OUTPUT_EQUALS, "守门员放行了，你掌握了最基础的 if。", 30);
        addQuest("conditions-weather-choice", "conditions", 2, "天气装备箱", "根据天气挑选合适的装备。", "当 weather = rain 时输出 Take umbrella", "条件分支", "weather = \"rain\"\nif weather == \"rain\":\n    print(\"Take umbrella\")\nelse:\n    print(\"Enjoy sunshine\")\n", "Take umbrella", ValidationType.OUTPUT_EQUALS, "装备选择正确，条件表达式生效。", 30);
        addQuest("conditions-number-signal", "conditions", 3, "数字信号灯", "判断一个数字是正数、负数还是零。", "当 number = -3 时输出 Negative", "elif 分支", "number = -3\nif number > 0:\n    print(\"Positive\")\nelif number < 0:\n    print(\"Negative\")\nelse:\n    print(\"Zero\")\n", "Negative", ValidationType.OUTPUT_EQUALS, "三路分支已经连通。", 35);

        addQuest("loops-countdown", "loops", 1, "发射倒计时", "火箭准备出发，需要倒数提示。", "用循环输出 3、2、1、Go!", "for 循环", "for number in range(3, 0, -1):\n    print(number)\nprint(\"Go!\")\n", "3\n2\n1\nGo!", ValidationType.OUTPUT_EQUALS, "倒计时完成，循环节奏已经建立。", 35);
        addQuest("loops-star-tower", "loops", 2, "星星塔", "用循环搭一座三层星星塔。", "输出一层、两层、三层星星", "循环模式", "for level in range(1, 4):\n    print(\"*\" * level)\n", "*\n**\n***", ValidationType.OUTPUT_EQUALS, "星星塔搭好了，你看到了循环和字符串重复的配合。", 40);
        addQuest("loops-list-patrol", "loops", 3, "清单巡逻队", "巡逻队要依次读出补给清单。", "遍历 items 并输出每个物品", "列表遍历", "items = [\"book\", \"pen\", \"snack\"]\nfor item in items:\n    print(item)\n", "book\npen\nsnack", ValidationType.OUTPUT_EQUALS, "清单巡逻完成，列表遍历过关。", 40);

        addQuest("functions-greeting", "functions", 1, "问候小工厂", "把问候动作封装成一个函数。", "定义 greet(name)，调用后输出 Hello, Ada!", "函数定义", "def greet(name):\n    print(f\"Hello, {name}!\")\n\ngreet(\"Ada\")\n", "Hello, Ada!", ValidationType.OUTPUT_EQUALS, "函数工厂启动了，重复动作可以被封装。", 45);
        addQuest("functions-double", "functions", 2, "双倍能量器", "能量器会把数字变成两倍。", "定义 double(number)，输出 double(6) 的结果 12", "返回值", "def double(number):\n    return number * 2\n\nprint(double(6))\n", "12", ValidationType.OUTPUT_EQUALS, "双倍能量正常返回，你掌握了 return。", 45);
        addQuest("functions-score-list", "functions", 3, "成绩统计员", "统计员要算出三次练习的总分。", "定义 total(scores)，输出 [8, 9, 10] 的总和 27", "函数与列表", "def total(scores):\n    result = 0\n    for score in scores:\n        result = result + score\n    return result\n\nprint(total([8, 9, 10]))\n", "27", ValidationType.OUTPUT_EQUALS, "总分统计完成，函数和循环已经能组合使用。", 50);
    }

    private void addQuest(
            String code,
            String moduleCode,
            int order,
            String title,
            String story,
            String objective,
            String concept,
            String starterCode,
            String expectedOutput,
            ValidationType validationType,
            String successMessage,
            int xpReward
    ) {
        if (quests.existsByCode(code)) {
            return;
        }

        LearningModule module = modules.findByCode(moduleCode).orElseThrow();
        Quest quest = new Quest();
        quest.setCode(code);
        quest.setModule(module);
        quest.setDisplayOrder(order);
        quest.setTitle(title);
        quest.setStory(story);
        quest.setObjective(objective);
        quest.setConcept(concept);
        quest.setStarterCode(starterCode);
        quest.setExpectedOutput(expectedOutput);
        quest.setValidationType(validationType);
        quest.setSuccessMessage(successMessage);
        quest.setXpReward(xpReward);
        quests.save(quest);
    }

    private void seedAchievements() {
        addAchievement("first-quest", "第一枚星章", "完成任意一个关卡。", "Sparkles", "#f5b73f", AchievementType.FIRST_COMPLETION, 1);
        addAchievement("five-quests", "连续探索者", "累计完成 5 个关卡。", "Route", "#16a3a3", AchievementType.COMPLETED_QUESTS, 5);
        addAchievement("twelve-quests", "Python 小队长", "完成全部 12 个种子关卡。", "Trophy", "#4f6bed", AchievementType.COMPLETED_QUESTS, 12);
        addAchievement("three-stars", "三星观察员", "获得 3 个三星关卡。", "Star", "#f9735b", AchievementType.THREE_STAR_QUESTS, 3);
    }

    private void addAchievement(
            String code,
            String title,
            String description,
            String iconName,
            String color,
            AchievementType type,
            int thresholdValue
    ) {
        if (achievements.existsByCode(code)) {
            return;
        }
        Achievement achievement = new Achievement();
        achievement.setCode(code);
        achievement.setTitle(title);
        achievement.setDescription(description);
        achievement.setIconName(iconName);
        achievement.setColor(color);
        achievement.setType(type);
        achievement.setThresholdValue(thresholdValue);
        achievements.save(achievement);
    }

    private record ModuleSeed(String code, String title, String summary, String accentColor, int displayOrder) {
    }
}
