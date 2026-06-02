<template>
  <section class="panel">
    <h2 class="panel-title">{{ title }}</h2>
    <p class="panel-copy">{{ copy }}</p>
    <div v-if="entries.length" class="resource-list" style="margin-top: 16px;">
      <article v-for="entry in entries" :key="entry.label" class="resource-card">
        <div class="resource-meta">{{ entry.label }}</div>
        <div class="resource-title" style="margin-top: 6px;">{{ entry.value }}</div>
      </article>
    </div>
    <div v-else class="empty-state" style="margin-top: 16px;">
      {{ emptyText }}
    </div>
  </section>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    title: string;
    copy: string;
    entries: Array<{ label: string; value: string | number }>;
    emptyText?: string;
  }>(),
  {
    emptyText: "当前还没有可展示的内容。",
  },
);
</script>
