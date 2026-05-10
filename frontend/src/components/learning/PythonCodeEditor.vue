<template>
  <div ref="editorEl" class="code-editor" />
</template>

<script setup>
import { EditorView, basicSetup } from 'codemirror'
import { python } from '@codemirror/lang-python'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue'])
const editorEl = ref(null)
let editorView = null
let syncingFromParent = false

onMounted(() => {
  editorView = new EditorView({
    doc: props.modelValue,
    extensions: [
      basicSetup,
      python(),
      EditorView.lineWrapping,
      EditorView.editable.of(!props.disabled),
      EditorView.theme({
        '&': {
          minHeight: '100%',
          height: '100%',
          fontSize: '14px'
        },
        '.cm-scroller': {
          fontFamily: '"JetBrains Mono", "Cascadia Code", Consolas, monospace'
        },
        '.cm-content': {
          padding: '14px 0'
        },
        '.cm-gutters': {
          backgroundColor: '#102235',
          color: '#83a2b9',
          borderRight: '1px solid rgba(255,255,255,0.08)'
        },
        '.cm-activeLineGutter, .cm-activeLine': {
          backgroundColor: 'rgba(22, 163, 163, 0.12)'
        },
        '&.cm-focused': {
          outline: 'none'
        }
      }),
      EditorView.updateListener.of((update) => {
        if (update.docChanged && !syncingFromParent) {
          emit('update:modelValue', update.state.doc.toString())
        }
      })
    ],
    parent: editorEl.value
  })
})

watch(
  () => props.modelValue,
  (nextValue) => {
    if (!editorView || nextValue === editorView.state.doc.toString()) {
      return
    }
    syncingFromParent = true
    editorView.dispatch({
      changes: {
        from: 0,
        to: editorView.state.doc.length,
        insert: nextValue
      }
    })
    syncingFromParent = false
  }
)

onBeforeUnmount(() => {
  editorView?.destroy()
})
</script>
