import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface ToolUsage {
  toolId: string
  timestamp: number
}

type HistoryStorageStatus = 'saved' | 'memory-only' | 'unavailable'

function parseArray(raw: string | null): unknown[] {
  try {
    const value: unknown = JSON.parse(raw ?? '[]')
    return Array.isArray(value) ? value : []
  } catch {
    return []
  }
}

function isUsage(value: unknown): value is ToolUsage {
  if (value === null || typeof value !== 'object') return false
  const record = value as Partial<ToolUsage>
  return typeof record.toolId === 'string' && record.toolId.trim().length > 0 &&
    typeof record.timestamp === 'number' && Number.isSafeInteger(record.timestamp) &&
    record.timestamp >= 0 && record.timestamp <= 8.64e15
}

export const useFavoritesStore = defineStore('favorites', () => {
  const FAVORITES_KEY = 'devfoundry-favorites'
  const HISTORY_KEY = 'devfoundry-history'
  const MAX_HISTORY_ITEMS = 50

  const favorites = ref(new Set<string>())
  try {
    favorites.value = new Set(parseArray(localStorage.getItem(FAVORITES_KEY))
      .filter((id): id is string => typeof id === 'string'))
  } catch {
    // The app still works with session-only preferences.
  }

  const history = ref<ToolUsage[]>([])
  const historyStorageStatus = ref<HistoryStorageStatus>('saved')

  function eraseStoredHistory(): boolean {
    try {
      localStorage.removeItem(HISTORY_KEY)
      return true
    } catch {
      // Some storage restrictions may permit overwriting but not deletion.
      try {
        localStorage.setItem(HISTORY_KEY, '[]')
        return true
      } catch {
        return false
      }
    }
  }

  function saveHistory() {
    if (!history.value.length) {
      historyStorageStatus.value = eraseStoredHistory() ? 'saved' : 'unavailable'
      return
    }
    try {
      // Construct the persisted records explicitly; extra fields must never
      // reach storage even if an in-memory object gains them later.
      localStorage.setItem(HISTORY_KEY, JSON.stringify(history.value
        .map(({ toolId, timestamp }) => ({ toolId, timestamp }))))
      historyStorageStatus.value = 'saved'
    } catch {
      // A failed legacy overwrite must not leave the original values in
      // persistent storage if removal is possible.
      historyStorageStatus.value = eraseStoredHistory() ? 'memory-only' : 'unavailable'
    }
  }

  function restoreHistory() {
    try {
      const stored = localStorage.getItem(HISTORY_KEY)
      if (stored === null) return
      history.value = parseArray(stored).filter(isUsage).slice(-MAX_HISTORY_ITEMS)
        .map(({ toolId, timestamp }) => ({ toolId, timestamp }))
      // Migrate legacy entries at startup instead of waiting for a tool run.
      if (stored !== JSON.stringify(history.value)) saveHistory()
    } catch {
      historyStorageStatus.value = eraseStoredHistory() ? 'memory-only' : 'unavailable'
    }
  }

  restoreHistory()

  // Computed properties
  const favoritesList = computed(() => Array.from(favorites.value))
  const recentTools = computed(() => {
    // Get unique recent tools (last 10)
    const seen = new Set<string>()
    return history.value
      .slice()
      .reverse()
      .filter(usage => {
        if (seen.has(usage.toolId)) return false
        seen.add(usage.toolId)
        return true
      })
      .slice(0, 10)
  })

  // Favorites methods
  const toggleFavorite = (toolId: string) => {
    if (favorites.value.has(toolId)) {
      favorites.value.delete(toolId)
    } else {
      favorites.value.add(toolId)
    }
    try {
      localStorage.setItem(FAVORITES_KEY, JSON.stringify(favoritesList.value))
    } catch {
      // Retain the in-memory selection when browser storage is unavailable.
    }
  }

  const isFavorite = (toolId: string) => favorites.value.has(toolId)

  // History methods
  const addToHistory = (toolId: string) => {
    history.value.push({ toolId, timestamp: Date.now() })

    // Keep only the last MAX_HISTORY_ITEMS
    if (history.value.length > MAX_HISTORY_ITEMS) {
      history.value = history.value.slice(-MAX_HISTORY_ITEMS)
    }

    saveHistory()
  }

  const clearHistory = () => {
    history.value = []
    saveHistory()
  }

  const getToolUsageCount = (toolId: string): number => {
    return history.value.filter(usage => usage.toolId === toolId).length
  }

  return {
    favorites,
    favoritesList,
    history,
    historyStorageStatus,
    recentTools,
    toggleFavorite,
    isFavorite,
    addToHistory,
    clearHistory,
    getToolUsageCount
  }
})
