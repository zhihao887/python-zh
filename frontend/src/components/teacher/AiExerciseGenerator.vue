<template>
  <article class="admin-table-wrap teacher-ai-generator">
    <div class="table-toolbar teacher-ai-generator-toolbar">
      <div>
        <strong>AI 出题设置</strong>
        <span>选择课堂目标后生成可编辑练习草稿</span>
      </div>
    </div>

    <form class="teacher-ai-form" @submit.prevent="submit">
      <label class="teacher-ai-field">
        <span>知识点</span>
        <input v-model.trim="form.knowledgePoint" type="text" placeholder="例如：for 循环、列表遍历、函数返回值" maxlength="120" />
      </label>

      <fieldset class="teacher-ai-field teacher-ai-choice-field">
        <legend>题型</legend>
        <div class="teacher-ai-checkbox-grid">
          <label
            v-for="type in questionTypes"
            :key="type"
            class="teacher-ai-check"
            :class="{ active: form.questionTypes.includes(type) }"
          >
            <input v-model="form.questionTypes" type="checkbox" :value="type" />
            <span>{{ type }}</span>
          </label>
        </div>
      </fieldset>

      <div class="teacher-ai-field">
        <span>难度</span>
        <div class="teacher-ai-segmented" role="group" aria-label="难度">
          <button
            v-for="item in difficulties"
            :key="item"
            type="button"
            :class="{ active: form.difficulty === item }"
            @click="form.difficulty = item"
          >
            {{ item }}
          </button>
        </div>
      </div>

      <div class="teacher-ai-field">
        <span>数量</span>
        <div class="teacher-ai-stepper">
          <button type="button" :disabled="form.quantity <= 1" @click="adjustQuantity(-1)">-</button>
          <input v-model.number="form.quantity" type="number" min="1" max="10" />
          <button type="button" :disabled="form.quantity >= 10" @click="adjustQuantity(1)">+</button>
        </div>
      </div>

      <div class="teacher-ai-field">
        <span>使用场景</span>
        <div class="teacher-ai-scenario-grid" role="group" aria-label="使用场景">
          <button
            v-for="item in usageScenarios"
            :key="item"
            type="button"
            :class="{ active: form.usageScenario === item }"
            @click="form.usageScenario = item"
          >
            {{ item }}
          </button>
        </div>
      </div>

      <div class="teacher-ai-form-summary">
        <span>{{ form.difficulty }}</span>
        <span>{{ form.quantity }} 道</span>
        <span>{{ form.usageScenario }}</span>
        <span>{{ selectedTypeText }}</span>
      </div>

      <p v-if="formError" class="form-error">{{ formError }}</p>

      <button class="primary-button teacher-ai-submit" type="submit" :disabled="loading">
        <Sparkles aria-hidden="true" />
        {{ loading ? '正在生成...' : '生成练习草稿' }}
      </button>
    </form>
  </article>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { Sparkles } from 'lucide-vue-next'

const props = defineProps({
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['generate'])

const questionTypes = ['选择题', '填空题', '代码改错题', '编程题']
const difficulties = ['入门', '基础', '提升']
const usageScenarios = ['课前导入', '课堂练习', '课后小测', '错题巩固']

const form = reactive({
  knowledgePoint: 'for 循环',
  questionTypes: ['选择题', '编程题'],
  difficulty: '基础',
  quantity: 4,
  usageScenario: '课堂练习'
})
const formError = ref('')
const selectedTypeText = computed(() => form.questionTypes.length ? form.questionTypes.join(' / ') : '未选择题型')

function adjustQuantity(delta) {
  form.quantity = Math.min(10, Math.max(1, Number(form.quantity || 1) + delta))
}

function submit() {
  formError.value = ''
  if (!form.knowledgePoint) {
    formError.value = '请先填写知识点'
    return
  }
  if (!form.questionTypes.length) {
    formError.value = '请至少选择一种题型'
    return
  }
  if (form.quantity < 1 || form.quantity > 10) {
    formError.value = '数量需要在 1 到 10 之间'
    return
  }

  emit('generate', {
    knowledgePoint: form.knowledgePoint,
    questionTypes: [...form.questionTypes],
    difficulty: form.difficulty,
    quantity: form.quantity,
    usageScenario: form.usageScenario
  })
}
</script>
