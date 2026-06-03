<template>
  <div class="panel-grid">
    <div class="wide-panel stack">
      <ActionPanel title="测试资产筛选" copy="按项目和需求筛选测试点与测试用例。">
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目 ID</span>
            <input v-model.number="filterForm.project_id" class="control" type="number" min="1" />
          </label>
          <label class="field">
            <span class="field-label">需求</span>
            <select v-model.number="filterForm.requirement_id" class="control-select">
              <option v-for="option in requirementOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" @click="applyFilters">应用筛选</button>
          </div>
        </div>
      </ActionPanel>

      <DataTablePanel
        title="测试点"
        copy="查看测试点的覆盖类型和确认状态。"
        :rows="testPointRows"
        :columns="pointColumns"
        row-key="test_point_id"
        :selected-value="selectedPointId"
        empty-text="当前筛选条件下没有测试点。"
        @select="(row) => void selectPoint(Number(row.test_point_id))"
      />

      <ActionPanel
        title="生成测试点"
        copy="基于需求版本生成测试点。"
        :status-text="workspace.actionLoading ? '生成中' : latestPointHint"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目 ID</span>
            <input v-model.number="testPointForm.project_id" class="control" type="number" min="1" />
          </label>
          <label class="field">
            <span class="field-label">需求</span>
            <select v-model.number="testPointForm.requirement_id" class="control-select">
              <option v-for="option in requirementOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">需求版本</span>
            <select v-model.number="testPointForm.requirement_version_id" class="control-select">
              <option v-for="option in requirementVersionOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">模板版本</span>
            <input v-model="testPointForm.template_version" class="control" />
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="generatePoints">
              生成测试点
            </button>
          </div>
        </div>
      </ActionPanel>
    </div>

    <div class="side-panel stack">
      <DetailPanel
        v-if="drilldownContextEntries.length"
        title="钻取上下文"
        copy="查看从上游页面带入的评审或问题定位信息。"
        :entries="drilldownContextEntries"
      />

      <DataTablePanel
        title="测试用例"
        copy="查看测试用例状态和框架类型。"
        :rows="testCaseRows"
        :columns="caseColumns"
        row-key="test_case_id"
        :selected-value="selectedCaseId"
        empty-text="当前筛选条件下没有测试用例。"
        @select="(row) => void selectCase(Number(row.test_case_id))"
      />

      <ActionPanel
        title="生成测试用例"
        copy="基于测试点版本生成测试用例。"
        :status-text="workspace.actionLoading ? '生成中' : latestCaseHint"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目 ID</span>
            <input v-model.number="testCaseForm.project_id" class="control" type="number" min="1" />
          </label>
          <label class="field">
            <span class="field-label">需求</span>
            <select v-model.number="testCaseForm.requirement_id" class="control-select">
              <option v-for="option in requirementOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">测试点</span>
            <select v-model.number="testCaseForm.test_point_id" class="control-select">
              <option v-for="option in testPointOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">测试点版本</span>
            <select v-model.number="testCaseForm.test_point_version_id" class="control-select">
              <option v-for="option in testPointVersionOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">框架类型</span>
            <select v-model="testCaseForm.framework_type" class="control-select">
              <option value="API">接口</option>
              <option value="WEB_UI">Web UI</option>
            </select>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="generateCases">
              生成测试用例
            </button>
            <button class="button-secondary" type="button" @click="openDelivery">打开交付页</button>
          </div>
        </div>
      </ActionPanel>

      <DetailPanel
        title="选中测试点"
        copy="查看当前测试点的版本明细。"
        :entries="selectedPointEntries"
      />
      <DetailPanel
        title="选中测试用例"
        copy="查看当前测试用例的版本明细。"
        :entries="selectedCaseEntries"
      />
      <DetailPanel
        title="最近生成结果"
        copy="查看最近一轮测试点和测试用例生成结果。"
        :entries="generationEntries"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import ActionPanel from "@/components/ActionPanel.vue";
