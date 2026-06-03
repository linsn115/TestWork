<template>
  <div class="panel-grid">
    <div class="wide-panel stack">
      <DataTablePanel
        title="项目工作台"
        copy="按表格方式查看项目状态、负责人和需求覆盖范围。"
        :rows="tableRows"
        :columns="columns"
        :loading="workspace.loading"
        row-key="project_id"
        :selected-value="selectedProjectId"
        @select="selectProject"
      />
    </div>

    <div class="side-panel stack">
      <DetailPanel
        title="项目详情"
        copy="查看当前选中项目的基础信息和覆盖情况。"
        :entries="detailEntries"
      />

      <ActionPanel
        title="创建项目"
        copy="通过当前后端接口直接创建一个新项目。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目编码</span>
            <input v-model="form.project_code" class="control" placeholder="ATP-WEB" />
          </label>
          <label class="field">
            <span class="field-label">项目名称</span>
            <input v-model="form.project_name" class="control" placeholder="Web Regression" />
          </label>
          <label class="field">
            <span class="field-label">负责人 ID</span>
            <input v-model.number="form.owner_id" class="control" type="number" min="1" />
          </label>
          <label class="field">
            <span class="field-label">状态</span>
            <select v-model="form.status" class="control-select">
              <option value="PLANNING">规划中</option>
              <option value="IN_PROGRESS">进行中</option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">描述</span>
            <textarea v-model="form.description" class="control-textarea"></textarea>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="submit">
              创建项目
            </button>
          </div>
        </div>
      </ActionPanel>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";

import ActionPanel from "@/components/ActionPanel.vue";
import DataTablePanel from "@/components/DataTablePanel.vue";
import DetailPanel from "@/components/DetailPanel.vue";
import { firstInvalid, positiveNumber, requiredText } from "@/lib/validation";
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();
const selectedProjectId = ref<number | null>(null);

const form = reactive({
  project_code: "ATP-WEB",
  project_name: "Web Regression",
  owner_id: 2,
  status: "PLANNING",
  description: "负责前端与 Web UI 自动化测试的基础平台建设。",
});

const columns = [
  { key: "project_code", label: "项目编码", sortable: true },
  { key: "project_name", label: "项目名称", sortable: true },
  { key: "status", label: "状态", sortable: true },
  { key: "owner", label: "负责人" },
  { key: "coverage", label: "覆盖概览" },
];

const tableRows = computed(() =>
  workspace.projects.map((item) => ({
    project_id: item.project_id,
    project_code: item.project_code,
    project_name: item.project_name,
    status: item.status,
    owner: item.owner_id ?? "-",
    coverage: `需求 ${item.requirement_count ?? 0} / 评审 ${item.review_task_count ?? 0} / 测试点 ${
      item.test_point_count ?? 0
    }`,
  })),
);

const selectedProject = computed(
  () => workspace.projects.find((item) => item.project_id === selectedProjectId.value) ?? null,
);

const detailEntries = computed(() => {
  if (!selectedProject.value) {
    return [];
  }

  return [
    { label: "项目编码", value: selectedProject.value.project_code },
    { label: "项目名称", value: selectedProject.value.project_name },
    { label: "状态", value: selectedProject.value.status },
    { label: "负责人", value: selectedProject.value.owner_id ?? "-" },
    {
      label: "覆盖概览",
      value: `需求 ${selectedProject.value.requirement_count ?? 0} / 评审 ${
        selectedProject.value.review_task_count ?? 0
      } / 测试点 ${selectedProject.value.test_point_count ?? 0}`,
    },
    { label: "描述", value: selectedProject.value.description ?? "-" },
  ];
});

onMounted(async () => {
  if (!workspace.projects.length && !workspace.loading) {
    await workspace.bootstrap();
  }

  if (workspace.projects[0]) {
    selectedProjectId.value = workspace.projects[0].project_id;
  }
});

function selectProject(row: Record<string, string | number | null | undefined>) {
  selectedProjectId.value = Number(row.project_id);
}

async function submit() {
  const validation = firstInvalid(
    requiredText(form.project_code, "项目编码"),
    requiredText(form.project_name, "项目名称"),
    positiveNumber(form.owner_id, "负责人 ID"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善项目表单", "error");
    return;
  }

  const result = await workspace.createProject({ ...form });
  if (result?.project_id) {
    selectedProjectId.value = result.project_id;
  }
}
</script>
