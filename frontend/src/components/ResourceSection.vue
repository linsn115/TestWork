<template>
  <section class="panel">
    <div class="toolbar">
      <div>
        <h2 class="panel-title">{{ title }}</h2>
        <p class="panel-copy">{{ copy }}</p>
      </div>
      <span v-if="count !== undefined" class="table-chip">{{ count }} 条</span>
    </div>
    <div v-if="items.length" class="resource-list">
      <article
        v-for="item in items"
        :key="item.id"
        class="resource-card"
        style="cursor: pointer;"
        @click="$emit('select', item.id)"
      >
        <div class="resource-head">
          <div class="resource-title">{{ item.title }}</div>
          <span class="table-chip">{{ item.badge }}</span>
        </div>
        <div class="resource-meta">{{ item.meta }}</div>
        <p class="resource-copy">{{ item.copy }}</p>
      </article>
    </div>
    <div v-else class="empty-state">{{ emptyText }}</div>
  </section>
</template>

<script setup lang="ts">
export interface ResourceCard {
  id: string | number;
  title: string;
  badge: string;
  meta: string;
  copy: string;
}

withDefaults(
  defineProps<{
    title: string;
    copy: string;
    items: ResourceCard[];
    count?: number;
    emptyText?: string;
  }>(),
  {
    emptyText: "当前暂无数据。",
  },
);

defineEmits<{
  select: [id: string | number];
}>();
</script>