import DataTablePanel from "@/components/DataTablePanel.vue";
import DetailPanel from "@/components/DetailPanel.vue";
import { backendApi, type TestCaseVersionItem, type TestPointVersionItem } from "@/lib/api";
import { firstInvalid, positiveNumber, requiredText } from "@/lib/validation";
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();
const route = useRoute();
const router = useRouter();

const selectedPointId = ref<number | null>(null);
const selectedCaseId = ref<number | null>(null);
const selectedPointVersions = ref<TestPointVersionItem[]>([]);
const selectedCaseVersions = ref<TestCaseVersionItem[]>([]);
const requirementVersions = ref<Array<{ requirement_version_id: number; version_no: number; review_status: string }>>([]);
const contextReviewTaskId = ref<number | null>(null);
const contextReviewIssueId = ref<number | null>(null);

const filterForm = reactive({
  project_id: 1,
  requirement_id: 1,
});

const testPointForm = reactive({
  project_id: 1,
  requirement_id: 1,
  requirement_version_id: 1,
  template_version: "tp-v1",
});

const testCaseForm = reactive({
  project_id: 1,
  requirement_id: 1,
  test_point_id: 1,
  test_point_version_id: 1,
  framework_type: "API",
});

const pointColumns = [
  { key: "test_point_id", label: "测试点 ID", sortable: true },
  { key: "title", label: "标题", sortable: true },
  { key: "coverage_type", label: "覆盖类型", sortable: true },
  { key: "status", label: "状态", sortable: true },
];

const caseColumns = [
  { key: "test_case_id", label: "用例 ID", sortable: true },
  { key: "title", label: "标题", sortable: true },
  { key: "framework_type", label: "框架类型", sortable: true },
  { key: "status", label: "状态", sortable: true },
];

const testPointRows = computed(() =>
  workspace.testPoints.map((item) => ({
    test_point_id: item.test_point_id,
    requirement_id: item.requirement_id,
    title: item.title,
    coverage_type: item.coverage_type,
    status: item.status,
  })),
);

const testCaseRows = computed(() =>
  workspace.testCases.map((item) => ({
    test_case_id: item.test_case_id,
    requirement_id: item.requirement_id,
    title: item.title,
    framework_type: item.framework_type,
    status: item.status,
  })),
);

const requirementOptions = computed(() =>
  workspace.requirements.map((item) => ({
    value: item.requirement_id,
    label: `${item.requirement_code} / ${item.title}`,
  })),
);

const requirementVersionOptions = computed(() =>
  requirementVersions.value.map((item) => ({
    value: item.requirement_version_id,
    label: `v${item.version_no} / ${item.review_status} (#${item.requirement_version_id})`,
  })),
);

const testPointOptions = computed(() =>
  workspace.testPoints
    .filter((item) => item.requirement_id === testCaseForm.requirement_id)
    .map((item) => ({
      value: item.test_point_id,
      label: `${item.title} (#${item.test_point_id})`,
    })),
);

const testPointVersionOptions = computed(() =>
  selectedPointVersions.value.map((item) => ({
    value: item.test_point_version_id,
    label: `${item.title} (#${item.test_point_version_id})`,
  })),
);

const latestPointHint = computed(() =>
  workspace.latestGeneratedTestPointVersions.length
    ? `最近生成 ${workspace.latestGeneratedTestPointVersions.length} 个测试点版本`
    : null,
);

const latestCaseHint = computed(() =>
  workspace.latestGeneratedTestCaseVersions.length
    ? `最近生成 ${workspace.latestGeneratedTestCaseVersions.length} 个测试用例版本`
    : null,
);

const selectedPointEntries = computed(() =>
  selectedPointVersions.value.map((item) => ({
    label: `测试点版本 ${item.test_point_version_id}`,
    value: `${item.title} / ${item.coverage_type} / ${item.status}`,
  })),
);

const selectedCaseEntries = computed(() =>
  selectedCaseVersions.value.map((item) => ({
    label: `用例版本 ${item.test_case_version_id}`,
    value: `${item.title} / ${item.framework_type} / ${item.status}`,
  })),
);

