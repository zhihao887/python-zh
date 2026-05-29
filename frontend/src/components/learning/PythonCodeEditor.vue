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
          backgroundColor: '#0f2233',
          color: '#e8f6f7',
          minHeight: '100%',
          height: '100%',
          fontSize: '15px',
          letterSpacing: '0'
        },
        '.cm-scroller': {
          fontFamily: '"Cascadia Code", "JetBrains Mono", Consolas, monospace',
          lineHeight: '1.72'
        },
        '.cm-content': {
          caretColor: '#f5b73f',
          minHeight: '100%',
          padding: '16px 0'
        },
        '.cm-line': {
          padding: '0 18px 0 12px'
        },
        '.cm-cursor, .cm-dropCursor': {
          borderLeftColor: '#f5b73f',
          borderLeftWidth: '3px'
        },
        '.cm-selectionBackground, &.cm-focused .cm-selectionBackground': {
          backgroundColor: 'rgba(245, 183, 63, 0.28)'
        },
        '.cm-gutters': {
          backgroundColor: '#10293c',
          color: '#8eb3c7',
          borderRight: '1px solid rgba(255,255,255,0.1)'
        },
        '.cm-lineNumbers .cm-gutterElement': {
          minWidth: '34px',
          padding: '0 10px 0 8px'
        },
        '.cm-activeLineGutter, .cm-activeLine': {
          backgroundColor: 'rgba(22, 163, 163, 0.18)'
        },
        '.cm-matchingBracket, .cm-nonmatchingBracket': {
          backgroundColor: 'rgba(245, 183, 63, 0.2)',
          outline: '1px solid rgba(245, 183, 63, 0.45)'
        },
        '&.cm-focused': {
          outline: '2px solid rgba(245, 183, 63, 0.72)',
          outlineOffset: '-2px'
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
