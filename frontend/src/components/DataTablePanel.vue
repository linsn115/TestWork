<template>
  <section class="panel">
    <div class="toolbar">
      <div>
        <h2 class="panel-title">{{ title }}</h2>
        <p class="panel-copy">{{ copy }}</p>
      </div>
      <span v-if="rows.length || loading" class="table-chip">{{ rows.length }} 条</span>
    </div>

    <div v-if="loading" class="empty-state">加载中...</div>
    <div v-else-if="!rows.length" class="empty-state">{{ emptyText }}</div>
    <div v-else class="table-shell">
      <table class="data-table">
        <thead>
          <tr>
            <th
              v-for="column in columns"
              :key="column.key"
              :class="{ sortable: column.sortable }"
              @click="column.sortable && toggleSort(column.key)"
            >
              <span>{{ column.label }}</span>
              <span v-if="column.sortable" class="sort-mark">{{ getSortMark(column.key) }}</span>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="row in pagedRows"
            :key="String(row[resolvedRowKey] ?? row.id ?? JSON.stringify(row))"
            class="table-row"
            :class="{ 'is-selected': isSelected(row) }"
            @click="$emit('select', row)"
          >
            <td v-for="column in columns" :key="column.key">
              {{ row[column.key] ?? "-" }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="table-pagination" v-if="rows.length > resolvedPageSize">
      <button class="page-btn" type="button" :disabled="page === 1" @click="page -= 1">上一页</button>
      <span class="page-indicator">{{ page }} / {{ totalPages }}</span>
      <button class="page-btn" type="button" :disabled="page === totalPages" @click="page += 1">
        下一页
      </button>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from "vue";

type Primitive = string | number | null | undefined;
type Row = Record<string, Primitive>;

interface Column {
  key: string;
  label: string;
  sortable?: boolean;
}

const props = withDefaults(
  defineProps<{
    title: string;
    copy: string;
    rows: Row[];
    columns: Column[];
    loading?: boolean;
    rowKey?: string;
    selectedValue?: string | number | null;
    pageSize?: number;
    emptyText?: string;
  }>(),
  {
    loading: false,
    rowKey: "id",
    selectedValue: null,
    pageSize: 6,
    emptyText: "当前暂无数据。",
  },
);

defineEmits<{
  select: [row: Row];
}>();

const page = ref(1);
const sortKey = ref<string | null>(null);
const sortOrder = ref<"ascending" | "descending">("ascending");

const resolvedRowKey = computed(() => props.rowKey);
const resolvedPageSize = computed(() => Math.max(1, props.pageSize));
const totalPages = computed(() => Math.max(1, Math.ceil(props.rows.length / resolvedPageSize.value)));

const sortedRows = computed(() => {
  if (!sortKey.value) {
    return props.rows;
  }

  const key = sortKey.value;
  return [...props.rows].sort((left, right) => {
    const leftValue = normalizeValue(left[key]);
    const rightValue = normalizeValue(right[key]);
    const result = leftValue.localeCompare(rightValue, "zh-CN", { numeric: true });
    return sortOrder.value === "ascending" ? result : -result;
  });
});

const pagedRows = computed(() => {
  const start = (page.value - 1) * resolvedPageSize.value;
  return sortedRows.value.slice(start, start + resolvedPageSize.value);
});

watch(
  () => props.rows.length,
  () => {
    if (page.value > totalPages.value) {
      page.value = totalPages.value;
    }
  },
);

watch(
  () => props.selectedValue,
  (selectedValue) => {
    if (selectedValue == null) {
      return;
    }

    const rowIndex = sortedRows.value.findIndex(
      (row) => normalizeValue(row[resolvedRowKey.value]) === normalizeValue(selectedValue),
    );

    if (rowIndex >= 0) {
      page.value = Math.floor(rowIndex / resolvedPageSize.value) + 1;
    }
  },
  { immediate: true },
);

function normalizeValue(value: Primitive) {
  return value == null ? "" : String(value);
}

function isSelected(row: Row) {
  if (props.selectedValue == null) {
    return false;
  }

  return normalizeValue(row[resolvedRowKey.value]) === normalizeValue(props.selectedValue);
}

function toggleSort(key: string) {
  if (sortKey.value === key) {
    sortOrder.value = sortOrder.value === "ascending" ? "descending" : "ascending";
    return;
  }

  sortKey.value = key;
  sortOrder.value = "ascending";
}

function getSortMark(key: string) {
  if (sortKey.value !== key) {
    return "-";
  }

  return sortOrder.value === "ascending" ? "ASC" : "DESC";
}
</script>
