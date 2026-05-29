<script setup lang="ts">
import { computed } from "vue";

import { agentState } from "@/stores/agent";

const props = defineProps<{
  compact?: boolean;
}>();

const tools = computed(() => agentState.tools);
</script>

<template>
  <div v-if="tools.length" class="tool-list" :class="{ compact: props.compact }">
    <v-sheet
      v-for="tool in tools"
      :key="tool.name"
      class="tool-item"
      border
      color="surface"
    >
      <div class="tool-name">{{ tool.name }}</div>
      <div class="tool-desc">{{ tool.description }}</div>
      <div v-if="!props.compact" class="tool-params">
        <v-chip
          v-for="(_, key) in tool.parameters"
          :key="key"
          color="secondary"
          size="small"
          variant="tonal"
        >
          {{ key }}
        </v-chip>
      </div>
    </v-sheet>
  </div>

  <v-sheet v-else class="empty-state" color="transparent">
    暂无工具
  </v-sheet>
</template>
