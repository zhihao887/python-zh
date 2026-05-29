<template>
  <article class="admin-table-wrap teacher-ai-preview">
    <div class="table-toolbar teacher-ai-preview-toolbar">
      <div>
        <strong>练习题预览与编辑</strong>
        <span v-if="batch">生成来源 {{ sourceLabel }} · {{ batch.items?.length || 0 }} 道题</span>
        <span v-else>生成后可以在这里逐题编辑</span>
      </div>
      <button class="ghost-button" type="button" :disabled="!selectedItem || saving" @click="saveSelected">
        <Save aria-hidden="true" />
        {{ saving ? '保存中...' : '保存草稿' }}
      </button>
    </div>

    <div v-if="!batch" class="empty-state teacher-ai-empty">
      <FileQuestion aria-hidden="true" />
      <strong>还没有生成题目</strong>
      <span>填写左侧条件后点击生成，系统会先创建一批可编辑草稿。</span>
    </div>

    <section v-else class="teacher-ai-preview-grid">
      <div class="teacher-ai-batch-strip">
        <span>{{ batch.knowledgePoint || '未填写知识点' }}</span>
        <span>{{ batch.difficulty || '未选择难度' }}</span>
        <span>{{ batch.usageScenario || '未选择场景' }}</span>
        <span>{{ batch.items?.length || 0 }} 道题</span>
      </div>

      <div v-if="notice" class="teacher-ai-inline-status">
        {{ notice }}
      </div>

      <div v-if="batch.source !== 'AI'" class="teacher-ai-source-warning">
        <AlertTriangle aria-hidden="true" />
        <div>
          <strong>当前不是 AI 生成结果</strong>
          <span>真实 AI 服务不可用或未返回可解析 JSON，系统展示的是本地模板草稿，仅用于占位和流程测试。</span>
        </div>
      </div>

      <aside class="teacher-ai-list" aria-label="题目列表">
        <div class="teacher-ai-list-head">
          <strong>题目列表</strong>
          <span>{{ selectedIndex + 1 }}/{{ localItems.length }}</span>
        </div>
        <button
          v-for="item in localItems"
          :key="item.id"
          class="teacher-ai-list-item"
          :class="{ active: item.id === selectedId, published: item.publishedQuestId }"
          type="button"
          @click="selectItem(item.id)"
        >
          <span>{{ item.questionType }}</span>
          <strong>{{ item.title || '未命名题目' }}</strong>
          <small v-if="item.publishedQuestId">已发布为关卡 #{{ item.publishedQuestId }}</small>
          <small v-else-if="item.questionType !== '编程题'">课堂题单预览</small>
          <small v-else>可发布为闯关</small>
        </button>
      </aside>

      <form v-if="selectedItem" class="teacher-ai-editor" @submit.prevent="saveSelected">
        <div class="teacher-ai-editor-head">
          <div>
            <span class="tag">{{ selectedItem.questionType }}</span>
            <span v-if="selectedItem.questionType !== '编程题'" class="tag tag-warning">暂不支持发布为闯关关卡</span>
            <span v-else-if="selectedItem.publishedQuestId" class="tag">已发布</span>
          </div>
          <strong>编辑第 {{ selectedIndex + 1 }} 题</strong>
        </div>

        <label class="teacher-ai-field">
          <span>题目标题</span>
          <input v-model="selectedItem.title" type="text" maxlength="160" />
        </label>

        <label class="teacher-ai-field">
          <span>题目描述</span>
          <textarea v-model="selectedItem.prompt" rows="5"></textarea>
        </label>

        <label v-if="selectedItem.questionType === '选择题'" class="teacher-ai-field">
          <span>选项</span>
          <textarea v-model="optionsText" rows="5" placeholder="每行一个选项"></textarea>
        </label>

        <label class="teacher-ai-field">
          <span>答案</span>
          <textarea v-model="selectedItem.answer" rows="3"></textarea>
        </label>

        <label class="teacher-ai-field">
          <span>解析</span>
          <textarea v-model="selectedItem.analysis" rows="4"></textarea>
        </label>

        <label class="teacher-ai-field">
          <span>提示</span>
          <textarea v-model="selectedItem.hint" rows="3"></textarea>
        </label>

        <label class="teacher-ai-field">
          <span>常见错误</span>
          <textarea v-model="mistakesText" rows="4" placeholder="每行一个常见错误"></textarea>
        </label>

        <template v-if="selectedItem.questionType === '编程题'">
          <div class="teacher-ai-code-grid">
            <label class="teacher-ai-field">
              <span>起始代码</span>
              <textarea v-model="selectedItem.starterCode" rows="8" spellcheck="false"></textarea>
            </label>
            <label class="teacher-ai-field">
              <span>参考代码</span>
              <textarea v-model="selectedItem.referenceCode" rows="8" spellcheck="false"></textarea>
            </label>
          </div>

          <label class="teacher-ai-field">
            <span>测试用例</span>
            <textarea v-model="testCasesText" rows="5" placeholder="每行：输入 => 期望输出 => 说明"></textarea>
          </label>

          <label class="teacher-ai-field">
            <span>期望输出</span>
            <textarea v-model="selectedItem.expectedOutput" rows="4" spellcheck="false"></textarea>
          </label>

          <div class="teacher-ai-action-row">
            <button class="ghost-button" type="submit" :disabled="saving">
              <Save aria-hidden="true" />
              {{ saving ? '保存中...' : '保存草稿' }}
            </button>
          </div>

          <div class="teacher-ai-publish-row">
            <label class="teacher-ai-field">
              <span>发布到模块</span>
              <select v-model="selectedModuleId" :disabled="!moduleOptions.length || Boolean(selectedItem.publishedQuestId)">
                <option v-for="module in moduleOptions" :key="module.id" :value="module.id">{{ module.title }}</option>
              </select>
            </label>
            <button
              class="primary-button"
              type="button"
              :disabled="publishing || saving || !selectedModuleId || Boolean(selectedItem.publishedQuestId)"
              @click="publishSelected"
            >
              <Rocket aria-hidden="true" />
              {{ selectedItem.publishedQuestId ? '已发布' : publishing ? '发布中...' : '发布到闯关' }}
            </button>
            <p class="teacher-ai-publish-help">
              发布后学生进入 /learn，会在所选模块末尾看到这个新关卡。只有编程题支持发布。
            </p>
          </div>
        </template>

        <div v-else class="teacher-ai-publish-row teacher-ai-publish-row-disabled">
          <button class="primary-button" type="button" disabled>
            <Rocket aria-hidden="true" />
            暂不支持发布为闯关关卡
          </button>
          <p class="teacher-ai-publish-help">
            这类题目用于教师课堂题单预览。需要进入学生闯关时，请生成或选择编程题。
          </p>
        </div>
      </form>
    </section>
  </article>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { AlertTriangle, FileQuestion, Rocket, Save } from 'lucide-vue-next'

