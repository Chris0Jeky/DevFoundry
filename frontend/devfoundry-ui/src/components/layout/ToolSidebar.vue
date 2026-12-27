<template>
  <div class="tool-sidebar">
    <div class="search-box">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search tools..."
        class="search-input"
      />
    </div>

    <div class="activity-summary">
      <h3 class="activity-title">Recent activity</h3>
      <p>Only tool IDs and times are kept, not input or output.</p>
      <p v-if="favoritesStore.history.length">{{ favoritesStore.history.length }} recent runs</p>
      <p v-else>No recent tool activity.</p>
      <p v-if="favoritesStore.historyStorageStatus === 'memory-only'" role="status">
        Recent activity is kept for this session only.
      </p>
      <p v-else-if="favoritesStore.historyStorageStatus === 'unavailable'" role="status">
        History could not be saved or cleared. Clear this site's browser data to remove any old history.
      </p>
      <button class="clear-history-button" type="button" @click="favoritesStore.clearHistory()">
        Clear history
      </button>
    </div>

    <div v-if="toolsStore.isLoading" class="loading">
      Loading tools...
    </div>

    <div v-else-if="toolsStore.error" class="error">
      {{ toolsStore.error }}
    </div>

    <div v-else class="tools-list">
      <div
        v-for="(tools, category) in filteredToolsByCategory"
        :key="category"
        class="category-group"
      >
        <h3 class="category-title">{{ category }}</h3>
        <div
          v-for="tool in tools"
          :key="tool.id"
          :class="['tool-item', { active: toolsStore.selectedToolId === tool.id }]"
        >
          <RouterLink class="tool-content" :to="{ name: 'tool', params: { id: tool.id } }">
            <div class="tool-name">{{ tool.displayName }}</div>
            <div class="tool-description">{{ tool.description }}</div>
          </RouterLink>
          <button
            class="favorite-button"
            :class="{ favorited: favoritesStore.isFavorite(tool.id) }"
            @click.stop="favoritesStore.toggleFavorite(tool.id)"
            :title="favoritesStore.isFavorite(tool.id) ? 'Remove from favorites' : 'Add to favorites'"
          >
            ★
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { RouterLink } from 'vue-router'
import { useToolsStore } from '@/stores/toolsStore'
import { useFavoritesStore } from '@/stores/favoritesStore'

const toolsStore = useToolsStore()
const favoritesStore = useFavoritesStore()
const searchQuery = ref('')

const filteredToolsByCategory = computed(() => {
  const query = searchQuery.value.toLowerCase()
  if (!query) {
    return toolsStore.toolsByCategory
  }

  const filtered: Record<string, any[]> = {}
  Object.entries(toolsStore.toolsByCategory).forEach(([category, tools]) => {
    const matchingTools = tools.filter(tool =>
      tool.displayName.toLowerCase().includes(query) ||
      tool.description.toLowerCase().includes(query) ||
      tool.tags.some(tag => tag.toLowerCase().includes(query))
    )
    if (matchingTools.length > 0) {
      filtered[category] = matchingTools
    }
  })
  return filtered
})
</script>

<style scoped>
.tool-sidebar {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.search-box {
  padding: 1rem;
  border-bottom: 1px solid var(--color-border);
}

.search-input {
  width: 100%;
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--color-border);
  border-radius: 0.375rem;
  font-size: 0.875rem;
  outline: none;
}

.search-input:focus {
  border-color: var(--color-primary);
}

.activity-summary {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid var(--color-border);
  font-size: 0.75rem;
  color: var(--color-text-secondary);
}

.activity-title {
  margin: 0;
  color: var(--color-text);
  font-weight: 600;
}

.activity-summary p {
  margin: 0.25rem 0;
}

.clear-history-button {
  margin-top: 0.25rem;
  padding: 0.25rem 0.5rem;
  border: 1px solid var(--color-border);
  border-radius: 0.25rem;
  color: var(--color-text);
}

.loading,
.error {
  padding: 1rem;
  text-align: center;
  color: var(--color-text-secondary);
}

.error {
  color: #dc2626;
}

.tools-list {
  flex: 1;
  overflow-y: auto;
  padding: 0.5rem 0;
}

.category-group {
  margin-bottom: 1rem;
}

.category-title {
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--color-text-secondary);
  padding: 0.5rem 1rem;
  margin: 0;
}

.tool-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  transition: background-color 0.15s;
}

.tool-item:hover {
  background-color: #f3f4f6;
}

:global(.dark) .tool-item:hover {
  background-color: #334155;
}

.tool-item.active {
  background-color: #dbeafe;
  border-left: 3px solid var(--color-primary);
}

:global(.dark) .tool-item.active {
  background-color: #1e3a8a;
}

.tool-content {
  flex: 1;
  color: inherit;
  text-decoration: none;
  cursor: pointer;
}

.tool-name {
  font-weight: 500;
  font-size: 0.875rem;
  color: var(--color-text);
}

.tool-description {
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  margin-top: 0.25rem;
}

.favorite-button {
  background: none;
  border: none;
  font-size: 1.25rem;
  cursor: pointer;
  color: #d1d5db;
  padding: 0.25rem;
  line-height: 1;
  transition: color 0.2s, transform 0.2s;
}

.favorite-button:hover {
  transform: scale(1.2);
}

.favorite-button.favorited {
  color: #fbbf24;
}

:global(.dark) .favorite-button {
  color: #64748b;
}

:global(.dark) .favorite-button.favorited {
  color: #fcd34d;
}
</style>
