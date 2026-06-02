<template>
  <section class="panel">
    <div class="toolbar">
      <div>
        <h2 class="panel-title">{{ title }}</h2>
        <p class="panel-copy">{{ copy }}</p>
      </div>
      <span v-if="statusText" class="table-chip">{{ statusText }}</span>
    </div>
    <slot />
  </section>
</template>

<script setup lang="ts">
defineProps<{
  title: string;
  copy: string;
  statusText?: string | null;
}>();
</script>
