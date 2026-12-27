<template>
  <div class="home-view">
    <AppShell />
  </div>
</template>

<script setup lang="ts">
import { onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useToolsStore } from '@/stores/toolsStore'
import AppShell from '@/components/layout/AppShell.vue'

const route = useRoute()
const toolsStore = useToolsStore()

// Resolve against the loaded catalog so direct links, browser history, and
// sidebar navigation share one source of truth. Unknown IDs select no tool.
watch(
  [() => route.params.id, () => toolsStore.tools],
  ([id, tools]) => {
    toolsStore.selectTool(typeof id === 'string' && tools.some(tool => tool.id === id) ? id : null)
  },
  { immediate: true }
)

onMounted(() => toolsStore.fetchTools())
</script>

<style scoped>
.home-view {
  min-height: 100vh;
}
</style>