const props = defineProps({
  batch: {
    type: Object,
    default: null
  },
  saving: {
    type: Boolean,
    default: false
  },
  publishing: {
    type: Boolean,
    default: false
  },
  notice: {
    type: String,
    default: ''
  },
  moduleOptions: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['save-item', 'publish-item'])

const localItems = ref([])
const selectedId = ref(null)
const selectedModuleId = ref(null)

const selectedItem = computed(() => localItems.value.find((item) => item.id === selectedId.value) || null)
const selectedIndex = computed(() => Math.max(0, localItems.value.findIndex((item) => item.id === selectedId.value)))
const sourceLabel = computed(() => props.batch?.source === 'AI' ? 'AI 真实生成' : '本地模板占位')

const optionsText = computed({
  get: () => (selectedItem.value?.options || []).join('\n'),
  set: (value) => {
    if (selectedItem.value) {
      selectedItem.value.options = splitLines(value)
    }
  }
})

const mistakesText = computed({
  get: () => (selectedItem.value?.commonMistakes || []).join('\n'),
  set: (value) => {
    if (selectedItem.value) {
      selectedItem.value.commonMistakes = splitLines(value)
    }
  }
})

const testCasesText = computed({
  get: () => (selectedItem.value?.testCases || []).map((item) => {
    return [item.input || '', item.expectedOutput || '', item.description || ''].join(' => ')
  }).join('\n'),
  set: (value) => {
    if (!selectedItem.value) {
      return
    }
    selectedItem.value.testCases = splitLines(value).map((line) => {
      const [input = '', expectedOutput = '', description = ''] = line.split('=>').map((part) => part.trim())
      return { input, expectedOutput, description }
    })
  }
})

watch(
  () => props.batch,
  (batch) => {
    localItems.value = (batch?.items || []).map((item) => ({ ...item }))
    selectedId.value = localItems.value[0]?.id || null
  },
  { immediate: true }
)

watch(
  () => props.moduleOptions,
  (modules) => {
    if (!selectedModuleId.value && modules.length) {
      selectedModuleId.value = modules[0].id
    }
  },
  { immediate: true }
)

function selectItem(itemId) {
  selectedId.value = itemId
}

function saveSelected() {
  if (!selectedItem.value) {
    return
  }
  emit('save-item', { ...selectedItem.value })
}

function publishSelected() {
  if (!selectedItem.value || !selectedModuleId.value) {
    return
  }
  emit('publish-item', {
    item: { ...selectedItem.value },
    moduleId: selectedModuleId.value
  })
}

function splitLines(value) {
  return String(value || '')
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
}
</script>