const generationEntries = computed(() => {
  const entries: Array<{ label: string; value: string }> = [];

  workspace.latestGeneratedTestPointVersions.forEach((item, index) => {
    entries.push({
      label: `测试点生成 ${index + 1}`,
      value: `测试点 ${item.test_point_id} / 版本 ${item.test_point_version_id}`,
    });
  });

  workspace.latestGeneratedTestCaseVersions.forEach((item, index) => {
    entries.push({
      label: `用例生成 ${index + 1}`,
      value: `用例 ${item.test_case_id} / 版本 ${item.test_case_version_id}`,
    });
  });

  return entries;
});

const drilldownContextEntries = computed(() => {
  const entries: Array<{ label: string; value: string | number }> = [];

  if (contextReviewTaskId.value) {
    entries.push({ label: "来源评审", value: contextReviewTaskId.value });
  }
  if (contextReviewIssueId.value) {
    entries.push({ label: "来源问题项", value: contextReviewIssueId.value });
  }
  if (filterForm.requirement_id) {
    entries.push({ label: "需求上下文", value: filterForm.requirement_id });
  }

  return entries;
});

watch(
  () => testPointForm.requirement_id,
  () => {
    void loadRequirementVersions(testPointForm.requirement_id);
  },
);

watch(
  () => testCaseForm.requirement_id,
  () => {
    const firstPoint = testPointOptions.value[0];
    if (firstPoint && firstPoint.value !== testCaseForm.test_point_id) {
      testCaseForm.test_point_id = firstPoint.value;
      void selectPoint(firstPoint.value);
    }
  },
);

watch(
  () => testCaseForm.test_point_id,
  (testPointId) => {
    if (testPointId > 0) {
      void selectPoint(testPointId);
    }
  },
);

onMounted(async () => {
  await syncFromRoute();
});

watch(
  () =>
    [
      route.query.requirementId,
      route.query.testPointId,
      route.query.testCaseId,
      route.query.reviewTaskId,
      route.query.reviewIssueId,
    ].join(":"),
  () => {
    void syncFromRoute();
  },
);

async function syncFromRoute() {
  const routeRequirementId = route.query.requirementId ? Number(route.query.requirementId) : null;
  const routePointId = route.query.testPointId ? Number(route.query.testPointId) : null;
  const routeCaseId = route.query.testCaseId ? Number(route.query.testCaseId) : null;
  const routeReviewTaskId = route.query.reviewTaskId ? Number(route.query.reviewTaskId) : null;
  const routeReviewIssueId = route.query.reviewIssueId ? Number(route.query.reviewIssueId) : null;

  contextReviewTaskId.value = routeReviewTaskId;
  contextReviewIssueId.value = routeReviewIssueId;

  if (!workspace.requirements.length) {
    await workspace.bootstrap();
  }

  if (routeRequirementId) {
    filterForm.requirement_id = routeRequirementId;
    testPointForm.requirement_id = routeRequirementId;
    testCaseForm.requirement_id = routeRequirementId;
  } else if (workspace.requirements[0]) {
    filterForm.requirement_id = workspace.requirements[0].requirement_id;
    testPointForm.requirement_id = workspace.requirements[0].requirement_id;
    testCaseForm.requirement_id = workspace.requirements[0].requirement_id;
  }

  await loadRequirementVersions(testPointForm.requirement_id);
  await applyFilters();

  const targetPointId = routePointId ?? workspace.testPoints[0]?.test_point_id ?? null;
  const targetCaseId = routeCaseId ?? workspace.testCases[0]?.test_case_id ?? null;

  if (targetPointId) {
    await selectPoint(targetPointId);
  }
  if (targetCaseId) {
    await selectCase(targetCaseId);
  }
}

async function loadRequirementVersions(requirementId: number) {
  if (!Number.isFinite(requirementId) || requirementId <= 0) {
    requirementVersions.value = [];
    return;
  }

  requirementVersions.value = await backendApi.getRequirementVersions(requirementId);
  if (requirementVersions.value[0]) {
    testPointForm.requirement_version_id = requirementVersions.value[0].requirement_version_id;
  }
}

