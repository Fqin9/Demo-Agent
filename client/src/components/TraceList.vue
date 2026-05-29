<script setup lang="ts">
import { computed } from "vue";

import { agentState } from "@/stores/agent";

const steps = computed(() => agentState.steps);

function formatJson(value: Record<string, unknown>): string {
  return JSON.stringify(value ?? {}, null, 2);
}
</script>

<template>
  <div v-if="steps.length" class="trace-list">
    <v-expansion-panels variant="accordion">
      <v-expansion-panel v-for="step in steps" :key="step.index" class="trace-item">
        <v-expansion-panel-title>
          <div class="trace-title">
            <v-chip color="secondary" size="small" variant="flat">
              {{ step.index }}
            </v-chip>
            <span>{{ step.tool || "unknown" }}</span>
          </div>
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <div class="trace-meta">{{ step.reason || "无说明" }}</div>
          <pre>{{ formatJson(step.arguments) }}</pre>
          <pre>{{ step.observation }}</pre>
        </v-expansion-panel-text>
      </v-expansion-panel>
    </v-expansion-panels>
  </div>

  <v-sheet v-else class="empty-state" color="transparent">
    等待工具调用
  </v-sheet>
</template>