async function applyFilters() {
  const validation = firstInvalid(
    positiveNumber(filterForm.project_id, "项目 ID"),
    positiveNumber(filterForm.requirement_id, "需求 ID"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善测试资产筛选条件", "error");
    return;
  }

  const params = {
    project_id: filterForm.project_id || undefined,
    requirement_id: filterForm.requirement_id || undefined,
  };

  const [points, testCases] = await Promise.all([
    backendApi.getTestPoints(params),
    backendApi.getTestCases(params),
  ]);

  workspace.testPoints = points.items;
  workspace.testCases = testCases.items;
}

async function generatePoints() {
  const validation = firstInvalid(
    positiveNumber(testPointForm.project_id, "项目 ID"),
    positiveNumber(testPointForm.requirement_id, "需求 ID"),
    positiveNumber(testPointForm.requirement_version_id, "需求版本 ID"),
    requiredText(testPointForm.template_version, "模板版本"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善测试点生成表单", "error");
    return;
  }

  const result = await workspace.generateTestPoints({ ...testPointForm });
  if (result?.items[0]) {
    const firstItem = result.items[0];
    testCaseForm.test_point_id = firstItem.test_point_id;
    testCaseForm.test_point_version_id = firstItem.test_point_version_id;
    await applyFilters();
    await selectPoint(firstItem.test_point_id);
  }
}

async function generateCases() {
  const validation = firstInvalid(
    positiveNumber(testCaseForm.project_id, "项目 ID"),
    positiveNumber(testCaseForm.requirement_id, "需求 ID"),
    positiveNumber(testCaseForm.test_point_id, "测试点 ID"),
    positiveNumber(testCaseForm.test_point_version_id, "测试点版本 ID"),
    requiredText(testCaseForm.framework_type, "框架类型"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善测试用例生成表单", "error");
    return;
  }

  const result = await workspace.generateTestCases({ ...testCaseForm });
  if (result?.items[0]) {
    await applyFilters();
    await selectCase(result.items[0].test_case_id);
  }
}

async function selectPoint(testPointId: number) {
  selectedPointId.value = testPointId;
  const point = workspace.testPoints.find((item) => item.test_point_id === testPointId);
  if (point) {
    filterForm.requirement_id = point.requirement_id;
    testPointForm.requirement_id = point.requirement_id;
    testCaseForm.requirement_id = point.requirement_id;
  }

  selectedPointVersions.value = await backendApi.getTestPointVersions(testPointId);
  testCaseForm.test_point_id = testPointId;

  if (selectedPointVersions.value[0]) {
    testCaseForm.test_point_version_id = selectedPointVersions.value[0].test_point_version_id;
  }
}

async function selectCase(testCaseId: number) {
  selectedCaseId.value = testCaseId;
  const testCase = workspace.testCases.find((item) => item.test_case_id === testCaseId);
  if (testCase) {
    filterForm.requirement_id = testCase.requirement_id;
    testPointForm.requirement_id = testCase.requirement_id;
    testCaseForm.requirement_id = testCase.requirement_id;
  }

  selectedCaseVersions.value = await backendApi.getTestCaseVersions(testCaseId);
}

async function openDelivery() {
  const query: Record<string, string> = {};

  if (filterForm.requirement_id) {
    query.requirementId = String(filterForm.requirement_id);
  }
  if (selectedCaseId.value) {
    query.testCaseId = String(selectedCaseId.value);
  }
  if (selectedCaseVersions.value[0]) {
    query.testCaseVersionId = String(selectedCaseVersions.value[0].test_case_version_id);
  }
  if (contextReviewTaskId.value) {
    query.reviewTaskId = String(contextReviewTaskId.value);
  }
  if (contextReviewIssueId.value) {
    query.reviewIssueId = String(contextReviewIssueId.value);
  }

  await router.push({
    name: "delivery",
    query,
  });
}
</script>
